"""O recorte: SAM 2.1 com pontos e caixas, na grade da pintura grande (752 x 1200), devolvido em 376 x 600."""
import numpy as np, torch, os, hashlib, pickle
from PIL import Image
_m = None
def _model(dev):
    global _m
    if _m is None:
        from transformers import Sam2Model
        _m = (Sam2Model.from_pretrained('facebook/sam2.1-hiera-large', local_files_only=True).to(dev).eval(), dev)
    return _m
class Sam:
    """Coordenadas sempre em 376 x 600 (a grade do jogo). A imagem pode ser maior."""
    def __init__(self, path, dev=None):
        self.im = Image.open(path).convert('RGB'); self.k = self.im.width / 376
        self.dev = dev or ('cuda' if torch.cuda.is_available() and torch.cuda.mem_get_info()[0] > 3e9 else 'cpu')
        self.key = hashlib.sha256(np.array(self.im).tobytes()).hexdigest()[:16]
        os.makedirs('cache', exist_ok=True); self.f = f'cache/{self.key}.pkl'
        self.memo = pickle.load(open(self.f, 'rb')) if os.path.exists(self.f) else {}
        self.emb = None
    def mask(self, pts=(), neg=(), box=None, pick=None):
        """pick: None = a de maior nota; 0,1,2 = da menor para a maior área"""
        k = repr((tuple(map(tuple, pts)), tuple(map(tuple, neg)), box and tuple(box), pick))
        if k in self.memo: return np.unpackbits(self.memo[k])[:376 * 600].reshape(600, 376).astype(bool)
        m, dev = _model(self.dev)
        sx, sy = 1024 / 376, 1024 / 600; kw = {}
        if pts or neg:
            kw['input_points'] = torch.tensor([[[[x * sx, y * sy] for x, y in (*pts, *neg)]]], dtype=torch.float32, device=dev)
            kw['input_labels'] = torch.tensor([[[1] * len(pts) + [0] * len(neg)]], device=dev)
        if box: kw['input_boxes'] = torch.tensor([[[box[0] * sx, box[1] * sy, box[2] * sx, box[3] * sy]]], dtype=torch.float32, device=dev)
        with torch.no_grad():
            g = f'cache/{self.key}.pt'
            if self.emb is None and os.path.exists(g): self.emb = [e.to(dev) for e in torch.load(g)]
            if self.emb is None:
                px = torch.from_numpy(np.array(self.im.resize((1024, 1024), Image.BICUBIC))).permute(2, 0, 1).float()[None] / 255
                px = (px - torch.tensor([.485, .456, .406]).view(1, 3, 1, 1)) / torch.tensor([.229, .224, .225]).view(1, 3, 1, 1)
                self.emb = m.get_image_embeddings(px.to(dev)); torch.save([e.cpu() for e in self.emb], g)
            o = m(image_embeddings=self.emb, multimask_output=True, **kw)
            ms = torch.nn.functional.interpolate(o.pred_masks[0].float(), (1200, 752), mode='bilinear', align_corners=False)[0].cpu().numpy() > 0
        s = o.iou_scores.cpu().numpy()[0, 0]
        n = int(np.argmax(s)) if pick is None else int(np.argsort(ms.sum((1, 2)))[pick])
        z = np.array(Image.fromarray(ms[n].astype('uint8') * 255).resize((376, 600), Image.BOX)) > 127
        self.memo[k] = np.packbits(z); pickle.dump(self.memo, open(self.f, 'wb'))
        return z
