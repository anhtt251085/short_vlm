#!/bin/bash
# Everything a fresh Linux machine needs to make an episode: two Python environments and the voice model (about 9 GB on disk).
#   bash model_lab/blender/setup.sh [folder]        # default: ~/episodes
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); to=${1:-$HOME/episodes}; mkdir -p "$to"
[ -x "$to/draw/bin/python" ] || uv venv -q --python 3.13 "$to/draw"
VIRTUAL_ENV=$to/draw uv pip install -q -r "$here/requirements.txt"
[ -x "$to/speak/bin/python" ] || uv venv -q --python 3.12 "$to/speak"
VIRTUAL_ENV=$to/speak uv pip install -q --extra-index-url https://download.pytorch.org/whl/cpu --index-strategy unsafe-best-match \
    "torch==2.7.1+cpu" "torchaudio==2.7.1+cpu" voxcpm==2.0.3 "misaki[en]==0.9.4" faster-whisper==1.2.1 speechbrain==1.1.2 pillow soundfile \
    "en_core_web_sm @ https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl"
"$to/speak/bin/python" -c "from huggingface_hub import snapshot_download as get; print('voice model:', get('openbmb/VoxCPM2'))"
"$to/draw/bin/python" -c "import bpy; print('Blender', bpy.app.version_string)"
echo "Ready. Draw with $to/draw/bin/python, speak with $to/speak/bin/python"
