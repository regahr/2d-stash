"""A photo-like guide picture of a pose taken from the 3D body: SDXL + the xinsir union ControlNet, one L40S on Modal.
  modal run draw_body.py --export <body export folder> --jobs jobs.json --out drawn           # prints the cost, starts no GPU
  modal run draw_body.py --export <body export folder> --jobs jobs.json --out drawn --yes     # draws
Export folder: <name>-depth.png, <name>-normal.png, <name>-joints.json (with the body's "verdict").
jobs.json: [{"name": "serves", "prompt": "realistic photograph of ... , front view, plain wall",
             "seeds": [31, 32, 33, 34], "controls": ["openpose", "depth", "normal"], "negative": "...", "scale": 1.0, "as": "serves"}]
Only name and prompt are needed; the rest is shown with its default. "as" is the output name (default: name).
A pose whose verdict is not "natural" is refused: the picture follows a wrong body just as well. --allow-unnatural is for tests only.
The result is a guide, never part of a film. Pictures already in --out are skipped. spent.jsonl is written next to this script.
If the Modal image is not there yet, "modal run" builds it first on CPU (about 2 minutes, about 0.01 USD), also without --yes."""
import io, json, os, pathlib, subprocess, time
import modal
BASE, CTRL, VAE = 'stabilityai/stable-diffusion-xl-base-1.0', 'xinsir/controlnet-union-sdxl-1.0', 'madebyollin/sdxl-vae-fp16-fix'
REV = {BASE: '462165984030d82259a11f4367a4eed129e94a7b', CTRL: '801a4a3fa3d4c936f4feea95b98607bc6726f80c', VAE: '207b116dae70ace3637169f1ddd2434b91b3a8cd'}
MODE = {'openpose': 0, 'depth': 1, 'normal': 4}          # numbers from the author's test scripts
PROMAX = '/promax'                                       # the two promax files under the names diffusers looks for
LIMIT, STOP, USD_S = 750, 640, 0.0006409       # per run: hard limit s, no new job after s; USD a second for L40S + 4 cores + 16 GiB
LOAD_S, PIC_S = 90, 5.5                        # estimate: model load, one picture. Our run of 76 pictures took 413 s
SEEDS, KINDS, SIZE = [31, 32, 33, 34], ('openpose', 'depth', 'normal'), 1024
NEG = 'cartoon, drawing, illustration, 3d render, mannequin, extra fingers, missing fingers, fused fingers, deformed hands, extra hands, two people, text, watermark'
HERE = pathlib.Path(__file__).resolve().parent


def fetch():
    import torch
    from huggingface_hub import hf_hub_download, snapshot_download
    from diffusers import ControlNetUnionModel
    snapshot_download(BASE, revision=REV[BASE], allow_patterns=['model_index.json', 'scheduler/*', 'tokenizer/*', 'tokenizer_2/*', '*/config.json', 'text_encoder/model.fp16.safetensors', 'text_encoder_2/model.fp16.safetensors', 'unet/diffusion_pytorch_model.fp16.safetensors'])
    snapshot_download(VAE, revision=REV[VAE], allow_patterns=['config.json', 'diffusion_pytorch_model.safetensors'])
    os.makedirs(PROMAX)
    for src, dst in (('config_promax.json', 'config.json'), ('diffusion_pytorch_model_promax.safetensors', 'diffusion_pytorch_model.safetensors')):
        os.symlink(hf_hub_download(CTRL, src, revision=REV[CTRL]), f'{PROMAX}/{dst}')
    _, info = ControlNetUnionModel.from_pretrained(PROMAX, torch_dtype=torch.float16, use_safetensors=True, output_loading_info=True)
    bad = {k: v for k, v in info.items() if v}
    if bad: raise RuntimeError(f'promax weights do not match diffusers: {bad}')
    print('promax weights load with no missing or unused keys')


image = (modal.Image.debian_slim(python_version='3.12')
         .pip_install('torch==2.8.0', 'diffusers==0.35.1', 'transformers==4.56.1', 'accelerate==1.10.1', 'huggingface_hub==0.35.0',
                      'safetensors==0.6.2', 'pillow==11.3.0', 'numpy==2.3.3')
         .run_function(fetch, cpu=2.0, memory=8192, timeout=1500))
app = modal.App('pose-body', image=image)


# no retries= line: none is the default, and Modal refuses the argument on a generator
@app.function(gpu='L40S', cpu=(4.0, 4.0), memory=(16384, 24576), timeout=LIMIT, max_containers=1, scaledown_window=2)
def draw(jobs, stop):
    import torch
    from PIL import Image
    from diffusers import AutoencoderKL, ControlNetUnionModel, StableDiffusionXLControlNetUnionPipeline
    t0 = time.time(); f16 = dict(torch_dtype=torch.float16)
    pipe = StableDiffusionXLControlNetUnionPipeline.from_pretrained(BASE, revision=REV[BASE], variant='fp16', **f16,
        controlnet=ControlNetUnionModel.from_pretrained(PROMAX, use_safetensors=True, **f16),
        vae=AutoencoderKL.from_pretrained(VAE, revision=REV[VAE], **f16)).to('cuda')
    for j in jobs:
        if time.time() - t0 > stop: print('time is nearly up, the rest is skipped'); break
        kinds = sorted(j['png'], key=MODE.get)
        r = pipe(prompt=j['prompt'], negative_prompt=j['negative'], width=j['w'], height=j['h'], num_inference_steps=30, guidance_scale=j.get('cfg', 6.5),
                 num_images_per_prompt=len(j['seeds']), generator=[torch.Generator('cuda').manual_seed(s) for s in j['seeds']],
                 control_image=[Image.open(io.BytesIO(j['png'][k])).convert('RGB').resize((j['w'], j['h'])) for k in kinds],
                 control_mode=[MODE[k] for k in kinds], controlnet_conditioning_scale=float(j.get('scale', 1.0)))
        for s, im in zip(j['seeds'], r.images):
            b = io.BytesIO(); im.save(b, 'JPEG', quality=92); yield f"{j['name']}-s{s}.jpg", b.getvalue()
        print(j['name'], 'done at', round(time.time() - t0), 's')


def read_jobs(path, export, allow_unnatural):
    """jobs.json + the export folder -> full jobs; every problem is reported at once."""
    jobs, bad, seen = [], [], set()
    for x in json.loads(path.read_text()):
        name, out, kinds = x['name'], x.get('as') or x['name'], x.get('controls') or list(KINDS)
        if out in seen: bad.append(f'{out}: two jobs write the same pictures, give one an "as"')
        seen.add(out)
        if not kinds or set(kinds) - set(KINDS): bad.append(f'{out}: controls must come from {KINDS}'); continue
        need = [export / f'{name}-joints.json'] + [export / f'{name}-{k}.png' for k in kinds if k != 'openpose']
        gone = [p.name for p in need if not p.is_file()]
        if gone: bad.append(f'{out}: missing {", ".join(gone)}'); continue
        verdict = json.loads(need[0].read_text()).get('verdict')
        if verdict != 'natural' and not allow_unnatural: bad.append(f'{out}: the body check says {verdict!r}, not "natural". Fix the pose first')
        jobs.append(dict(name=out, pose=name, kinds=kinds, prompt=x['prompt'], negative=x.get('negative', NEG), w=SIZE, h=SIZE,
                         seeds=x.get('seeds') or SEEDS, scale=x.get('scale', 1.0)))
    if bad: raise SystemExit('nothing drawn:\n  ' + '\n  '.join(bad))
    return jobs


@app.local_entrypoint()
def main(export: str, jobs: str, out: str = 'drawn', yes: bool = False, allow_unnatural: bool = False):
    ex, d = pathlib.Path(export).resolve(), pathlib.Path(out).resolve()
    js = read_jobs(pathlib.Path(jobs), ex, allow_unnatural)
    have = set(os.listdir(d)) if d.is_dir() else set()
    js = [j for j in js if not all(f"{j['name']}-s{s}.jpg" in have for s in j['seeds'])]
    if not js: raise SystemExit('every picture is already there')
    pics = sum(len(j['seeds']) for j in js)
    secs = LOAD_S + PIC_S * pics
    log = HERE / 'spent.jsonl'
    spent = sum(json.loads(l)['usd_at_most'] for l in log.read_text().splitlines()) if log.exists() else 0.0
    print(f'{len(js)} jobs, {pics} pictures: about {min(secs, LIMIT) * USD_S:.2f} USD, at most {(LIMIT + 5) * USD_S:.2f} USD a run. Spent here so far: {spent:.2f} USD')
    if secs > STOP: print(f'too many for one run: it stops starting jobs at {STOP} s; run the same command again for the rest')
    if not yes: print('no GPU was started. Add --yes to draw.'); return
    d.mkdir(parents=True, exist_ok=True)
    sk = d / 'skeleton'
    poses = sorted({j['pose'] for j in js if 'openpose' in j['kinds']})
    if poses:
        subprocess.run(['uv', 'run', '--no-project', '--with', 'numpy==2.2.6', '--with', 'opencv-python-headless==4.12.0.88', 'python',
                        str(HERE / 'body_skeleton.py'), str(sk), *[str(ex / f'{p}-joints.json') for p in poses]], check=True)
    for j in js: j['png'] = {k: (sk / f"{j['pose']}.png" if k == 'openpose' else ex / f"{j['pose']}-{k}.png").read_bytes() for k in j['kinds']}
    t = time.time(); n = 0
    try:
        for name, b in draw.remote_gen(js, STOP): (d / name).write_bytes(b); n += 1
    finally:
        wall = time.time() - t
        line = dict(at=time.strftime('%F %T'), pictures=n, wall=round(wall), usd_at_most=round((min(wall, LIMIT) + 5) * USD_S, 3))
        with open(log, 'a') as f: f.write(json.dumps(line) + '\n')
        print(line)
