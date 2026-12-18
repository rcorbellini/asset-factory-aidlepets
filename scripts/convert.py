"""Adapta os nomes Diffusers para o leitor Kohya do ComfyUI, sem alterar tensores."""

from pathlib import Path

from safetensors.numpy import load_file, save_file

folder = Path(__file__).resolve().parents[1] / "runtime/ComfyUI/models/loras"
weights = load_file(folder / "sedatal-pixel.safetensors")
converted = {}
for key, tensor in weights.items():
    layer, direction = key.split(".lora.")
    name = "lora_" + layer.replace(".", "_") + ".lora_" + direction
    converted[name] = tensor
if len(converted) != len(weights):
    raise ValueError("Há chaves duplicadas na LoRA.")
save_file(converted, folder / "sedatal-kohya.safetensors")
