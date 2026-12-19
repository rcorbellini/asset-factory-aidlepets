#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
uv sync --frozen
revision=a9d0f809a72b3987c2eb14592d2d8911493578fa
mkdir -p runtime
if [ ! -d runtime/ComfyUI/.git ]; then
    git clone --no-checkout --depth 1 https://github.com/Comfy-Org/ComfyUI.git runtime/ComfyUI
    git -C runtime/ComfyUI fetch --depth 1 origin "$revision"
    git -C runtime/ComfyUI checkout --detach "$revision"
fi
test "$(git -C runtime/ComfyUI rev-parse HEAD)" = "$revision" || { echo "Confira a versão em runtime/ComfyUI."; exit 1; }
uv venv --allow-existing runtime/venv --python 3.12
uv pip install --python runtime/venv/bin/python --index-url https://download.pytorch.org/whl/cu128 torch==2.9.1 torchvision==0.24.1 torchaudio==2.9.1
uv pip install --python runtime/venv/bin/python -r backend.lock
# O Blender da etapa de estrutura, como pacote Python fixado por hash. Roda sem tela, no processador.
uv venv --allow-existing runtime/blender --python 3.11
uv pip install --python runtime/blender/bin/python --require-hashes -r blender.lock
bash scripts/models.sh
bash scripts/controlnet.sh
runtime/venv/bin/python scripts/convert.py
