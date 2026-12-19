# O que o CardLine carrega

A fábrica entrega no formato que o CardLine já lê, para que um pedido vire arquivo do jogo sem conversão à mão. As medidas ficam em `cardline_spec.py`, que confere cada entrega antes de ela sair. Elas vêm do próprio CardLine: `cardline/web/pets/*/manifest.json`, `scripts/bichinho_atlas_384.py`, `tests/test_petlayers.py` e a tabela "As medidas" de `docs/bichinho-arte.md`. Quando o jogo mudar uma medida, mude `cardline_spec.py` e os testes no mesmo commit.

## Personagem

O bichinho redesenhado tem quadro nativo de 48 px. A página usa o atlas ampliado 8 vezes.

- **Pasta do modelo:** `cardline/web/pets/NOME/` para adulto e veterano, `child/` para filhote e `young/` para jovem.
- **Manifesto:** versão 1, `frameSize` 384, 4 colunas, 12 quadros base, `origin` [192, 365]. O pé do idle termina na linha 365 do atlas.
- **Clipes:** os 18 do jogo, com quadros e tempo fixos. O ataque, o crítico e o poder soltam no quadro 6 (`releaseFrame`).

| Clipe | Quadros | ms | Repete |
|---|---|---|---|
| idle, walk | 8 | 150, 100 | sim |
| run | 8 | 72 | sim |
| attack, critical, power | 12 | 95, 85, 104 | não |
| hurt | 5 | 82 | não |
| dodge | 8 | 78 | não |
| eat | 8 | 115 | sim |
| sleep | 6 | 240 | sim |
| blink | 4 | 72 | não |
| victory | 10 | 110 | não |
| defeat | 8 | 130 | não |
| guard, watch | 6 | 132, 142 | sim |
| happy | 8 | 110 | sim |
| angry, sad | 6 | 110, 145 | sim |

- **Atlas:** `body.png` guarda o ataque, e cada outro clipe tem `pose-CLIPE.png`. São 4 colunas de 384 px, RGBA com transparência binária, sem quadro vazio e sem pixel na beira.
- **Âncoras:** pelo menos 14 por quadro, em pixels inteiros do atlas (cabeça, olhos, ombros, mãos, pés, projétil, carta, chapéu e o resto da lista em `cardline_spec.ANCHORS`).
- **Quadro parado:** `cardline/petNOME_art/FASE.png`, 48×48, com o pé na linha 45.
- **Paleta:** até 32 cores, tiradas da referência. `skinColors` guarda a rampa do tom dominante em cinco degraus de luz para a tinta e o brilhante.

## Cenário

O pacote `bundle/` segue o formato 1 de `docs/cenas.md`. No CardLine, importe com `scripts/import_scene.py`.

## Peça avulsa

| Tipo | Tela | Pé |
|---|---|---|
| Item do rancho | 32×32 | (16, 31) |
| Coisa do cenário | 64×64 | (32, 60) |
| Monstrinho | 28×28 | (14, 26) |
| Ícone de único | 24×24 | centrado |
| Ícone de equipamento, comida e relíquia | 12×12 | centrado |

## Da referência ao kit

1. **Pedido:** o formulário Personagem recebe o nome da espécie, a fase, o corpo, o elemento, a imagem e, numa prancha, a caixa do personagem.
2. **Recorte:** a fábrica usa o alfa do PNG ou tira o fundo liso ligado à borda e fica só com a maior mancha, para deixar de fora textos e outros desenhos do recorte. Um contorno escuro sobre fundo escuro pode se perder. Prefira PNG transparente.
3. **Pixel nativo:** a paleta sai só dos pixels do personagem, e cada pixel de 48 px recebe a cor mais comum do seu bloco, sem pontilhado. A altura do corpo segue a fase: 27, 33, 40 e 44 px.
4. **Movimento:** cada clipe move o corpo inteiro em pixels inteiros, com antecipação antes do quadro 6 nos golpes, o clarão branco no dano e no crítico, o brilho no poder e o corpo deitado no sono e na derrota.
5. **Atlas e manifesto:** cada quadro nativo é ampliado 8 vezes, sobe 3 px para o pé cair na linha 365 e recebe as âncoras tiradas da caixa do corpo.
6. **Conferência:** `cardline_spec.check_kit` confere manifesto, clipes, quadros, atlas, transparência, âncoras e pé. Se falhar, o pedido recebe asset-erro e nada é publicado.
7. **Entrega:** o ZIP repete os caminhos do CardLine, com `relatorio.md`, `sheet.png`, `preview.gif` e `recorte.png`. No CardLine, a skill receber-ator liga a espécie em `petart.MODULAR_SPECIES` e confere no navegador.

Na linha de comando, sem GPU:

```bash
uv run --frozen asset-character referencia.png --name golem-de-brasa --stage adulto --body golem --element brasa --crop 730,35,975,272
```

## Próximas etapas

A primeira passada entrega um kit que carrega e se mexe, mas ainda não substitui o trabalho de arte. O que falta, em ordem:

1. **Rig:** separar cabeça, tronco, braços, pernas e peças como os cristais, a partir de máscaras desenhadas ou sugeridas, e animar as juntas com os movimentos de cada corpo, como `scripts/bichinho_rig_especies.py` faz no CardLine.
2. **Olhos:** o piscar e as expressões de feliz, bravo e triste precisam dos olhos como peça própria.
3. **Camadas:** o segundo elemento nos ombros, os nove chapéus, a carta do lendário e o enfeite do veterano.
4. **Equipamento:** os seis tipos do jogo (elmo, óculos, lenço, amuleto, luvas e botas) em simples, épico e lendário. O jogo não tem armadura, então uma peça assim precisa virar um desses tipos ou uma regra nova no CardLine.
5. **Estilo:** uma passada de img2img no perfil da família para aproximar a paleta e a luz da bíblia de arte, com o contorno seletivo e a luz de cima à esquerda.
