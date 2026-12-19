# Pedir e receber assets pelo GitHub

Abra [um pedido novo](https://github.com/rcorbellini/asset-factory-aidlepets/issues/new/choose) e escolha o formulário. Cada um tem só os campos que a geração usa. Mantenha o prefixo do título. O formulário, as imagens de referência e os resultados são públicos. Não anexe dados pessoais, material confidencial ou arte que não possa redistribuir.

| Formulário | Para quê | Campos | O que volta |
|---|---|---|---|
| **Personagem** `[Personagem]` | Um bichinho, monstro ou chefão a partir de uma imagem | nome da espécie, fase, corpo, elemento, referência e, numa prancha, o recorte | o kit no formato do CardLine: manifesto, atlas dos 18 clipes, quadro de 48×48, prévia e relatório |
| **Cenário** `[Cenário]` | Refazer a Praia ou o Bosque | cenário, terreno opcional e seed | o pacote bundle, a prévia e as partes |
| **Cenário novo** `[Cenário novo]` | Um lugar novo no padrão da Praia e do Bosque | nome do cenário, descrição, referência, quanto mudar e seed | o rascunho da receita com a guia, o perfil e a prévia marcada, mais o primeiro pacote bundle |
| **Peça avulsa** `[Peça]` | Um item, ícone, comida, monstrinho ou objeto | tipo, estilo, descrição e referência (uma das duas ou ambas), seed e candidatos | cada candidato na medida do tipo, com transparência e o pé na linha do jogo |
| **Atualizar a fábrica** `[Atualizar]` | Levar a main deste repositório ao PC da GPU | commit esperado, opcional | um comentário com os commits que entraram, ou o motivo de não ter atualizado |
| **Instalar** `[Instalar]` | Instalar no PC da GPU o Blender e os ControlNets das etapas 1 e 3 | o que instalar | um comentário com a versão do Blender e o conteúdo do `controlnet.lock` |
| **Cenário 3D** `[Cenário 3D]` | Um lugar novo montado no Blender e pintado com os ControlNets | nome, layout pronto ou chão, bordas, densidade, clareira, água e objetos, descrição, seed e pinturas | a folha de pinturas candidatas, os mapas, a receita marcada e o ZIP com tudo |
| **Escolher pintura** `[Escolher pintura]` | Usar uma pintura de um Cenário 3D | o número do pedido Cenário 3D, a seed da pintura e a seed do pacote | o pacote bundle e a pasta `estrutura` com a receita, o perfil e a pintura |

As medidas e o caminho da referência até o kit estão em [docs/cardline.md](cardline.md).

- **Personagem** não usa a GPU. A referência é obrigatória. Um PNG transparente é o melhor. Com fundo, o fundo em volta do personagem precisa ser liso. Numa prancha com vários desenhos, informe a caixa do personagem como esquerda, topo, direita, base, em pixels da imagem. Cada fase pede uma referência e um pedido. Esta primeira passada move o corpo inteiro. Os membros, os olhos, o segundo elemento, os chapéus e o equipamento ainda ficam para a etapa do rig.
- **Cenário** usa um candidato. A composição, as máscaras e os objetos vêm da receita versionada em scenes/. Para um lugar novo, use o formulário Cenário novo.
- **Cenário novo** repinta a referência com a descrição no estilo da Praia e do Bosque, monta o rascunho da receita a partir da pintura nova e depois gera o terreno e as peças com o ComfyUI. A referência dá a composição. A descrição dá o acabamento e o conteúdo, e o modelo lê palavras-chave, não instruções. As peças vêm com nomes genéricos e precisam de revisão antes de a receita entrar no formulário Cenário ([como revisar](cenas.md#receita-a-partir-de-uma-referência)).
- **Peça avulsa** gera de um a quatro candidatos com seeds consecutivas. Só com texto usa o grafo text2img-v1. Com referência usa img2img-v1. Use PNG, JPEG ou WebP estático de até 8 MiB e 12 megapixels, ou a URL raw deste projeto em art ou examples. A geração acontece na grade de 128 × 128 e depois a peça vai para a medida do tipo. Descreva uma peça por pedido, preferencialmente em inglês.

- **Atualizar a fábrica** traz a main deste repositório só por avanço rápido, roda `uv sync --frozen` e os testes e reinicia o timer. Se algo falhar, volta ao commit anterior. Ele para sem mexer em nada se a cópia local tiver mudanças sem commit, não estiver na main ou, com o commit esperado preenchido, se a main estiver em outro commit. Mudanças em `scripts/install-worker.sh` ainda pedem rodar o script à mão.

- **Instalar** cria `runtime/blender` com o `bpy` do `blender.lock` e roda `scripts/controlnet.sh`. Rode uma vez depois do Atualizar que trouxe as etapas 1 e 3. Pode repetir: o que já confere não é baixado de novo, e uma queda no meio continua de onde parou ao reabrir. Sem um `controlnet.lock` versionado, o lock fica em `runtime/controlnet.lock` e a resposta traz o conteúdo para você versionar na raiz.
- **Cenário 3D** tem dois acabamentos. **Peças do Bosque**, o padrão, monta o cenário com os pixels das peças do Bosque recoloridos para o chão (neve ou grama), sem GPU, e devolve o pacote bundle e a comparação lado a lado com o Bosque ([como funciona](cenas.md#montagem-com-as-peças-do-bosque)). **Pintura com IA** monta o layout no Blender, sem tela, e pinta com os dois ControlNets na GPU. Escolha um layout de `layouts/` ou monte pelos campos: os objetos vão um por linha, como `rocha 2` (a fábrica espalha pela clareira, longe da água) ou `rocha 230 420` (a posição na guia de 376 × 600). A mesma seed dá o mesmo layout. A resposta traz a folha com uma pintura por seed, os mapas de controle e a receita marcada. Veja [as etapas](cenas.md#estrutura-no-blender).
- **Escolher pintura** usa a pintura da seed escolhida como guia e referência e monta o pacote, com a mesma receita. Só funciona no PC que pintou o pedido, porque a pasta da rodada fica em runs.

Os pedidos antigos com `[Asset]` ainda rodam ao serem reabertos. O modo Ator articulado do formulário antigo exporta só o caranguejo de teste. Para um personagem novo, use o formulário Personagem.

A abertura ou reabertura de uma issue do dono dispara o Actions. A etapa na nuvem termina quando adiciona asset-fila. O serviço local procura um pedido a cada 45 segundos e inicia o ComfyUI sob demanda, só para cenário e peça. Ele fecha o ComfyUI se ele mesmo o iniciou. Acompanhe asset-gerando e depois asset-pronto ou asset-erro. A entrega aparece em comentário com a prévia e o ZIP de uma release própria. O histórico de rodadas completas fica em runs. Para corrigir um pedido, edite o corpo preservando os títulos, feche e reabra. Faça isso após terminar a execução anterior. Remover a issue não apaga uma release.

## Operação no Ubuntu

O repositório é público. O workflow usa um runner hospedado pelo GitHub sem checkout e só pode escrever em issues. O worker local consome os campos permitidos e só executa a versão já instalada. Ele não registra o computador como runner para workflows arbitrários. Não há acesso de entrada na GPU. O serviço usa a autenticação existente do GitHub CLI do usuário local. Mantenha a conta autorizada para ler e atualizar issues e publicar releases neste repositório.

Após configurar o ambiente da fábrica e autenticar o gh, rode na raiz desta cópia de trabalho.

```bash
bash scripts/install-worker.sh
systemctl --user list-timers asset-factory.timer
journalctl --user -u asset-factory.service -n 30
systemctl --user start asset-factory.service
systemctl --user disable --now asset-factory.timer
```

O último comando interrompe novas coletas. Uma rodada em andamento continua. Se houver queda do PC, a próxima coleta retoma primeiro os pedidos em asset-gerando. Em falha de rede durante a publicação, confira as releases antes de repetir. Para atualizar a instalação local, revise e faça o merge na main e abra um pedido Atualizar a fábrica, ou aplique à mão e reinicie o timer. A primeira vez, antes de o worker conhecer esse pedido, é à mão: `git pull --ff-only`, `uv sync --frozen` e `systemctl --user restart asset-factory.timer`. A fábrica nunca traz código de issues, de pull requests ou de outras branches. Nenhuma entrega altera o CardLine.
