# Brotinho

Bolota de Folha. Cada afinidade secundária abre uma flor diferente na haste. O broto lança uma semente no quadro 6 do ataque. A folha direita alcança o fruto e a boca encontra a água no quadro 4 de cada gesto.

[Movimentos](../../examples/brotinho/movimentos.gif) · [Todas as animações](../../examples/brotinho/preview.gif)

No formulário Personagem, escolha **Redesenhar como Brotinho**, nome `brotinho`, Adulto, Bolota e Folha. Envie [o sprite original](referencia.png). A prancha [partes.png](partes.png) foi desenhada com ImageGen a partir do original. O ComfyUI usa a paleta da referência, a seed derivada de seus pixels e o perfil `profiles/brotinho.yaml`. O módulo `sprout_rig.py` articula as sete peças em grade de 48 px.

Para repetir na raiz da fábrica com os modelos instalados, rode

```sh
uv run asset-character art/brotinho/referencia.png --name brotinho --stage adulto --body bolota --element folha --rig brotinho
```

A API recebe o PNG no corpo de `POST /characters?name=brotinho&body=bolota&element=folha&stage=adulto&rig=brotinho`. A entrega guarda as peças, as quatro camadas, os clipes, a seed e o workflow. Preserve a camada local do emblema de Folha ao importar para o AIdlePets.
