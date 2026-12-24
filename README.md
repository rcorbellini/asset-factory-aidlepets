# Asset Factory

Veja a [travessia do Vulcão](examples/vulcao.mp4), a [receita de montagem](docs/cenas.md#vulcão) e o [checklist de arte do AIdlePets](https://github.com/rcorbellini/aidlepets/blob/main/docs/checklist-arte.md).

Para pets, consulte o [guia de arte, peças e animações](docs/arte-pets.md). Para a defesa, siga o [guia dos monstrinhos](docs/arte-monstrinhos.md). Para lugares, siga o [guia de cenários vivos](docs/arte-cenarios.md). A referência do AIdlePets é [Dunas · Estudo 2](art/dunas/estudo-2.png). [Reproduza a base e o pacote](docs/cenas.md#estudo-2).


Gerador de assets do projeto **asset-factory-aidlepets**.

[Ver o Mino em movimento](examples/mino/movimentos.gif) · [Pedir um bichinho](https://github.com/rcorbellini/asset-factory-aidlepets/issues/new?template=1-personagem.yml) · [Recriar as sete peças e os 20 clipes](docs/cardline.md#bolota-articulada-do-aidlepets)

[**Pedir um asset no GitHub**](https://github.com/rcorbellini/asset-factory-aidlepets/issues/new/choose) · [Os três formulários](docs/pedidos.md) · [O que o CardLine carrega](docs/cardline.md) · [Entregas](https://github.com/rcorbellini/asset-factory-aidlepets/releases)

Variações de sprites e cenários por imagem de referência, com geração local em série. Os perfis de exemplo leem arquivos do CardLine na pasta vizinha. O motor só conhece imagens, YAML e grafos JSON.

## Rodar no Ubuntu

Use Python 3.12, uv, Git, curl, fontes DejaVu e driver NVIDIA compatível com CUDA 12.8. A instalação testada ocupa cerca de 11 GB em runtime, além do cache do uv. Rode na raiz do repositório.

```bash
bash scripts/setup.sh   # primeira instalação, com rede
bash scripts/start.sh   # ComfyUI local, em primeiro plano
```

Em outro terminal, após o backend iniciar na porta 8188, execute uma rodada. A instalação já está pronta neste PC.

```bash
uv run --frozen asset-factory generate --profile profiles/praca.yaml --seed 104 --count 3 \
  --prompt 'a single lush green oak tree with a thick twisting brown trunk, dense rounded canopy, golden green sunlit foliage'
uv run --frozen asset-factory generate --profile profiles/trilha.yaml --seed 88 --count 3 \
  --prompt 'a curved cobblestone footpath through a forest meadow with small wildflowers, top down view'
uv run --frozen asset-factory replay runs/ID
```

Substitua ID pela pasta impressa pelo comando. Use --reference caminho.png para trocar a imagem e --output PASTA antes do subcomando para trocar o destino. O parâmetro count aceita 1 a 64 seeds consecutivas. Para liberar a GPU, encerre o backend com Ctrl+C.

## API local

Inicie um único processo, sem expor as portas na rede. Não há autenticação. A chamada aguarda o lote. Outra chamada simultânea à API recebe 409.

```bash
uv run --frozen uvicorn api:app --host 127.0.0.1 --port 8190
```

```bash
curl -fsS http://127.0.0.1:8190/runs -H 'Content-Type: application/json' \
  -d '{"profile":"praca","prompt":"a green oak tree","seed":104,"count":3}'
curl -fsS http://127.0.0.1:8190/runs/ID/sheet.png -o /tmp/prancha.png
curl -fsS -X POST http://127.0.0.1:8190/runs/ID/replay
```

O campo run traz o ID. GET /runs/ID/ARQUIVO entrega qualquer artefato da rodada. A API HTTP aceita nomes de perfis instalados em profiles/. Em Python, use asset_factory.generate(profile, prompt, seed=42, count=3, reference=None, output="runs") e asset_factory.replay(folder).

## Direção de arte

Copie um YAML e aponte reference e workflow relativamente ao perfil. Ajuste style, negative e a grade [largura, altura]. crop opcional usa [esquerda, topo, direita, base], com os limites finais exclusivos. As referências precisam estar disponíveis só na primeira rodada. Use imagens próprias ou autorizadas.

- cell define quantos pixels da difusão representam cada pixel final. O preparo mantém a proporção, centraliza e completa o canto direito e a base até múltiplos de oito. A saída descarta essa sobra e usa a mediana por canal do centro de cada célula. A grade é fixa e conhecida de antemão.
- palette em reference busca a cor mais próxima em CIELAB entre as cores visíveis da referência na grade, amostradas até 256. Use none para manter as cores geradas.
- mask em true fixa o recorte da referência com limiar de alfa 128. Funciona para variações da mesma silhueta. Use false para cenários opacos. Não há segmentação automática.
- scale amplia o PNG por vizinho mais próximo. denoise controla a liberdade da composição e strength controla a LoRA. Aumentar denoise pode deslocar detalhes para fora da máscara. Comece com os perfis testados e compare as mesmas seeds.
- O grafo usa img2img pelo VAE. A composição da referência também influencia o resultado. A transferência isolada de estilo para objetos de outra forma ainda não foi validada.

## Arquivos e reprodução

Cada rodada guarda reference.png em RGBA, input.png, profile.yaml, workflow.json, manifest.json e sheet.png. Cada seed tem prompt.json com o grafo executado, original.png do ComfyUI, native.png na grade e export.png ampliado. O manifesto inclui os hashes dos pesos, entradas e saídas, a revisão do backend, a GPU, o ambiente e a versão do código por hash. Os IDs de trabalho variam.

O replay confere os arquivos de entrada e o ambiente antes de gerar em outra pasta. Guarde a revisão do projeto e os pesos correspondentes. Não há promessa de igualdade entre drivers ou GPUs diferentes. Os dados locais de runs/ e runtime/ ficam fora do Git. O backend mantém cópias das entradas em runtime/ComfyUI/input.

Testes sem GPU com `uv run -q pytest -q`. Veja [pesquisa e validação](PESQUISA.md).

## Bosque modular

[Geleira em movimento](examples/geleira.mp4) · [Como reproduzir as placas, a rocha e os cristais](docs/cenas.md#geleira)

[Pântano em movimento](examples/pantano.mp4) · [Como reproduzir o barco, os juncos e o tronco](docs/cenas.md#pântano)

[Pedreira em movimento](examples/pedreira.mp4) · [Como reproduzir a grua e a picareta](docs/cenas.md#pedreira)

[Gruta em movimento](examples/gruta.mp4) · [Como reproduzir a trilha entre os cristais](docs/cenas.md#gruta)

[Pico em movimento](examples/pico.mp4) · [Como reproduzir a ponte, o pinheiro e o degelo](docs/cenas.md#pico)

[Veja a visita ao poço e a coleta no jogo](examples/bosque-agua.mp4), confira o [percurso original da fábrica](examples/bosque.mp4) ou rode `./scripts/jogar-bosque.sh` no Ubuntu com sessão gráfica. O exemplo já está compilado e dispensa ComfyUI, GPU e geração de imagens. Depois de instalar as dependências, a prévia roda offline.

- Use WASD ou as setas para andar. Passe atrás e depois na frente do pinheiro à esquerda. O pé decide a ordem de desenho e a copa fica translúcida quando esconde o explorador.
- Aproxime-se do arbusto com frutas vermelhas, abaixo e à esquerda do centro. Espaço colhe e as frutas voltam após seis segundos. É uma interação da prévia, sem inventário ou vínculo com o jogo.
- Esc fecha a janela. As margens densas, a água, as pedras e as bases das árvores impedem passagem. A tecla de movimento continua deslizando sobre o eixo livre.

Para criar outro conjunto, inicie o backend com `bash scripts/start.sh`. Em outro terminal, rode os comandos abaixo substituindo ID pelo nome da pasta impressa.

```bash
uv run --frozen asset-factory build-scene --profile bosque --seed 722
uv run --frozen asset-factory play runs/ID
uv run --frozen asset-factory record runs/ID /tmp/bosque.mp4
uv run --frozen asset-factory replay runs/ID
```

Com a API local ligada, `POST /scenes` recebe `{"profile":"bosque","seed":722}`. O retorno traz o ID e o manifesto. Use as mesmas rotas de leitura e reprodução de uma rodada normal. Os oito trabalhos são sequenciais. A geração e a reprodução precisam do ComfyUI. Para conferir a saída sem interface gráfica, abra preview.png, pieces.png ou grave o MP4 com record.

### Como o cenário é montado

A receita [scenes/bosque.yaml](scenes/bosque.yaml) descreve a direção de arte, as máscaras desenhadas para a guia, os pontos de apoio, os raios de colisão e a disposição das peças. Todas as medidas estão na grade 376 × 600. As posições são pares x e y, medidos a partir do canto superior esquerdo. Para deslocar uma peça pronta, altere sua posição em instances no scene.json de uma cópia do exemplo. A prévia recalcula a sombra e a colisão na próxima abertura.

A guia de composição original veio de ImageGen. Nesta etapa, a IA local faz oito passagens de img2img, uma para o terreno limpo e uma por peça. O contorno e o enquadramento são definidos pelo artista. As três coníferas, o carvalho, as duas pedras e o arbusto saem em PNGs com alfa. As árvores também têm copa e base separadas. A mata distante forma uma camada fixa. A água vem da guia, com 16 quadros de reflexos e correnteza gerados em código. O explorador é um sprite original desenhado em código. A prévia usa a mesma simulação para o teclado e para o vídeo.

O arquivo scene.json referencia as camadas, os objetos e os pontos do percurso. O mapa walkable.png usa branco para piso livre e preto para obstáculos fixos. As colisões dos objetos móveis são calculadas à parte. A pasta sources de cada rodada contém a receita congelada e os oito lotes com originais, parâmetros e hashes. O exemplo distribuído inclui apenas as peças, as prévias e o cenário pronto. Para reproduzi-lo, execute build-scene com a seed 722. Para outra composição, prepare uma receita e uma guia próprias. O compilador usa essas máscaras. A queda de água é opcional.

## Peças animáveis e reexportação

[Receita, gomos, estados, API e regeneração de uma peça](docs/cenas.md). Todo cenário gerado inclui a pasta bundle para o consumidor.

## Estrutura de cenário no Blender

`uv run --frozen asset-layout layouts/pico-neve.yaml` monta o lugar no Blender sem tela e exporta profundidade, contornos, uma máscara por objeto e a receita do cenário, com a composição exata do layout. Depois, `uv run --frozen asset-paint runs/layout-ID` pinta a estrutura com os ControlNets de profundidade e contorno no estilo da Praia e do Bosque. `uv run --frozen asset-kit layouts/pico-neve.yaml` monta o mesmo lugar com os próprios pixels das peças do Bosque, recoloridos para a neve, e é o caminho que chega no traço do Bosque. Pelo GitHub, os pedidos Instalar, Cenário 3D e Escolher pintura fazem o mesmo sem terminal. Veja [docs/cenas.md](docs/cenas.md#estrutura-no-blender).

## Cenário a partir de uma referência

`uv run --frozen asset-scene-draft pintura.png --name pico-neve --style "..."` monta, sem GPU, a guia, o perfil e o rascunho da receita de um lugar novo no padrão da Praia e do Bosque, com uma prévia marcada para revisar. Veja [docs/cenas.md](docs/cenas.md#receita-a-partir-de-uma-referência).

## Personagem a partir de uma referência

`uv run --frozen asset-character referencia.png --name golem-de-brasa --stage adulto --body golem --element brasa` recorta o personagem, reduz para o quadro nativo de 48 px com a paleta da referência e monta o kit dos 18 clipes do CardLine, com atlas de 384 px, manifesto e âncoras por quadro. Use `--crop esquerda,topo,direita,base` numa prancha. Roda sem GPU e confere o kit com `cardline_spec.check_kit` antes de entregar. Esta passada move o corpo inteiro. O contrato e as próximas etapas estão em [docs/cardline.md](docs/cardline.md).

## Atores articulados

Use `uv run --frozen asset-actor actors/crab.yaml` ou POST /actors/crab. Para repetir, use `uv run asset-factory replay runs/ID`. O lote inclui a receita portátil, partes PNG, uma tira de prévia, GIF e manifest.json. O exemplo de caranguejo é uma prova técnica. Para substituir o desenho, use peças PNG com transparência e ajuste os pontos conforme .agents/skills/ator-modular/SKILL.md. A articulação exige preparação artística. Não há treinamento nem segmentação automática.

A grade é livre até 512 por lado. Os índices começam em zero. Para cada pose, start e ticks indicam começo e duração em oitavos de segundo. Desenhe cada peça em at menos feet, com a origem nos pés do ator. Espelhe essa diferença para virar. As âncoras já incorporam o movimento de cada peça. Para ataque e magia, alinhe o início de impact ao instante de contato do jogo. O sinal release solta o efeito independente. O consumidor decide trajetória, transição entre clipes e efeitos de jogo. A tira horizontal já inclui os efeitos, use-a só para inspeção ou reprodução achatada.

## Praia

A [Enseada do Kraken](docs/cenas.md#praia-no-estudo-2) usa a base aprovada de 376 × 600 e as peças da [receita do Estudo 2](scenes/praia-estudo-2.yaml). Veja o [Mino indo do barco ao banho](examples/praia-estudo-2.mp4). Para gerar o pacote atual sem GPU, rode `PYTHONPATH=. uv run --frozen python scripts/painted_scene.py scenes/praia-estudo-2.yaml /tmp/enseada`.

### Praia original de seed 813

Abra a [prévia em movimento](examples/praia.mp4) ou rode `uv run --frozen asset-factory play examples/praia`. Para recriar com ComfyUI use `uv run --frozen asset-factory build-scene --profile praia --seed 813`. Para empacotar a versão guardada sem GPU use `uv run --frozen asset-bundle examples/praia --recipe scenes/praia.yaml`.
