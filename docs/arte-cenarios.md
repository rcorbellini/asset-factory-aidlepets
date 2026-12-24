# Cenários vivos · guia de direção e produção

**A Praça é a referência de comportamento.** Observe como o pet some parcialmente atrás da fonte, mira uma fruta que balança e acompanha um inseto até outra flor. A [Clareira do Ent](../art/bosque/clareira.png) documenta a composição original do Bosque. Use o jogo para medir enquadramento, acesso e escala. Mantenha controles, barras e capturas da interface fora das referências de geração.

## Referência vigente para o AIdlePets

**Dunas · Estudo 2** define o acabamento de todo bioma novo ou revisto. A guia foi criada para o projeto com ImageGen e guardada [na resolução de origem](../art/dunas/guia.png). Use a base abaixo para comparar o desenho. A segunda imagem serve para avaliar a escala. Exclua elenco e interface das entradas de geração.

| Base aprovada | Prova com Mino, Jougofix, Dante e Leiteiro |
| --- | --- |
| ![Dunas sem personagens](../art/dunas/estudo-2.png) | ![Quatro pets adultos na mesma base](../art/dunas/elenco.png) |

- **Escala.** Grade final de 376 × 600, com dois pixels de arte por unidade lógica de 188 × 300. Os quatro adultos ocupam quadros de 48 × 48 nessa prova. Julgue primeiro a 1×. A grade de 188 × 300 como pintura final engrossou demais os degraus. As pinturas antigas de 1024 × 1536 continuam disponíveis para reproduzir os pacotes existentes.
- **Leitura.** Desenhe massas grandes, planos médios e pequenos acentos pontuais. Uma face clara, outra média e a sombra devem explicar a pedra antes de qualquer fissura. Agrupe folhas em leques e a espuma em faixas quebradas. Na área de luta, encontre primeiro olhos, contorno e pés. Reduza o contraste do piso se as juntas, o cascalho ou brilhos competirem com eles.
- **Luz.** Vista elevada em três quartos, luz de cima à esquerda, sombra de contato curta e sombra projetada coerente. Escolha a paleta do bioma. O gelo pode continuar azul, a floresta verde e o basalto escuro. Nas Dunas usamos 64 cores sem pontilhado. Reproduza a hierarquia dos tons e mantenha o marco do lugar.
- **Movimento.** Concentre o detalhe nas bordas e nas peças que serão separadas. Reserve chão contínuo atrás delas. Guarde antes da troca as rotas, os pontos de uso, os ritmos e as passagens existentes. Confira o repouso contra a base aprovada, depois o deslocamento máximo. Evite sombras duplicadas e bordas claras nos recortes.

### Pedido de exemplo para uma base

> Praia vista de cima em três quartos, pixel art naturalista para um campo vertical. Faça a curva da enseada organizar a cena. Agrupe a areia em planos quentes de baixo contraste. Luz do alto à esquerda. Coqueiro com folhas em leques à margem, casco do barco com faces claras e escuras e espuma em faixas curtas. Deixe o centro livre para quatro personagens. Sem interface, personagens, grão fotográfico, pontilhado uniforme, contorno preto em cada seixo ou brilho espalhado pelo piso.

Troque o bioma, o marco, os materiais e os alvos. Não copie um local para outro. Use a [revisão dos 17 cenários](https://github.com/rcorbellini/aidlepets/blob/main/docs/revisao-cenarios/README.md) para decidir o que preservar. O Bosque abaixo exemplifica a separação das peças da primeira geração.

### Aprovação da base

1. Crie ou redesenhe a composição. A redução automática de uma pintura cheia de detalhes conserva a competição com os atores. Guarde a guia e registre a origem, a versão do fluxo, o modelo, os parâmetros e a seed quando disponíveis.
2. Gere a [prova na grade final](cenas.md#estudo-2). Compare anterior, proposta e referência no tamanho original. Monte a proposta sem interface e com o elenco nas quatro idades usando o ensaio do jogo. Reprove perda de silhueta, ruído e blocos grandes sem forma.
3. Mostre ao dono a base vazia e com elenco. **Espere a aprovação antes de recortar, animar ou importar.** Depois da aprovação, versione o PNG sem atores e a receita. Verifique o conjunto no jogo e atualize a avaliação visual e a funcional separadamente.

| Chão sem objetos | Peças recortadas | Montagem de conferência |
| --- | --- | --- |
| ![Textura de chão do Bosque](../examples/bosque/terrain.png) | ![Peças do Bosque](../examples/bosque/pieces.png) | ![Prévia do Bosque](../examples/bosque/preview.png) |

Compare o [Bosque em movimento](../examples/bosque-agua.mp4) e a [Praia em movimento](../examples/praia-estudo-2.mp4). A prévia ajuda a escolher a composição. Entregue também tudo que permite retirar uma árvore, caminhar atrás dela e tocar em um fruto.

## 1. Desenhe a experiência antes da pintura

Escreva uma frase com o percurso. Por exemplo, o pet entra pela areia, passa sob as folhas da palmeira, para na espuma e volta ao centro. Marque a entrada, a saída, o caminho, o apoio de cada obstáculo e a posição dos pés em cada parada. Simule com uma mancha do tamanho do pet e outra do tamanho do maior inimigo esperado.

- **Câmera.** Use vista elevada em três quartos, com chão visível entre volumes. Mantenha o ângulo das elipses, o tamanho dos objetos repetidos e a direção das sombras. Portas, bancos, degraus e frutos devem permitir que um personagem de referência os use.
- **Composição.** Escolha um marco reconhecível mesmo em miniatura. Na Praça é a fonte. Faça um percurso visual entre esse marco, uma clareira de contraste baixo e uma borda próxima que o ator possa cruzar. Abra espaço para chegadas, barras, efeitos e grupos. Confira o centro durante a luta mais cheia.
- **Cor e luz.** Comece em cinza. Agrupe a distância em valores próximos, reserve os escuros para contato e vegetação próxima e limite os pontos mais claros. Ilumine do alto à esquerda. No Bosque use verde-musgo, azul-petróleo e ocre. Na Praia preserve areia quente e sombras frias sob a folhagem. Mude a matéria com o bioma e mantenha a mesma leitura de volume.
- **Grade.** Use a grade escolhida pelo consumidor em todo o lote. Para o AIdlePets, 376 × 600. Fixe nela contornos, recortes e posições finais. Compare a escala das folhas, tábuas, rachaduras e seixos lado a lado. Reagrupe ruído em manchas de luz, meio-tom e sombra. Verifique a 1× e em ampliação inteira com vizinho mais próximo. Evite bordas claras no alfa e detalhes que piscam com o vento.
- **Profundidade.** A sombra projetada recebe a cor do piso. O lado voltado para o chão recebe luz refletida. Revele material sob o objeto que se move. Quando um galho se afasta, vemos a parte escura da copa. Quando uma árvore inteira sai, vemos terreno contínuo.

## 2. Quanto separar

Para um novo lugar explorável, proponha **um marco, duas oportunidades de passar atrás de objetos em profundidades diferentes, três movimentos de ritmos distintos e dois tipos de contato alcançável**. Para buscar a riqueza da Praça, demonstre também um terceiro contato com alvo autônomo. São metas de revisão para cenas novas. Registre exceções pelo uso do lugar. Em uma gruta seca, fuligem, cristais e um animal substituem água, folhas e insetos.

| Grupo, quando presente | Mínimo proposto para autoria | Teste que justifica a divisão |
| --- | --- | --- |
| Piso e distância | terreno íntegro, borda distante, máscara de passeio | Remova todas as instâncias. Nenhuma sombra órfã ou cópia do objeto pode sobrar. |
| Objeto que encobre o pet | corpo com alfa, apoio, máscara visual, área física e sombra | Passe atrás, cruze a linha de apoio e volte pela frente. Uma abertura na peça deve continuar vazada. |
| Árvore comum | tronco fixo, interior da copa, 3 gomos móveis e sombra | No vento máximo não pode aparecer um buraco. Na árvore principal use 5 ou mais gomos conforme os ramos. |
| Arbusto de coleta | corpo vazio e cada cacho destacável | Retire apenas o cacho tocado. Confira o estado vazio e a reposição. |
| Fonte ou curso de água | estrutura ou margem, máscara líquida, superfície, jato ou corrente, espuma ou anéis | As pedras ficam imóveis. A água corre, encontra uma borda e responde ao contato. |
| Flor ou capim alto | base presa e pelo menos 2 grupos flexíveis | O vento chega em tempos diferentes. Ao toque, a planta cede e retorna. |
| Fauna de ambiente | corpo, propulsão articulada ou poses equivalentes, dois destinos | Separe repouso, deslocamento e reação. Acompanhe um indivíduo pelo identificador. |
| Ponte ou banca | estrutura, parte de trás, parte frontal, objeto utilizável | O pet pisa no tablado ou chega ao balcão. O parapeito ou a frente da banca o encobre parcialmente. |
| Luz e atmosfera | emissor, halo, contribuição no piso e partículas independentes | Ao desligar a luz, o material continua legível. Chuva e folhas podem parar sem apagar o cenário. |

Conte funções independentes. Uma máscara pode ser derivada do alfa, uma sombra pode ser calculada e um atlas pode reunir muitas peças. Guarde os originais com transparência e pivôs. Separe cada janela que acende, cada fruta que some e cada objeto que o ator leva. Pinte juntas sobrepostas no limite do movimento.

### Ordem de desenho

1. Mostre terreno, fundo, água recortada e sombras. Mantenha avisos no piso legíveis.
2. Insira objetos e personagens na mesma fila pelo **y do apoio**. Para um ator voando use a projeção no chão. Estruturas atravessáveis podem exigir duas entradas, como o parapeito distante e o próximo.
3. Se um objeto à frente cobrir o ator, teste a parte opaca da máscara e aplique a transparência do consumidor. Restaure-a assim que o ator passar. A copa pode cobrir o pet enquanto o bloqueio físico continua restrito ao tronco.
4. Desenhe primeiro plano, bichos no ar e partículas em faixas controladas. Preserve a leitura de alvo, área de perigo e barras.

Compare a [máscara de passeio](../examples/bosque/walkable.png), a [água](../examples/bosque/water.png), o [tronco](../examples/bosque/oak-base.png) e a [copa](../examples/bosque/oak-crown.png). Branco na máscara de passeio indica chão transitável. O obstáculo de cada instância entra depois. Uma sombra nunca bloqueia o caminho.

## 3. Faça o lugar respirar

**Vento.** Defina uma brisa comum e varie fase, período e amplitude por grupo. Comece com 1 pixel nas agulhas e 2 nas copas largas. Fixe a raiz, deixe as pontas atrasarem e mova o fruto pelo mesmo pivô do ramo. A Praça tem árvores com 5, 7, 7 e 8 blocos móveis e seis laranjas presas a dois blocos. A [palmeira da Praia](../scenes/praia.yaml) usa cinco. O número segue a anatomia da planta.

**Água.** Escolha uma direção de fluxo. Separe corrente lenta, brilho breve e resposta local. Na Praia a espuma avança até 3 pixels num ciclo de 16 quadros a 8 Hz. Examine a passagem do quadro 15 ao 0, com a máscara fixa. Na fonte acompanhe um jato até a queda e faça o anel nascer no ponto de chegada. Ao beber, use uma ondulação curta perto do focinho. Evite deslocar a textura da pedra junto com a água.

**Vida pequena.** Marque um corredor curto entre dois pousos. Dê pausas maiores que as batidas de asa e varie as partidas entre indivíduos. Na Praça três borboletas têm trajetórias próprias e as folhas caem em arcos. O pet pode acompanhar uma delas. À noite altere contraste e luz local. Suspenda movimentos decorativos em modo reduzido e mantenha o alvo visível e alcançável.

## 4. Desenhe o contato completo

| Tipo | Aproximação | Instante decisivo | Saída e interrupção |
| --- | --- | --- | --- |
| Fixo, beber na bacia | Reserve piso para os pés e um alvo separado para o focinho, livre da coluna. | O focinho toca a lâmina e a água responde ali. | A superfície volta ao ciclo. Se o pet sair antes, não antecipe a resposta. |
| Preso, colher a laranja | Acompanhe o fruto e a fase do ramo até alcançar. | Retire a fruta do galho no quadro em que passa ao deslocamento ou à mão. | Uma única instância segue o estado confirmado. Interrompa antes e depois da transferência e confira o retorno. |
| Autônomo, observar a borboleta | Mire a posição atual e mantenha uma distância segura do pouso. | Olhar e desenho consultam a mesma trajetória. A borboleta reage e escolhe outro pouso. | Libere o alvo se o pet desistir, se outro já o ocupou ou se a cena mudar. |

Para cada verbo registre **identificador estável, peça ou trajetória, posição de espera, lado de aproximação, ponto de contato, gesto do ator, evento, reação, retorno e cancelamento**. Refaça o teste pelos dois lados quando houver acesso. Se só um lado funcionar, documente o caminho. Mostre três quadros consecutivos em volta da transferência. A ação segue a simulação. Colher em uma prévia não cria uma recompensa.

## 5. Do pedido à entrega

Na [receita do Bosque](../scenes/bosque.yaml), confira `terrain`, `rim`, `assets`, `instances`, `foot`, `radius`, `crown`, `animation`, `spawn` e `route`. Na [Praia](../scenes/praia-estudo-2.yaml), os contatos de margem são (140, 120) e (242, 126) na grade da receita. Confira a transformação para a grade do jogo. A Praça possui código próprio. O pacote genérico não cria automaticamente o voo, a intenção do pet ou a resposta de uma fonte.

Siga a [receita técnica](cenas.md) para layout, máscaras, difusão por peça e exportação. Registre perfil, guia, seed, versões, resolução, origem das coordenadas e o que ainda depende do consumidor. Reexporte os exemplos offline a partir da raiz da fábrica.

```bash
uv run --frozen asset-bundle examples/bosque --recipe scenes/bosque.yaml
PYTHONPATH=. uv run --frozen python scripts/painted_scene.py scenes/praia-estudo-2.yaml /tmp/enseada
```

**Aceite.** Anexe a prancha de peças, a imagem sem objetos, máscaras, estados, manifesto e um vídeo com dois ciclos e uma travessia completa. Inclua aproximação, contato, interrupção, defesa e volta ao repouso. Compare dia, noite, chuva, movimento reduzido e tela pequena. Reprove se uma folha cobrir um aviso, a água atravessar a margem, o pet alcançar o vazio ou algum objeto aparecer em dois lugares. Liste separadamente o que foi visto na prévia e o que foi verificado no jogo. Use o [ensaio da Praça](https://github.com/rcorbellini/aidlepets/blob/main/docs/cenarios-producao.md) para essa segunda prova.

## Pedido reutilizável

> Crie [lugar] com vista elevada e luz de [guia da família]. Preserve [área de combate e acessos]. O pet entra por [entrada], passa atrás de [peça próxima] e à frente de [marco], aproxima-se de [alvo] e faz [ação existente]. Separe [partes rígidas], [partes móveis], [itens destacáveis] e [fauna]. Para cada contato mostre espera, gesto, resposta e interrupção. Entregue terreno limpo, máscaras, peças, estados, receita, manifesto, prancha e vídeo com duas voltas do ciclo.

**Exemplo para o Pico.** Planeje uma trilha entre lajes com um pinheiro baixo na frente e um marco de pedra mais acima. Teste a passagem atrás de ambos. Deixe a encosta central livre. Faça uma nuvem distante correr devagar, a ponta do pinheiro ceder à rajada e pequenos flocos cruzarem perto do chão. Como estudo de interação, indique um ponto protegido para beber do degelo e dois pousos de uma ave. Confirme o suporte a cada ação no jogo antes de registrar a entrega como interativa.
