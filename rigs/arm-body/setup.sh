#!/bin/sh
# Once per machine. Pinned wheels only, pinned model files checked by sha256. Needs uv, curl, unzip, ffmpeg.
set -eu
HERE=$(cd "$(dirname "$0")" && pwd)
. "$HERE/env.sh"
UV=$(command -v uv)
mkdir -p "$ARM_BODY_HOME/home" "$ARM_BODY_HOME/dl"
clean() { env -i HOME="$ARM_BODY_HOME/home" PATH="$CLEAN_PATH" UV_CACHE_DIR="$ARM_BODY_HOME/uvcache" "$@"; }
[ -x "$ARM_BODY_HOME/venv/bin/python" ] || clean "$UV" venv -q -p 3.12 "$ARM_BODY_HOME/venv"
clean "$UV" pip install -q --python "$ARM_BODY_HOME/venv/bin/python" --only-binary=:all: -r "$HERE/requirements.txt"
cd "$ARM_BODY_HOME/dl"
for f in mhr-assets-v1-common.zip mhr-assets-v1-lod1.zip; do
  [ -f "$f" ] || clean curl -fsSL -o "$f" "https://github.com/facebookresearch/MHR/releases/download/v1.2.2/$f"
done
clean shasum -a 256 -c "$HERE/assets.sha256"
for f in mhr-assets-v1-common.zip mhr-assets-v1-lod1.zip; do clean unzip -qo "$f" -d "$ARM_BODY_HOME/assets"; done
echo "ready: $ARM_BODY_HOME"
