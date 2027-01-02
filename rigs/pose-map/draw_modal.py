"""ControlNet drawing on Modal. One rented card, always with a time limit, closes itself.
  modal run draw_modal.py --jobs jobs.json --out drawn
jobs.json: [{"name","control"(png, or null for a free picture),"prompt","negative","w","h","seeds":[..],"scale":1.0}]"""
import io, json, pathlib, time
import modal
BASE, CTRL, VAE = 'stabilityai/stable-diffusion-xl-base-1.0', 'xinsir/controlnet-openpose-sdxl-1.0', 'madebyollin/sdxl-vae-fp16-fix'
REV = {BASE: '462165984030d82259a11f4367a4eed129e94a7b', CTRL: '23f966cd5cfdd3f7729c903e243d87152162d2b7', VAE: '207b116dae70ace3637169f1ddd2434b91b3a8cd'}
LIMIT, USD_S = 900, 0.0006409       # seconds; L40S + 4 cores + 16 GiB, from our Blender test


def fetch():
    from huggingface_hub import snapshot_download
    snapshot_download(BASE, revision=REV[BASE], allow_patterns=['model_index.json', 'scheduler/*', 'tokenizer/*', 'tokenizer_2/*', '*/config.json', 'text_encoder/model.fp16.safetensors', 'text_encoder_2/model.fp16.safetensors', 'unet/diffusion_pytorch_model.fp16.safetensors'])
    snapshot_download(CTRL, revision=REV[CTRL], allow_patterns=['config.json', 'diffusion_pytorch_model.safetensors'])
    snapshot_download(VAE, revision=REV[VAE], allow_patterns=['config.json', 'diffusion_pytorch_model.safetensors'])


image = (modal.Image.debian_slim(python_version='3.12')
         .pip_install('torch==2.8.0', 'diffusers==0.35.1', 'transformers==4.56.1', 'accelerate==1.10.1', 'huggingface_hub==0.35.0', 'safetensors', 'pillow', 'numpy')
         .run_function(fetch, cpu=2.0, memory=8192, timeout=1500))
app = modal.App('pose-control', image=image)


@app.function(gpu='L40S', cpu=(4.0, 4.0), memory=(16384, 24576), timeout=LIMIT, retries=0, max_containers=1, scaledown_window=2)
def draw(jobs):
    import torch
    from PIL import Image
    from diffusers import AutoencoderKL, ControlNetModel, StableDiffusionXLControlNetPipeline, StableDiffusionXLPipeline
    t0 = time.time(); f16 = dict(torch_dtype=torch.float16)
    pipe = StableDiffusionXLControlNetPipeline.from_pretrained(BASE, revision=REV[BASE], variant='fp16', **f16,
        controlnet=ControlNetModel.from_pretrained(CTRL, revision=REV[CTRL], **f16), vae=AutoencoderKL.from_pretrained(VAE, revision=REV[VAE], **f16)).to('cuda')
    free = StableDiffusionXLPipeline(**{k: v for k, v in pipe.components.items() if k not in ('controlnet', 'feature_extractor', 'image_encoder')})
    out = []
    for j in jobs:
        if time.time() - t0 > LIMIT - 60: print('time is nearly up, the rest is skipped'); break
        kw = dict(prompt=j['prompt'], negative_prompt=j['negative'], width=j['w'], height=j['h'], num_inference_steps=30, guidance_scale=j.get('cfg', 6.5),
                  num_images_per_prompt=len(j['seeds']), generator=[torch.Generator('cuda').manual_seed(s) for s in j['seeds']])
        if j.get('png'):
            c = Image.open(io.BytesIO(j['png'])).convert('RGB').resize((j['w'], j['h']))
            r = pipe(image=c, controlnet_conditioning_scale=j.get('scale', 1.0), **kw)
        else: r = free(**kw)
        for s, im in zip(j['seeds'], r.images):
            b = io.BytesIO(); im.save(b, 'JPEG', quality=92); out.append((f"{j['name']}-s{s}.jpg", b.getvalue()))
    return out, time.time() - t0


@app.local_entrypoint()
def main(jobs: str, out: str = 'drawn'):
    js = json.loads(pathlib.Path(jobs).read_text()); d = pathlib.Path(out); d.mkdir(exist_ok=True)
    for j in js: j['png'] = pathlib.Path(j['control']).read_bytes() if j.get('control') else None
    t = time.time(); pics, ran = draw.remote(js); wall = time.time() - t
    for n, b in pics: (d / n).write_bytes(b)
    line = dict(at=time.strftime('%F %T'), pictures=len(pics), ran=round(ran), wall=round(wall), usd_at_most=round((wall + 5) * USD_S, 3))
    with open(pathlib.Path(__file__).parent / 'spent.jsonl', 'a') as f: f.write(json.dumps(line) + '\n')
    print(line)
