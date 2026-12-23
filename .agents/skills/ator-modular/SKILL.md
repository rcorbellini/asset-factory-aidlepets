---
name: ator-modular
description: Use ao criar sprites articulados, poses, movimentos e efeitos de poderes de bichinhos, monstros e chefes no Asset Factory.
---

Duplique actors/crab.yaml. Use o perfil artístico da família para explorar silhuetas com generate. Escolha uma referência mestre. Preserve proporções e paleta entre poses. Faça as peças em PNG RGBA nativo ou linhas de pixels da receita. Complete o que aparece atrás de cada junta. Não difunda cada quadro isoladamente.

Defina size e feet fixos. Cada peça tem at local, rows ou png relativo à receita. Cada âncora usa [peça, x, y] local. Use move em pixels inteiros, relativo ao repouso. Planos far, floor, ground e air aparecem só em show. O corpo usa body. Separe sombra, projétil, sinal de área e impacto. Confira a origem em ambos os sentidos e o contato dos pés. Para chefe, crie também os clipes das fases próprias dele.

Rode uv run --frozen asset-actor actors/crab.yaml e uv run -q pytest -q. Confira sheet.png e preview.gif em movimento. Inspecione cada PNG separado, os tempos a 8 Hz e o primeiro quadro de idle. Compare o replay. A prévia reúne os planos. No jogo use as partes para separar a ordem de desenho. O impacto segue o relógio da simulação. Nunca grave dano na arte.

Para trocar silhuetas, deixe a variante com visible falso. No quadro da troca use hide na peça antiga e show na nova. Redefina anchors no mesmo quadro para os pontos de saída que mudaram de peça. Veja a pinça fechada no impacto de attack e os planos warning, bubble e splash em cast. A animação de demonstração mostra os efeitos na grade local. O consumidor posiciona o impacto no alvo.

Para um bichinho do AIdlePets use primeiro asset-character e docs/cardline.md. O modo mino usa a paleta da imagem original e a guia de sete peças em art/mino/partes.png. O modo bolota reutiliza o encaixe com outra prancha na mesma disposição. Confira os 20 clipes em clips, incluindo o passo alternado, o piscar de olhos fechados, o soco no quadro 6 e os contatos de beber e colher no quadro 4. Use scripts/qa_character.py com o petlayers.js do AIdlePets. O nome cardline na pasta de entrega é histórico. Não publique uma troca de espécie para testar um único indivíduo.
