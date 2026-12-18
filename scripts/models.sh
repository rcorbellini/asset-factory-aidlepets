#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/../runtime/ComfyUI/models"
fetch() {
    if ! echo "$3  $2" | sha256sum -c --status 2>/dev/null; then
        curl -fL --speed-time 45 --speed-limit 1000 --retry 4 -C - "https://huggingface.co/$1?download=true" -o "$2.part"
        echo "$3  $2.part" | sha256sum -c -
        mv "$2.part" "$2"
    fi
}
fetch SedatAl/pixel-art-LoRa/resolve/54ed39696bebc825817a6d9dc630dd4c50edc813/pytorch_lora_weights.safetensors loras/sedatal-pixel.safetensors ad5034703699e910d5f9525ea5db64abcbd8d7396ff8f771c09403f3adb048ad
fetch Comfy-Org/stable-diffusion-1.5/resolve/9cfd069101959ca3828bf9c04a4419870832b74f/v1-5-pruned-emaonly-fp16.safetensors checkpoints/v1-5-pruned-emaonly-fp16.safetensors e9476a13728cd75d8279f6ec8bad753a66a1957ca375a1464dc63b37db6e3916
