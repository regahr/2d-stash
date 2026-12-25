"""The long dino film on Modal. It has a hard money cap, a ledger written before each step, and a cancel on every way out.
Paid steps, one per command:
    caffeinate -i modal run --timestamps render_on_modal.py --step p2                     # image, file and build checks, no card
    caffeinate -i modal run --timestamps render_on_modal.py --step p6                     # 6 full-size pictures on L40S: measures seconds each
    caffeinate -i modal run --timestamps render_on_modal.py --step p7a --pct 100 --sec S  # then p7b, p7c; S = the slowest of p6
Never `modal deploy`, never --detach. Prices are of December 2026: check RATE first."""
import collections, ctypes, fcntl, hashlib, json, os, pathlib, signal, subprocess, sys, threading, time
import modal

VOL = "clay-film"                                      # new Volume, delete it after the run
BLENDER = "/opt/blender/blender"
URL = "https://mirror.clarkson.edu/blender/release/Blender4.3/blender-4.3.0-linux-x64.tar.xz"   # blender.org answers Modal with 403; SHA is the one blender.org publishes
SHA = "6264ff4cf50baf6be6091a28d3c29cf25dc38d8daa3082874ce94d520d3e6ab6"
FONT = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
START, GRACE, RESERVE, CAP = 180, 12, 0.15, 5.00                 # seconds, seconds, $ kept for the image build, $ (hard cap for this film)
SLACK = 15                                                       # seconds our own polling and cancel may add to the clock
RATE = {"": 0.0000440, "L4": 0.0002939, "L40S": 0.0006409}      # $/s: card + 4 cores + 16 GiB; "" = 2 cores + 8 GiB
MACHINE = {"": dict(cpu=(2.0, 2.0), memory=(8192, 8192)),        # always sent in full: request = limit fixes the price
           "L4": dict(cpu=(4.0, 4.0), memory=(16384, 16384), gpu="L4"),
           "L40S": dict(cpu=(4.0, 4.0), memory=(16384, 16384), gpu="L40S")}
FRAMES = 956                                                    # 31.85 s at 30 a second (timeline.py N)
CHUNKS = {"a": (0, 319), "b": (319, 638), "c": (638, 956)}
LOOK = list(range(280, 302))                                 # one heavy picture from each part of the film
# Errors that are a final answer. Anything else raised while waiting (network, server busy) is tried again until our clock.
FINAL = (modal.exception.FunctionTimeoutError, modal.exception.RemoteError, modal.exception.ExecutionError,
         modal.exception.DeserializationError, modal.exception.OutputExpiredError, modal.exception.InternalFailure)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while b := f.read(1 << 20): h.update(b)
    return h.hexdigest()


def fetch_blender(url, sha):
    import urllib.request
    urllib.request.urlretrieve(url, "/tmp/b.tar.xz")
    assert sha256("/tmp/b.tar.xz") == sha, "wrong Blender file"
    os.makedirs("/opt/blender", exist_ok=True)
    subprocess.run(["tar", "-xJf", "/tmp/b.tar.xz", "-C", "/opt/blender", "--strip-components=1"], check=True)
    os.remove("/tmp/b.tar.xz")
    print(subprocess.check_output([BLENDER, "-b", "--version"], text=True)[:60])


image = (
    modal.Image.debian_slim(python_version="3.12")
    .apt_install("libx11-6", "libxxf86vm1", "libxfixes3", "libxi6", "libxrender1", "libxkbcommon0", "libsm6",
                 "libice6", "libgl1", "libegl1", "libxext6", "fonts-liberation", "xz-utils")
    .run_function(fetch_blender, args=(URL, SHA), cpu=2.0, memory=4096, timeout=900)
)
app = modal.App("clay-film", image=image)
vol = modal.Volume.from_name(VOL)


def film_tag():
    """8 characters that change when any film file changes, so old pictures on the Volume are never taken for new ones."""
    f = pathlib.Path(__file__).parent / "manifest.json"
    if not f.exists(): return "nomanifest"
    mine = sorted(x["remote"] + x["sha256"] for x in json.loads(f.read_text()) if x["remote"].startswith("/L/"))
    return hashlib.sha256("".join(mine).encode()).hexdigest()[:8]


def film(name, pct, dev, f0, f1, only=(), expect=None, out=None, **env):
    out = out or f"/data/out/film{pct}-{film_tag()}"
    want = (list(only) or list(range(f0, f1))) if expect is None else expect
    return dict(name=name, script="/data/L/film.py", args=[out, "40", str(pct), str(f0), str(f1)], out=out, expect=want,
                env={"CYCLES_DEVICE": dev, "ONLY": ",".join(map(str, only)), **env})


def limit_for(n, sec):
    """Time limit for n pictures at sec each: a third spare, plus 8 minutes to start, build and key (keying took 93 s for
    the whole film on the Mac, so 8 minutes is generous)."""
    return min(3600, int(n * sec * 1.35) + 480)


def steps(dev, pct, sec=4.5):
    out = {
        "p2": dict(gpu="", limit=900, runs=[
            film("guard", 5, "CUDA", 0, FRAMES, [0], expect=[], out="/data/out/none") | {"want_fail": "NO GPU"},
            film("film builds and keys", 5, "NONE", 0, FRAMES, [27, 546], expect=[], out="/data/out/none", CHECK_ONLY="1")]),
        "p6": dict(gpu="L40S", limit=900, runs=[film("look", 100, dev, 0, FRAMES, LOOK)]),
    }
    for k, (f0, f1) in CHUNKS.items():
        out["p7" + k] = dict(gpu="L40S", limit=limit_for(f1 - f0, sec), runs=[film("film " + k, pct, dev, f0, f1)])
    return out


def whole(f):
    if f.stat().st_size <= 20000: return False
    with open(f, "rb") as h:
        h.seek(-12, 2); end = h.read()
    return end[4:8] == b"IEND"


@app.function(volumes={"/data": vol}, cpu=(4.0, 4.0), memory=(16384, 16384), max_containers=1, scaledown_window=2,
              single_use_containers=True, retries=0, timeout=240, startup_timeout=START)
def job(key, gpu, runs, limit):
    """Returns numbers only, never pictures. Never raises for its own faults, so the numbers always come home."""
    t0 = time.time(); out = {"key": key, "t0": t0, "runs": []}
    try:
        _work(out, key, gpu, runs, limit, t0)
    except Exception as e:
        out["error"] = repr(e)[:500]
    return out


def _work(out, key, gpu, runs, limit, t0):
    mark = pathlib.Path("/data/state") / key
    if mark.exists():                                              # a restarted container leaves here: no second draw
        out["error"] = "this step already started once"; return
    mark.parent.mkdir(parents=True, exist_ok=True); mark.write_text(str(t0)); vol.commit()

    def sh(c):
        return subprocess.run(c, shell=True, capture_output=True, text=True, timeout=10).stdout.strip()
    top = [0, 0]; stop = threading.Event()
    if gpu:
        cu = ctypes.CDLL("libcuda.so.1")
        for _ in range(10):                                        # known L4 start fault, Modal troubleshooting page
            if cu.cuInit(0) == 0: break
            time.sleep(0.5)
        else:
            out["error"] = "cuInit failed 10 times"; return
        out["card"] = sh("nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv,noheader")
        out["optix_files"] = sh("ldconfig -p | grep -i 'nvoptix\\|rtcore'")

        def watch():
            while not stop.wait(2):
                try: m, u = map(int, sh("nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader,nounits").split(","))
                except Exception: continue
                top[0], top[1] = max(top[0], m), max(top[1], u)
        threading.Thread(target=watch, daemon=True).start()
    else:
        want = json.loads(pathlib.Path("/data/manifest.json").read_text())
        out["bad_files"] = [f["remote"] for f in want if not os.path.exists("/data" + f["remote"]) or sha256("/data" + f["remote"]) != f["sha256"]]
        out["font_sha"] = sha256(FONT)
    for r in runs:
        left = limit - 25 - (time.time() - t0)
        if left < 20: out["runs"].append({"name": r["name"], "ok": False, "error": "no time left"}); continue
        ts = time.time(); tail = collections.deque(maxlen=25); said = []; pics = {}; ready = first = None
        p = subprocess.Popen([BLENDER, "-b", "--factory-startup", "--python-exit-code", "1", "-P", r["script"], "--", *r["args"]],
                             env={**os.environ, "HOME": "/tmp", **r["env"]}, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
        kill = threading.Timer(left, p.kill); kill.start()
        try:
            for line in p.stdout:
                tail.append(line.rstrip()[:240])
                if not line.startswith("@@"): continue
                print(line.rstrip(), flush=True); w = line.split()
                if len(w) > 2 and w[1] == "ready": ready = round(time.time() - ts, 1)
                elif len(w) > 2 and w[1].isdigit():
                    pics[int(w[1])] = float(w[2].rstrip("s")); first = first or round(time.time() - ts, 1)
                    if len(pics) % 25 == 0: vol.commit()
                elif len(said) < 20: said.append(line.rstrip()[:240])
            code = p.wait()
        finally:
            kill.cancel(); p.kill()
        vol.commit()
        have = {int(f.name[1:5]) for f in pathlib.Path(r["out"]).glob("f????.png") if whole(f)} if r["out"] else set()
        missing = sorted(set(r["expect"]) - have); wf = r.get("want_fail")
        ok = (code != 0 and any(wf in l for l in tail)) if wf else (code == 0 and not missing)
        out["runs"].append(dict(name=r["name"], ok=ok, code=code, ready=ready, first=first, seconds=round(time.time() - ts, 1),
                                pictures=pics, missing=missing, said=said, tail=[] if ok else list(tail)))
    stop.set(); out.update(gpu_mb=top[0], gpu_busy=top[1], ran=round(time.time() - t0, 1))


def table(sec=4.5, pct=100):
    """Worst case per step, and the expected bill at sec seconds a picture. The ledger refuses a step that could pass CAP."""
    expected = RESERVE
    for k, s in steps("CUDA", pct, sec).items():
        worst = (START + s["limit"] + GRACE + SLACK) * RATE[s["gpu"]]
        n = len(s["runs"][0]["expect"]) if k.startswith("p7") else (len(LOOK) if k == "p6" else 0)
        likely = (n * sec + (150 if k.startswith("p7") else 120)) * RATE[s["gpu"]]      # 150 s: start and keying, estimate
        expected += likely
        print(f"{k:4} {s['gpu'] or 'no card':8} limit {s['limit']:5} s   expected ${likely:.2f}   at most ${worst:.2f}")
        assert worst + RESERVE <= CAP
    print(f"expected total about ${expected:.2f} (cap ${CAP:.2f}), {sec} s a picture at {pct}%")
    assert expected <= CAP


# ---- the Mac side: the ledger and the cancel

def read_book(book):
    return json.loads(book.read_text()) if book.exists() else []


def save_book(book, led):
    tmp = book.with_suffix(".tmp")
    with open(tmp, "w") as f:
        f.write(json.dumps(led, indent=1)); f.flush(); os.fsync(f.fileno())
    os.replace(tmp, book)                                          # never a half-written ledger


def wait(fc, t0, clock):
    last = None
    while True:
        try:
            return fc.get(timeout=5)
        except FINAL as e:
            return {"error": repr(e)[:500]}
        except TimeoutError:                                       # Python's own class: only "not finished yet"
            pass
        except Exception as e:
            last = repr(e)[:300]; print("could not ask Modal, trying again:", last, flush=True); time.sleep(2)
        if time.time() - t0 > clock:
            return {"error": "stopped by our clock", "last_ask_error": last}


def cancel(fc):
    for _ in range(3):
        try:
            fc.cancel(terminate_containers=True); return True
        except Exception as e:
            print("cancel said:", repr(e)[:300], flush=True); time.sleep(2)
    print("!! CANCEL FAILED. Look with `modal app list` and `modal container list`, stop with `modal app stop <id>`.", flush=True)
    return False


def marker_there(key):
    try:
        return any(e.path.rsplit("/", 1)[-1] == key for e in vol.listdir("/state"))
    except Exception:
        return None


def _as_interrupt(signum, frame):
    raise KeyboardInterrupt


def run_step(step, dev, pct, again, book, spawn, started=marker_there, sec=4.5):
    """Books the step's worst price BEFORE renting, cancels on every way out that is not a result, then books the real upper bound."""
    assert dev in ("CUDA", "OPTIX"), "--dev is CUDA or OPTIX"
    assert pct in (67, 100), "--pct is 67 or 100"
    every = steps(dev, pct, sec)
    assert step in every, f"--step is p1 or one of {', '.join(every)}"
    s = every[step]; key = step + again; rate = RATE[s["gpu"]]; clock = START + s["limit"] + GRACE
    worst = (clock + SLACK) * rate
    assert key.isalnum(), "--again is letters or digits"
    with open(book.with_suffix(".lock"), "w") as lock:
        try: fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError: raise SystemExit("another step is running: one at a time")
        led = read_book(book); spent = sum(r["usd"] for r in led)
        assert key not in {r["key"] for r in led}, f"{key} already ran; a repeat needs --again b"
        assert spent + worst + RESERVE <= CAP, f"could pass the cap: spent ${spent:.2f}, this step up to ${worst:.2f}, build ${RESERVE:.2f}"
        entry = dict(key=key, gpu=s["gpu"], dev=dev, pct=pct, at=time.strftime("%F %T"), wall=None, usd=round(worst, 4),
                     result={"error": "nothing recorded: the Mac side died. The full price is kept"})
        led.append(entry); save_book(book, led)
        old = {g: signal.signal(g, _as_interrupt) for g in (signal.SIGTERM, signal.SIGHUP)}
        t0 = time.time(); fc = res = None
        try:
            fc = spawn(s, key)
            res = wait(fc, t0, clock)
        except KeyboardInterrupt:
            res = {"error": "stopped by hand"}; raise
        except Exception as e:
            res = {"error": repr(e)[:500]}
        finally:
            returned = bool(res) and "t0" in res                   # the container answered, so it has ended
            stopped = returned or (fc is not None and cancel(fc))
            wall = time.time() - t0; used = (wall + 5) * rate      # +5: idle window and shutdown
            entry.update(wall=round(wall, 1), usd=round(used if stopped else max(used, worst), 4),
                         result=res or {"error": "no result"})
            save_book(book, led)
            if not returned:
                entry["started_on_modal"] = started(key); save_book(book, led)
            for g, h in old.items(): signal.signal(g, h)
            print(json.dumps(entry, indent=1)[:6000])
            print(f"@@ upper bound so far ${sum(r['usd'] for r in led):.3f}, build not included", flush=True)
    res = entry["result"]
    return 0 if not res.get("error") and res.get("runs") and all(r.get("ok") for r in res["runs"]) else 1


@app.local_entrypoint()
def main(step: str, dev: str = "CUDA", pct: int = 100, again: str = "", sec: float = 4.5):
    here = pathlib.Path(__file__).parent
    if step == "p1":                                               # build the image by itself, rent nothing
        built = image.build(app); print("@@ image", built.object_id, flush=True)
        (here / "image-id.txt").write_text(built.object_id + "\n"); return

    def spawn(s, key):
        opts = dict(MACHINE[s["gpu"]], timeout=s["limit"])
        return job.with_options(**opts).spawn(key, s["gpu"], s["runs"], s["limit"])
    if step == "table":
        table(sec, pct); return
    code = run_step(step, dev, pct, again, here / "ledger-long.json", spawn, sec=sec)
    if code: sys.exit(code)
