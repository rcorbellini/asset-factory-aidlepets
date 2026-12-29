#!/usr/bin/env bash
# Monta o pintor num PC novo: o ambiente, os modelos (uns 16 GB) e o atalho que os scripts da oficina usam. Pede placa NVIDIA de 8 GB.
set -euo pipefail
cd "$(dirname "$0")/.."
uv sync
test -x oficina/v/bin/python || uv venv oficina/v --python 3.12
uv pip install --python oficina/v/bin/python -r oficina/requisitos.lock --torch-backend cu128
test -e "$HOME/gerador-cenarios" || ln -s "$PWD/oficina" "$HOME/gerador-cenarios"
HF_HOME="$PWD/oficina/hf" oficina/v/bin/python - <<'PY'
from huggingface_hub import snapshot_download
snapshot_download("black-forest-labs/FLUX.2-klein-4B")
snapshot_download("facebook/sam2.1-hiera-large")
PY
echo "O pintor está pronto."
