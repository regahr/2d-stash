#!/bin/sh
# Once per computer: the voice repair gets its own Python in ~/.cache/clear-voice. The model (about 1 GB) downloads on first use.
set -e
uv venv -q --allow-existing -p 3.12 "$HOME/.cache/clear-voice/venv"
uv pip install -q -p "$HOME/.cache/clear-voice/venv/bin/python" torch==2.8.0 "transformers>=4.56,<6" numpy scipy soundfile soxr huggingface_hub
echo ready
