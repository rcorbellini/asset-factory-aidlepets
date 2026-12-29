"""Gera com várias referências. JSON: {nome: {p: texto, refs: [caminhos], w, h, n, rw, rh}}.
uso: v/bin/python g2.py prompts.json PASTA seeds [chaves]"""
import torch, sys, json, time, os, gc
from diffusers import Flux2KleinPipeline
from PIL import Image
P = json.load(open(sys.argv[1])); out = sys.argv[2]; seeds = [int(x) for x in sys.argv[3].split(',')]
only = sys.argv[4].split(',') if len(sys.argv) > 4 else list(P)
os.makedirs(out, exist_ok=True)
p = Flux2KleinPipeline.from_pretrained('black-forest-labs/FLUX.2-klein-4B', torch_dtype=torch.bfloat16)
p.text_encoder.to('cpu')
E = {}
with torch.no_grad():
    for k in only:
        E[k] = p.encode_prompt(prompt=P[k]['p'], device='cpu')[0]
p.text_encoder = None
gc.collect()
p.transformer.enable_group_offload(onload_device=torch.device('cuda'), offload_device=torch.device('cpu'), offload_type='block_level', num_blocks_per_group=4, use_stream=True)
p.vae.to('cuda'); p.vae.enable_tiling()
type(p)._execution_device = property(lambda s: torch.device('cuda'))
for k in only:
    for s in seeds:
        f = f'{out}/{k}_{s}.png'
        if os.path.exists(f):
            continue
        t = time.time(); kw = {}
        if P[k].get('refs'):
            kw['image'] = [Image.open(r).convert('RGB').resize((P[k].get('rw', 752), P[k].get('rh', 1200)), Image.NEAREST if Image.open(r).width < 500 else Image.LANCZOS) for r in P[k]['refs']]
        im = p(prompt_embeds=E[k].to('cuda'), width=P[k].get('w', 752), height=P[k].get('h', 1200), num_inference_steps=P[k].get('n', 6), guidance_scale=1.0, generator=torch.Generator('cpu').manual_seed(s), **kw).images[0]
        im.save(f); print(k, s, round(time.time() - t, 1), flush=True)
