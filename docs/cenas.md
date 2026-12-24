# Do conceito às peças animadas

Antes de montar a receita, leia o [guia de cenários vivos](arte-cenarios.md) e planeje as passagens e os contatos.

## Estudo 2

Para o AIdlePets, siga a [referência aprovada](arte-cenarios.md) em cada nova base. Na raiz da fábrica, reproduza o estudo sem GPU. A guia original é a entrada preservada. A seed da criação da guia não está disponível. O processo abaixo reproduz a conversão e os recortes a partir dela.

```bash
PYTHONPATH=. uv run --frozen python scripts/scene_study.py art/dunas/guia.png /tmp/proposta.png
uv run --frozen pytest -q tests/test_painted_scene.py -k dunes
```

Ajuste central sem esticar para 1128 × 1800 por vizinho mais próximo, amostragem em células de 3 × 3 e redução por corte mediano para 64 cores sem difusão de erro. Confira se o ajuste central preservou os marcos. Se a guia já foi desenhada na grade de destino, use o original nativo. A prova com o elenco e a aprovação da base vêm antes da separação.

Para reconstruir as Dunas já aprovadas, rode o comando abaixo. A [receita](../scenes/dunas.yaml) declara a grade, a máscara de passeio, contatos, polígonos e pivôs em pixels da base. Para outra cena, use sua própria receita. O valor padrão sem `size` preserva o formato anterior de 1024 × 1536.

```bash
PYTHONPATH=. uv run --frozen python scripts/painted_scene.py scenes/dunas.yaml /tmp/oasis
```

A função de recorte retira obelisco, coluna e palmeira, recompõe o piso oculto dentro da paleta e separa cinco grupos de folhas. O teste compara o resultado remontado com a base pixel a pixel. A queda, as ondas e o escaravelho são desenhados no [AIdlePets](https://github.com/rcorbellini/aidlepets/blob/main/docs/cenas-modulares.md#dunas). As receitas seguintes registram os fluxos anteriores de cada lugar.

## Fluxo curto do Bosque

Rode os comandos na raiz. Para difusão, deixe `bash scripts/start.sh` em outro terminal. A exportação do exemplo aprovado funciona offline e dispensa a GPU.

```bash
uv run --frozen asset-bundle examples/bosque --recipe scenes/bosque.yaml
```

Para criar outra rodada, variar só o carvalho e reproduzir a variação, use o caminho que cada comando imprime.

```bash
lote=$(uv run --frozen asset-factory build-scene --profile bosque --seed 722)
novo=$(uv run --frozen asset-factory remake "$lote" oak --seed 913)
uv run --frozen asset-factory play "$novo"
uv run --frozen asset-factory record "$novo" /tmp/bosque.mp4
uv run --frozen asset-factory replay "$novo"
```

A API usa POST /scenes com {"profile":"bosque","seed":722}. POST /runs/ID/remake recebe {"name":"oak","seed":913}. GET /runs/ID/bundle/bundle.json lista os PNGs, acessíveis em GET /runs/ID/bundle/NOME.png. POST /runs/ID/replay refaz a rodada inteira. A revisão do gerador, os pesos, as dependências e as fontes precisam coincidir com a rodada. Uma rodada anterior à mudança de formato pode ser reexportada com asset-bundle e uma receita atual. Para repetir exatamente a geração antiga use a revisão original do projeto.

## O que vai ao ComfyUI

O perfil profiles/bosque.yaml aponta para a pintura da Clareira do Ent. O terreno parte de um recorte de relva sem objetos. Cada peça usa a própria imagem mascarada extraída da guia nativa. O ComfyUI recebe apenas o recorte preparado, o prompt artístico e os parâmetros do grafo img2img-v1. O perfil descreve a luz, a perspectiva e a textura. A UI do CardLine nunca entra nesse fluxo. Os tons são verdes de musgo, pinheiros azul-petróleo, ocres de pedra, âmbar e sombras frias. Mantenha a clareira central calma, com detalhes e contraste nas margens.

Oito trabalhos locais geram o terreno e sete objetos. Uma variação isolada consulta o ComfyUI uma vez, copia os outros lotes validados e grava a seed específica em sources/recipe.yaml. A borda e a água aproveitam a guia. A fábrica resolve em código máscaras, grade, paleta, partes móveis, animação da água, contato e montagem. O desenho original da guia usou ImageGen. Nenhum serviço externo é necessário para regerar os componentes.

## Receita para outro cenário

Duplique scenes/bosque.yaml e o perfil correspondente. Dê nomes estáveis às peças. Os caminhos partem do arquivo YAML que os declara. Ajuste as coordenadas à nova guia. O compilador atual precisa de planejamento artístico das máscaras. Ele não entende automaticamente quais objetos existem em uma pintura.

- Defina guide, profile, terrain.crop, prompt e negative. Use um recorte de chão limpo com a proporção da cena. Confira se as margens, livres de atores, deixam espaço para a silhueta de cada objeto. Reserve o centro, os acessos e espaço acima dos personagens.
- Em assets registre outline como pares x,y de um polígono em pixels da guia. foot é o pé na guia, radius são os dois raios de colisão. Em instances repita [nome,x,y] por ocorrência. O ponto de apoio local é calculado pelo recorte. Para variar só a posição de uma cena pronta altere instances em uma cópia de scene.json antes de reexportar.
- Um crown em y absoluto separa a base rígida. Em animation, centers são centros normalizados de 0 a 1 na parte móvel. O exportador cria um PNG por região com sobreposição de um pixel, pivô na base, amplitude em pixels, período e fase em quadros a 8 Hz. Use amplitude 1 para agulhas e 2 para copas largas. Sem centros explícitos a copa ganha três gomos. A prancha e a prévia nativa mostram a peça completa e o balanço geral. Confira o movimento individual dos gomos no consumidor.
- Os grupos de flowers saem por componentes conectados. Para arbustos com interact igual a harvest, o corpo sem frutas e os quatro cachos destacáveis ficam separados. Um tronco ou pedra pode ficar fixo, com musgo, flor e cipó em objetos independentes. Uma ponte separa tablado, parapeitos e vegetação. Uma barraca separa estrutura, tecido, bandeirolas e luz. Use centros para movimento flexível e peças fixas para as juntas. Para uma nova interação ou luz variável combine o papel no consumidor antes de criar a regra.
- rim e backfill cobrem só elementos distantes. Confira a cena removendo um objeto por vez. Para poços, água e espuma defina water e a caixa falls. Sem água, omita ambas. Se necessário, em contacts defina o papel e o ponto atingível da margem. A máscara walkable deixa branco o chão transitável e preto o obstáculo fixo. O consumidor acrescenta as colisões dos objetos.
- Defina spawn e route para provar a travessia. Um ponto consecutivo repetido tenta colher. Use o exemplo de teste da clareira para conferir a ordem e as máscaras. Ajuste a cena à grade de cada consumidor antes de importar.

## Montagem com as peças do Bosque

O Bosque ficou bom porque a guia veio de um gerador de imagem forte (ImageGen), e o SD 1.5 do PC só retocou com denoise 0,2. Sozinho, o SD 1.5 com a LoRA de pixel art não chega nesse nível partindo de uma estrutura do Blender: com pouca repintura ele copia as formas simples, com muita perde o conteúdo (issues #21, #24 e #25).

`uv run --frozen asset-kit layouts/pico-neve.yaml` monta o cenário com os próprios pixels de examples/bosque: os três pinheiros, as pedras, o arbusto de bagas, a textura do chão, o riacho, o lago e as flores. Para a neve, cada peça vai para uma paleta fria: a folhagem em verde-azulado com neve na borda de cima de cada camada, mais forte do lado da luz, as pedras com capa de neve, o arbusto vira azevinho com as bagas vermelhas, o chão vira neve com os mesmos desenhos da grama e o riacho vira gelo turquesa. A silhueta e o pontilhado de cada peça ficam iguais.

O layout dá a clareira, as bordas, o lado da água e os objetos soltos. A borda é baked em rim.png: mata fechada longe da clareira, tufos soltos perto dela, sombra azul entre as árvores e o alto mais escuro, como a profundidade do Bosque. Os objetos da clareira saem separados, com copa e base, e o pacote passa pelo bundle.export, igual ao do Bosque. A pasta traz NOME-comparacao.png com o Bosque à esquerda e o cenário novo à direita, na mesma escala.

A borda ganha variedade como a do Bosque: uma árvore de destaque (o carvalho, de copa gelada na neve) no alto da clareira, do lado sem água, que vira peça separada e sai da frente dos objetos soltos (desligue com `feature: false` no layout); um em cada dez pinheiros da mata em cor de destaque (lariço dourado na neve, outono na grama); e arbustos de bagas entre as árvores.

Limites: só chão de neve ou grama e água à direita, à esquerda ou sem água, porque o riacho é o do Bosque. O cristal e o penhasco usam a pedra até ganharem peça própria. A variedade é a das peças do Bosque; para mais tipos, a peça nova entra em examples/bosque e no PIECES do kitbash.py.

Pelo GitHub, o pedido Cenário 3D faz isso com o acabamento **Peças do Bosque**, que é o padrão e não usa a GPU.

## Estrutura no Blender

**Pelo GitHub, sem terminal:** abra um pedido **Instalar** uma vez, depois **Cenário 3D** com o layout e a descrição, e por fim **Escolher pintura** com a seed que você preferir. Os comandos abaixo são o mesmo caminho na máquina da GPU. Veja [docs/pedidos.md](pedidos.md).

A etapa 1 da pipeline de cenários monta o lugar em 3D antes de qualquer pintura, para a composição sair exata. A receita de layout em layouts/NOME.yaml diz o chão (snow, grass, sand ou stone), a clareira (centro e raios em pixels da guia), os tipos das bordas (pine, rock, bush, crystal, cliff) e a densidade, o lado da água (none, left, right, top, bottom) e a largura, e os objetos do meio com tipo, posição e tamanho. A seed espalha as bordas sempre do mesmo jeito.

```bash
uv run --frozen asset-layout layouts/pico-neve.yaml
```

O Blender 4.2 roda sem tela no Python de runtime/blender, instalado pelo setup a partir de blender.lock. A câmera é ortográfica, inclinada 35° da vertical, e o sol vem de cima à esquerda. Um ponto do layout cai no mesmo pixel da guia, e a altura dos objetos sobe na tela. O Cycles no processador leva uns segundos.

A pasta runs/layout-ID traz:

- controle/color.png, depth.png (perto é claro), lineart.png (linhas brancas no preto) e index.png (um inteiro por objeto, em 16 bits), em 752 × 1200, o tamanho que o SD 1.5 recebe com célula 2;
- controle/masks/NOME.png, uma máscara por objeto, e controle/objects.json com o índice, o tipo, a borda e o pé de cada um;
- art/NOME/guia.png, profiles/NOME.yaml e scenes/NOME.yaml, com o anel das bordas, a água, as peças do meio com contorno e pé, a partida e o percurso tirados das máscaras, sem adivinhar pela cor;
- NOME-marcado.png e NOME-mapas.png para conferir.

A cor do render é só bloco de cor. Gerar cada peça e o chão sem objetos com a mesma câmera é a etapa 4.

## Pintura com ControlNet

A etapa 3 pinta a estrutura no estilo da Praia e do Bosque. Com o ComfyUI no ar:

```bash
uv run --frozen asset-paint runs/layout-ID --count 3
uv run --frozen asset-paint runs/layout-ID --use 814 --build
```

O primeiro comando gera os candidatos em runs/layout-ID/pinturas e a folha NOME-pinturas.png. O grafo workflows/controlnet-v1.json usa só nós nativos: o SD 1.5 com a LoRA de pixel art parte do bloco de cor, e dois ControlNetApplyAdvanced em sequência seguram a geometria. O denoise padrão é 0,65 (--change, ou Quanto repintar no pedido: pouco 0,5, médio 0,65, muito 0,85). Com 0,9, o primeiro Pico (issue #21) perdeu o verde dos pinheiros e tudo virou pedra cinza. A profundidade entra com força 0,8 até 85% dos passos e o contorno com 0,45 até 50%, para o fim da difusão ficar livre para a textura. O prompt é o estilo comum da Clareira e da Enseada, o campo brief do layout (ou --brief) e o que cada tipo do layout é visto de cima, como copas de pinheiro, mais o riacho quando há água. Itens que começam com "No" vão para o negativo. Os números ficam em profiles/NOME-pintura.yaml para ajustar sem mexer no código, e cada rodada guarda os mapas que recebeu, para o replay.

O segundo comando escolhe a pintura de uma seed. Ela vira art/NOME/pintura.png, a referência do perfil, e a guia de 376 × 600. A receita das máscaras continua a mesma, porque a pintura segue a geometria. Com --build, a fábrica gera o terreno e as peças e monta o pacote bundle.

O setup baixa os dois ControlNets FP16 do SD 1.5 (uns 1,4 GB) com scripts/controlnet.sh. A primeira execução grava em controlnet.lock a revisão e o SHA-256 que o Hugging Face publica para cada arquivo. Faça o commit desse arquivo para fixar a versão.

## Receita a partir de uma referência

Para um lugar novo no padrão da Praia e do Bosque, comece por uma pintura vista de cima, sem interface, sem personagens e com o miolo aberto. A Enseada e a Clareira foram pintadas com ImageGen e guardadas em art/. Uma captura do jogo não serve, porque os botões, as barras e os bichinhos viram peças.

```bash
uv run --frozen asset-scene-draft art/pico/referencia.png --name pico-neve --style "snowy mountain peak, packed white snow, dark teal snow-capped pines, grey granite rocks"
```

Pelo formulário Cenário novo, a GPU primeiro repinta a referência inteira (scene_draft.repaint): img2img de 376 × 600 com o SD 1.5 e a LoRA de pixel art, o estilo comum da Clareira e da Enseada (FAMILY_STYLE) e a descrição do pedido. Itens que começam com "No" ou "Sem" vão para o negativo. "Quanto mudar" é o denoise: nenhuma 0, pouco 0,35, médio 0,55 e muito 0,75. A pintura nova vira a referência do rascunho, e a original fica em art/NOME/original.png.

O que esse modelo consegue: trocar o acabamento, a paleta e a textura para a família, e seguir palavras-chave da descrição. O que ele não consegue: planejar a composição a partir de um texto longo, como "65% do miolo aberto e o riacho à direita". A composição vem da referência. Para um lugar que não existe em nenhuma imagem, gere primeiro a pintura com o prompt longo num gerador de imagens, como foram feitas a Enseada e a Clareira, ou desenhe um esboço com manchas (chão claro no meio, árvores nas bordas, água onde ela deve correr) e peça "Muito".

O rascunho, sem GPU, recorta a pintura pelo meio na proporção 376 × 600 e reduz para a guia com até 64 cores. O grupo de cor mais comum do miolo, com pouca textura, define o chão. A maior mancha de chão vira a área andável, e o resto vira o anel das bordas, no mesmo formato das receitas aprovadas. As manchas soltas dentro da área andável viram peças, até oito, com contorno, pé, raio e copa quando são altas. Variações do próprio chão ficam de fora. O terreno é o maior trecho limpo na proporção da guia. O ponto de partida fica no ponto mais livre do miolo, e o percurso dá uma volta em chão livre.

A pasta runs/rascunhos/NOME guarda art/NOME/referencia.png e guia.png, profiles/NOME.yaml, scenes/NOME.yaml e NOME-marcado.png. A prévia marcada mostra o anel em vermelho, as peças em verde com o pé e o percurso em amarelo. Revise nela:

- Peças que são só desenho do chão, como manchas de flores, saem da receita e de instances.
- Peças que encostam na borda ficam no anel, que é decoração fixa. Uma árvore da borda que precisa de profundidade ou vento ganha contorno à mão, como o coqueiro da Praia.
- Cada peça ganha um nome estável e um prompt próprio. Árvores recebem centers em animation.
- Água e cascata, quando houver, recebem water, falls e contacts à mão.

Com --install, a fábrica copia art/, profiles/ e scenes/ para o repositório sem sobrescrever nada. Depois rode build-scene com a receita, confira em movimento e, quando aprovar, acrescente o nome no formulário Cenário. O formulário Cenário novo faz o rascunho e o primeiro build-scene pelo GitHub e entrega os dois no ZIP.

## Entrega

Cada build-scene e remake cria bundle/bundle.json no formato 1 e PNGs com nomes estáveis e SHA-256. Os arquivos separam layers, assets com parts e instances. Cada parte declara file, at, pivot, amplitude, period, phase e role. A posição é relativa à origem da peça, ou do campo para uma camada. O registro stream aponta para uma sequência uniforme. A máscara de colisão, os contatos e os quadros não dependem do personagem de demonstração.

Para o CardLine vizinho, a partir da raiz dele rode `uv run python scripts/import_scene.py ../asset-factory/examples/bosque/bundle --place bosque`. Para uma nova rodada substitua o caminho pelo bundle correspondente. O importador compacta os PNGs para entrega, conservando os recortes e pivôs individuais. Só o manifesto e o atlas do jogo entram no servidor.

## Praia no Estudo 2

O [quadro aprovado](../art/praia/estudo-2.png) foi convertido da [guia original](../art/praia/guia-estudo-2.png) do ImageGen com [este pedido](../art/praia/prompt-estudo-2.txt), a referência de acabamento das Dunas e o enquadramento da versão 813. A seed da guia não está disponível. Para reproduzir a conversão e o pacote a partir dos arquivos guardados, rode na raiz da fábrica.

```bash
PYTHONPATH=. uv run --frozen python scripts/scene_study.py art/praia/guia-estudo-2.png /tmp/praia-376.png
PYTHONPATH=. uv run --frozen python scripts/painted_scene.py scenes/praia-estudo-2.yaml /tmp/enseada
uv run --frozen pytest -q tests/test_painted_scene.py -k beach
```

A [receita de produção](../scenes/praia-estudo-2.yaml) mantém o mar fora da areia. A faixa de espuma segue a curva de cada coluna de água. A profundidade do raso controla o avanço de até três pixels e as pedras laterais ficam paradas. A maré usa 16 quadros a 8 Hz. Os contatos em (140, 120) e (242, 126) ficam fora do piso de passeio. O último passo do banho pertence ao jogo.

O recorte pela cor da areia abre os vãos das cinco folhas e da corda. O polígono interno do barco preserva a madeira clara. A faixa de areia em x = 187 recompõe o terreno atrás das peças. A sombra do coqueiro ocupa 65 pixels no recorte, para liberar os pés do Mino. Essa é a única região alterada na montagem em repouso. O teste verifica a grade, os apoios, a união dos recortes e o alcance da maré.

Na entrega, importe a pasta `/tmp/enseada/bundle` no AIdlePets. Confira a [travessia com o Mino](../examples/praia-estudo-2.mp4), os dois contatos e a troca da neve pelo [ensaio do jogo](https://github.com/rcorbellini/aidlepets/blob/main/docs/cenas-modulares.md#reproduzir-a-praia). O vídeo é uma prova local da rota de banho no compositor do jogo, com o movimento acelerado para a conferência. A gaivota e os gestos são desenhados pelo consumidor.

## Praia original de seed 813

A composição original em art/praia/enseada.png foi feita com ImageGen a partir da linguagem da Clareira do Ent. Para refazer a seleção nativa rode o comando abaixo e confira a prancha. A guia escolhida foi 813/native.png, guardada como art/praia/praia-813.png.

```bash
uv run --frozen asset-factory generate --profile profiles/praia.yaml --prompt 'quiet sandy tropical cove, scattered shells, one palm tree and a wooden rowboat, clear center' --seed 812 --count 2
lote=$(uv run --frozen asset-factory build-scene --profile praia --seed 813)
uv run --frozen asset-factory remake "$lote" shell --seed 941
```

As seis passagens locais são areia, coqueiro, barco, concha, estrela e pedra. Em scenes/praia.yaml, key retira a cor da areia entre as folhas pela distância RGB antes da difusão. bark falso conserva a curva original do tronco. A copa usa cinco gomos no pacote. surf é a amplitude em pixels do avanço da espuma, com ciclo de 16 quadros. A máscara da água permanece fixa. Rochedos e folhagem periférica compõem o recorte de borda. O centro fica vazio para os personagens. Os dois contatos de água são medidos na beira da espuma. Ao alterar a maré, confira os dois no jogo.

## Vulcão

A [prévia da travessia](../examples/vulcao.mp4) usa o compositor do AIdlePets com um percurso de demonstração a 8 quadros por segundo. A [pintura da forja](../art/vulcao/forja.png) fornece o chão e a matéria das peças. As áreas de onde saem os recortes pertencem à paisagem distante. Cada exemplar novo entra em uma área livre. Remover um deles revela o piso original.

```bash
PYTHONPATH=. uv run --frozen python scripts/painted_scene.py scenes/vulcao.yaml runs/vulcao
(cd ../aidlepets && uv run python scripts/import_scene.py ../asset-factory/runs/vulcao/bundle --place vulcao)
```

A [receita](../scenes/vulcao.yaml) usa pixels da pintura de 1024 × 1536. Cada polígono define o alfa do recorte. A âncora é local, a posição de instância é absoluta e o raio físico só ocupa a base. Para mover a peça, altere `at`. Para mudar o formato, revise `outline`, `anchor` e `radius` juntos. Os cinco centros da moita viram gomos independentes com o exportador comum. Os contatos de braseiro, carrinho e lava estão em `contacts`. A saída usa a receita e a pintura versionadas e dispensa difusão, GPU e seed aleatória.

As quedas, os focos de fogo e o voo são desenhados em `cardline/web/petscenery.js` pelo jogo. Se o enquadramento mudar, confira as faixas incandescentes, os pousos e os acessos no consumidor. A prévia mostra passagem atrás e à frente do basalto, aproximação à moita e voo. O teste de ações usa o passeio real em [qa_scene.py](https://github.com/rcorbellini/aidlepets/blob/main/scripts/qa_scene.py). Consulte o [checklist por material](https://github.com/rcorbellini/aidlepets/blob/main/docs/checklist-arte.md) para registrar a próxima revisão.

## Margem do Bosque

Veja [a chegada ao poço e a coleta](../examples/bosque-agua.mp4) e compare a [montagem](../examples/bosque/preview.png) com o [piso](../examples/bosque/walkable.png). O vídeo de 20 segundos usa o passeio e as poses do jogo em uma sessão de QA. A sequência foi dirigida para demonstrar a bebida e uma coleta bem-sucedida.

Em [bosque.yaml](../scenes/bosque.yaml), o polígono `shore` abre uma faixa na margem. A máscara da água continua tendo prioridade. O contato `point` (280, 480) fica no poço e `approach` (258, 490) indica onde os pés param, em pixels da pintura. O pinheiro está em (219, 421). Preserve o acesso ao mover outras peças. A libélula e os anéis são desenhados pelo AIdlePets com as coordenadas do contato e da pedra.

Ao alterar o piso, regenere a máscara a partir da borda e da água com `modular.walkable`. Confira o teste de contato em `tests/test_scene.py` e reexporte o pacote com o comando do início deste guia. Para uma receita nova, confira também a chegada por três caminhos no navegador. Uma elipse de obstáculo pode bloquear um ponto mesmo quando o chão está livre.

## Pico

A [receita do Pico](../scenes/pico.yaml) reutiliza a pintura aprovada em `art/pico/lago.png`. As coordenadas estão em pixels da pintura. O pinheiro tem cinco gomos. A rocha e o pinheiro têm neve acumulada em peças de chão. O parapeito da ponte sai da pintura e passa à frente de quem atravessa. Preserve os vãos entre os postes ao ajustar o recorte.

Na margem direita, a abertura usa a textura do riacho. Em `frozenpond`, o contato com a água fica em (690, 935) e os pés param em (637, 962). Ao mover um contato, confira também a orientação do pet na cabana, no boneco e no lampião. O jogo anima a água, o vento, a fumaça e a ave. Veja a [visita ao degelo e ao boneco](../examples/pico.mp4).

Para reproduzir o pacote e importar no jogo com os repositórios lado a lado, rode na raiz da fábrica.

```sh
PYTHONPATH=. uv run --frozen python scripts/painted_scene.py scenes/pico.yaml runs/pico
(cd ../aidlepets && uv run python scripts/import_scene.py ../asset-factory/runs/pico/bundle --place pico)
```

## Gruta

A [receita da cascata](../scenes/gruta.yaml) conserva a guia em `art/gruta/cascata.png`. Reutiliza dois grupos de cristais da parede em planos independentes. A água-marinha fica em (268, 920) e a ametista em (756, 792). Cada uma recebe sombra de contato, máscara e raio próprio. O centro fica livre. A exportação é determinística e dispensa seed.

O AIdlePets cuida dos reflexos, dos fios da cascata e do morcego. Na [prévia da visita](../examples/gruta.mp4), o pet bebe e vai cheirar os cogumelos. O ensaio no navegador cobre também a lanterna, a exploração dos dois cristais e a interrupção das ações.

```sh
PYTHONPATH=. uv run --frozen python scripts/painted_scene.py scenes/gruta.yaml runs/gruta
(cd ../aidlepets && uv run python scripts/import_scene.py ../asset-factory/runs/gruta/bundle --place gruta)
```

## Pedreira

A [receita da encosta](../scenes/pedreira.yaml) usa a pintura aprovada em `art/pedreira/encosta.png`. A grua gira em (321, 85) e a picareta em (753, 350). O campo `lift` retira as duas da pintura e reconstrói o piso. Preserve a abertura entre os cabos. Em repouso, a recomposição deve coincidir pixel a pixel com a guia.

O bloco com martelo e a carga amarrada têm máscaras próprias e deixam o centro livre. O jogo desenha as sombras, a poeira e a lagartixa. A [prévia](../examples/pedreira.mp4) mostra a escalada e a picareta. A visita ao vagonete e a busca no palete também foram verificadas no navegador. A reexportação é determinística, sem seed.

```sh
PYTHONPATH=. uv run --frozen python scripts/painted_scene.py scenes/pedreira.yaml runs/pedreira
(cd ../aidlepets && uv run python scripts/import_scene.py ../asset-factory/runs/pedreira/bundle --place pedreira)
```

## Pântano

A [receita do brejo](../scenes/pantano.yaml) usa a pintura aprovada em `art/pantano/brejo.png`. O barco é recortado com `lift`. O pivô fica em (909, 371) e a recomposição em repouso deve coincidir com a guia. O papel `float` indica ao AIdlePets que o barco flutua fora da área de passeio. Os juncos têm base fixa e quatro grupos de pontas. A raiz e os juncos usam máscaras separadas.

O AIdlePets desenha o sapo, as bolhas, os vagalumes e a névoa. A [prévia](../examples/pantano.mp4) acompanha a visita à margem e ao barco. A reexportação é determinística e dispensa seed.

```sh
PYTHONPATH=. uv run --frozen python scripts/painted_scene.py scenes/pantano.yaml runs/pantano
(cd ../aidlepets && uv run python scripts/import_scene.py ../asset-factory/runs/pantano/bundle --place pantano)
```

## Geleira

A [receita do arco](../scenes/geleira.yaml) mantém a pista livre entre a rocha e os cristais. As duas placas de gelo foram separadas com `lift`. Os pivôs ficam em (976, 424) e (973, 828). Confira se ambas recompõem a pintura em repouso e se a água continua fora da superfície caminhável.

A [prévia](../examples/geleira.mp4) mostra uma sequência dirigida de bebida, exploração, escalada e esconderijo no AIdlePets. O jogo desenha o pinguim, os respingos, as cascatas e as rajadas. A onda do mergulho só afeta a placa sul. As posições de treino, escalada e esconderijo são relativas à base da rocha. A reexportação dispensa seed.

```sh
PYTHONPATH=. uv run --frozen python scripts/painted_scene.py scenes/geleira.yaml runs/geleira
(cd ../aidlepets && uv run python scripts/import_scene.py ../asset-factory/runs/geleira/bundle --place geleira)
```
