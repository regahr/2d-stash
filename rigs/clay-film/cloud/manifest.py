"""python3 manifest.py   writes manifest.json for the long film: one line per file to upload (local, remote, bytes, sha256).
Run it again after any film file changes. It stops if a file is missing or is a link."""
import hashlib, json, pathlib, sys
M = pathlib.Path(__file__).resolve().parent; KIT = M.parent
FILES = ["film.py", "scene.py", "timeline.py", "rig.py", "bones.py", "dino.npz", "people.npz", "hands.npz", "long.npz", "flag.png"]


def line(path, remote):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while b := f.read(1 << 20): h.update(b)
    return dict(local=str(path), remote=remote, bytes=path.stat().st_size, sha256=h.hexdigest())


missing = [f for f in FILES if not (KIT / f).is_file() or (KIT / f).is_symlink()]
if missing: sys.exit(f"missing or linked: {missing}; manifest NOT written")
out = [line(KIT / f, "/L/" + f) for f in FILES]
(M / "manifest.json").write_text(json.dumps(out, indent=1))
print(f"manifest.json: {len(out)} files, {sum(x['bytes'] for x in out) / 1e6:.1f} MB")
