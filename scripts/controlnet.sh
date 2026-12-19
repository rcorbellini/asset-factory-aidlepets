#!/usr/bin/env bash
# Baixa os ControlNets de profundidade e contorno da etapa 3 (SD 1.5, FP16, uns 1,4 GB).
# A primeira execução grava em controlnet.lock a revisão e o SHA-256 que o próprio Hugging Face publica para cada
# arquivo. As seguintes só aceitam esses valores. Com um controlnet.lock versionado na raiz, vale o dele. Sem ele,
# o lock fica em runtime/controlnet.lock, fora do git, para não travar a atualização por issue. O pedido [Instalar]
# mostra o conteúdo na issue; faça o commit dele na raiz para fixar a versão.
set -eu
cd "$(dirname "$0")/.."
repo=comfyanonymous/ControlNet-v1-1_fp16_safetensors
lock=controlnet.lock
test -s "$lock" || lock=runtime/controlnet.lock
dir=runtime/ComfyUI/models/controlnet
mkdir -p "$dir" runtime
if [ ! -s "$lock" ]; then
    rev=$(curl -fsS "https://huggingface.co/api/models/$repo/revision/main" | python3 -c 'import json,sys; print(json.load(sys.stdin)["sha"])')
    curl -fsS "https://huggingface.co/api/models/$repo/tree/$rev" | python3 -c '
import json, sys
wanted = ("control_v11f1p_sd15_depth_fp16.safetensors", "control_v11p_sd15_lineart_fp16.safetensors")
files = {f["path"]: f["lfs"]["oid"] for f in json.load(sys.stdin) if f.get("lfs")}
for name in wanted:
    print(sys.argv[1], name, files[name])
' "$rev" > "$lock.part"
    test "$(wc -l < "$lock.part")" -eq 2
    mv "$lock.part" "$lock"
fi
while read -r rev file sha; do
    target="$dir/$file"
    if ! echo "$sha  $target" | sha256sum -c --status 2>/dev/null; then
        curl -fL --speed-time 45 --speed-limit 1000 --retry 4 -C - "https://huggingface.co/$repo/resolve/$rev/$file?download=true" -o "$target.part"
        echo "$sha  $target.part" | sha256sum -c -
        mv "$target.part" "$target"
    fi
done < "$lock"
