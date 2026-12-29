"""O recorte com SAM numa pintura de qualquer tamanho: as coordenadas e a máscara são as da imagem"""
import numpy as np, torch, hashlib, os
from PIL import Image
from sam import _model
class SamX:
    def __init__(self, im, dev='cpu'):
        self.im = (Image.open(im) if isinstance(im, str) else im).convert('RGB'); self.dev = dev; self.emb = None
        self.f = 'cache/x' + hashlib.sha256(np.array(self.im).tobytes()).hexdigest()[:16] + '.pt'
    def __call__(self, pts=(), neg=(), box=None, pick=None):
        m, dev = _model(self.dev); W, H = self.im.size; sx, sy = 1024 / W, 1024 / H; kw = {}
        if pts or neg:
            kw['input_points'] = torch.tensor([[[[x * sx, y * sy] for x, y in (*pts, *neg)]]], dtype=torch.float32, device=dev)
            kw['input_labels'] = torch.tensor([[[1] * len(pts) + [0] * len(neg)]], device=dev)
        if box: kw['input_boxes'] = torch.tensor([[[box[0] * sx, box[1] * sy, box[2] * sx, box[3] * sy]]], dtype=torch.float32, device=dev)
        with torch.no_grad():
            if self.emb is None:
                if os.path.exists(self.f): self.emb = [e.to(dev) for e in torch.load(self.f)]
                else:
                    px = torch.from_numpy(np.array(self.im.resize((1024, 1024), Image.BICUBIC))).permute(2, 0, 1).float()[None] / 255
                    px = (px - torch.tensor([.485, .456, .406]).view(1, 3, 1, 1)) / torch.tensor([.229, .224, .225]).view(1, 3, 1, 1)
                    self.emb = m.get_image_embeddings(px.to(dev)); torch.save([e.cpu() for e in self.emb], self.f)
            o = m(image_embeddings=self.emb, multimask_output=True, **kw)
            ms = torch.nn.functional.interpolate(o.pred_masks[0].float(), (H, W), mode='bilinear', align_corners=False)[0].cpu().numpy() > 0
        s = o.iou_scores.cpu().numpy()[0, 0]
        return ms[int(np.argmax(s)) if pick is None else int(np.argsort(ms.sum((1, 2)))[pick])]
