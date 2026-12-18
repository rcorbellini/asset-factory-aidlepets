# Bosque • Clareira do Ent

O carvalho com raízes expostas domina o alto à esquerda. A cascata desce pela margem oposta até um poço. O tronco caído com cogumelos e as bagas marcam a parte baixa. As copas alternam agulhas em azul-petróleo e folhas douradas. A grama do centro tem contraste menor para destacar o time e os invasores.

A captura enviada inspirou a paleta e o tratamento da vegetação. Ela fica fora do Git. A primeira passagem direta de img2img colocou água ou árvores sobre o combate. A guia original clareira.png foi criada com ImageGen a partir dessa direção visual. A partir dela, a produção dos candidatos funciona localmente com o Asset Factory.

A escolha para avaliar no jogo é bosque-722.png, com 376 × 600 pixels para o espaço lógico de 188 × 300. O perfil bosque-188 produz uma alternativa na resolução lógica, com ampliação inteira de 2× e menos transformação. Em ambas as versões, o riacho é parte da pintura. Não há colisões, oclusão ou mudança nas entradas dos inimigos. Ainda falta validar com a luta real.

Com o ComfyUI iniciado, rode na raiz do Asset Factory.

```bash
uv run --frozen asset-factory generate --profile profiles/bosque.yaml --seed 722 --count 1 \
  --prompt 'a (wide open grassy meadow in the center:1.35), ancient woodland glade, soft green grass and tiny white wildflowers, a narrow blue stream winding along the far right edge, mossy boulders, berry bushes and ferns'
```
