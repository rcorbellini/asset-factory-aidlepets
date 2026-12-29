"""Como o g2, mas o texto é codificado na placa (em partes) e fica guardado em emb/. uso: v/bin/python g3.py prompts.json PASTA seeds [chaves]"""
import torch, sys, json, time, os, gc, hashlib
from diffusers import Flux2KleinPipeline
from PIL import Image
P = json.load(open(sys.argv[1])); out = sys.argv[2]; seeds = [int(x) for x in sys.argv[3].split(',')]
only = sys.argv[4].split(',') if len(sys.argv) > 4 and sys.argv[4] else list(P)
os.makedirs(out, exist_ok=True); os.makedirs('emb', exist_ok=True)
path = lambda k: 'emb/' + hashlib.sha256(P[k]['p'].encode()).hexdigest()[:20] + '.pt'
todo = [k for k in only if any(not os.path.exists(f'{out}/{k}_{s}.png') for s in seeds)]
if not todo: sys.exit()
p = Flux2KleinPipeline.from_pretrained('black-forest-labs/FLUX.2-klein-4B', torch_dtype=torch.bfloat16)
cuda, cpu = torch.device('cuda'), torch.device('cpu')
miss = [k for k in todo if not os.path.exists(path(k))]
if miss:
    from accelerate import cpu_offload
    te = p.text_encoder; cpu_offload(te, execution_device=cuda)
    with torch.no_grad():
        for k in miss:
            t = time.time(); e = p.encode_prompt(prompt=P[k]['p'], device='cuda')[0].to('cpu'); torch.save(e, path(k)); print('texto', k, round(time.time() - t, 1), flush=True)
p.text_encoder = None; gc.collect(); torch.cuda.empty_cache()
p.transformer.enable_group_offload(onload_device=cuda, offload_device=cpu, offload_type='block_level', num_blocks_per_group=4, use_stream=True)
p.vae.to('cuda'); p.vae.enable_tiling()
type(p)._execution_device = property(lambda s: torch.device('cuda'))
for k in todo:
    e = torch.load(path(k)).to('cuda')
    for s in seeds:
        f = f'{out}/{k}_{s}.png'
        if os.path.exists(f): continue
        t = time.time(); kw = {}
        if P[k].get('refs'):
            if P[k].get('cru'): kw['image'] = [Image.open(r).convert('RGB') for r in P[k]['refs']]  # já no tamanho certo
            else: kw['image'] = [Image.open(r).convert('RGB').resize((P[k].get('rw', 752), P[k].get('rh', 1200)), Image.NEAREST if Image.open(r).width < 500 else Image.LANCZOS) for r in P[k]['refs']]
        im = p(prompt_embeds=e, width=P[k].get('w', 752), height=P[k].get('h', 1200), num_inference_steps=P[k].get('n', 6), guidance_scale=1.0, generator=torch.Generator('cpu').manual_seed(s), **kw).images[0]
        im.save(f); print(k, s, round(time.time() - t, 1), flush=True)
