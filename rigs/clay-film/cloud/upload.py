"""Run in this folder:   python upload.py            (first time)
python upload.py --force [--only /b/]   send again      python upload.py --check   no network
Creates the Volume (version 2), sends one put_file for each manifest line, then compares names and sizes on the Volume."""
import io, json, pathlib, sys
from render_on_modal import VOL, modal, sha256

HERE = pathlib.Path(__file__).parent
lines = json.loads((HERE / "manifest.json").read_text())
only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else "/"
stale = [x["local"] for x in lines if not pathlib.Path(x["local"]).is_file() or sha256(x["local"]) != x["sha256"]]
if stale: sys.exit(f"these changed since manifest.json was written, run manifest.py again: {stale}")
need = {"/L/film.py", "/L/scene.py", "/L/timeline.py"} - {x["remote"] for x in lines}
if need: sys.exit(f"manifest.json is not complete, missing {sorted(need)}")
# the copy that goes up holds no Mac paths
public = json.dumps([{k: x[k] for k in ("remote", "bytes", "sha256")} for x in lines], indent=1).encode()
send = [x for x in lines if x["remote"].startswith(only)]
print(f"{len(send)} files + manifest.json, {sum(x['bytes'] for x in send) / 1e6:.1f} MB")
if "--check" in sys.argv: sys.exit(0)

vol = modal.Volume.from_name(VOL, create_if_missing=True, version=2)
with vol.batch_upload(force="--force" in sys.argv) as batch:
    for x in send:
        batch.put_file(x["local"], x["remote"])
    batch.put_file(io.BytesIO(public), "/manifest.json")
there = {"/" + e.path.lstrip("/"): e.size for top in ("/L", "/manifest.json") for e in vol.listdir(top, recursive=True)}
bad = [x["remote"] for x in lines if there.get(x["remote"]) != x["bytes"]]
print(f"on the Volume and right: {len(lines) - len(bad)} of {len(lines)} files, {sum(x['bytes'] for x in lines) / 1e6:.1f} MB expected")
if bad: sys.exit(f"missing or wrong size: {bad}")
