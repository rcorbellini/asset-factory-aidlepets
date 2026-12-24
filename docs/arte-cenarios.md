# Cenários vivos · guia de direção e produção

**A Praça é a referência de comportamento.** Observe como o pet some parcialmente atrás da fonte, mira uma fruta que balança e acompanha um inseto até outra flor. A identidade visual vem da [Clareira do Ent](../art/bosque/clareira.png) e da pintura aprovada do bioma. Use o jogo para medir enquadramento, acesso e escala. Mantenha controles, barras e capturas da interface fora das referências de geração.

| Chão sem objetos | Peças recortadas | Montagem de conferência |
| --- | --- | --- |
| ![Textura de chão do Bosque](../examples/bosque/terrain.png) | ![Peças do Bosque](../examples/bosque/pieces.png) | ![Prévia do Bosque](../examples/bosque/preview.png) |

Compare o [Bosque em movimento](../examples/bosque-agua.mp4) e a [Praia em movimento](../examples/praia.mp4). A prévia ajuda a escolher a composição. Entregue também tudo que permite retirar uma árvore, caminhar atrás dela e tocar em um fruto.

## 1. Desenhe a experiência antes da pintura

Escreva uma frase com o percurso. Por exemplo, o pet entra pela areia, passa sob as folhas da palmeira, para na espuma e volta ao centro. Marque a entrada, a saída, o caminho, o apoio de cada obstáculo e a posição dos pés em cada parada. Simule com uma mancha do tamanho do pet e outra do tamanho do maior inimigo esperado.

- **Câmera.** Use vista elevada em três quartos, com chão visível entre volumes. Mantenha o ângulo das elipses, o tamanho dos objetos repetidos e a direção das sombras. Portas, bancos, degraus e frutos devem permitir que um personagem de referência os use.
- **Composição.** Escolha um marco reconhecível mesmo em miniatura. Na Praça é a fonte. Faça um percurso visual entre esse marco, uma clareira de contraste baixo e uma borda próxima que o ator possa cruzar. Abra espaço para chegadas, barras, efeitos e grupos. Confira o centro durante a luta mais cheia.
- **Cor e luz.** Comece em cinza. Agrupe a distância em valores próximos, reserve os escuros para contato e vegetação próxima e limite os pontos mais claros. Ilumine do alto à esquerda. No Bosque use verde-musgo, azul-petróleo e ocre. Na Praia preserve areia quente e sombras frias sob a folhagem. Mude a matéria com o bioma e mantenha a mesma leitura de volume.
- **Grade.** Escolha uma grade de autoria para todo o lote. Fixe nela contornos, recortes e posições finais. Compare a escala das folhas, tábuas, rachaduras e seixos lado a lado. Reagrupe ruído em manchas de luz, meio-tom e sombra. Verifique a 1× e em ampliação inteira com vizinho mais próximo. Evite bordas claras no alfa e detalhes que piscam com o vento.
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

Na [receita do Bosque](../scenes/bosque.yaml), confira `terrain`, `rim`, `assets`, `instances`, `foot`, `radius`, `crown`, `animation`, `spawn` e `route`. Na [Praia](../scenes/praia.yaml), os contatos de margem são (175, 131) e (250, 146) na grade da receita. Confira a transformação para a grade do jogo. A Praça possui código próprio. O pacote genérico não cria automaticamente o voo, a intenção do pet ou a resposta de uma fonte.

Siga a [receita técnica](cenas.md) para layout, máscaras, difusão por peça e exportação. Registre perfil, guia, seed, versões, resolução, origem das coordenadas e o que ainda depende do consumidor. Reexporte os exemplos offline a partir da raiz da fábrica.

```bash
uv run --frozen asset-bundle examples/bosque --recipe scenes/bosque.yaml
uv run --frozen asset-bundle examples/praia --recipe scenes/praia.yaml
```

**Aceite.** Anexe a prancha de peças, a imagem sem objetos, máscaras, estados, manifesto e um vídeo com dois ciclos e uma travessia completa. Inclua aproximação, contato, interrupção, defesa e volta ao repouso. Compare dia, noite, chuva, movimento reduzido e tela pequena. Reprove se uma folha cobrir um aviso, a água atravessar a margem, o pet alcançar o vazio ou algum objeto aparecer em dois lugares. Liste separadamente o que foi visto na prévia e o que foi verificado no jogo. Use o [ensaio da Praça](https://github.com/rcorbellini/aidlepets/blob/main/docs/cenarios-producao.md) para essa segunda prova.

## Pedido reutilizável

> Crie [lugar] com vista elevada e luz de [guia da família]. Preserve [área de combate e acessos]. O pet entra por [entrada], passa atrás de [peça próxima] e à frente de [marco], aproxima-se de [alvo] e faz [ação existente]. Separe [partes rígidas], [partes móveis], [itens destacáveis] e [fauna]. Para cada contato mostre espera, gesto, resposta e interrupção. Entregue terreno limpo, máscaras, peças, estados, receita, manifesto, prancha e vídeo com duas voltas do ciclo.

**Exemplo para o Pico.** Planeje uma trilha entre lajes com um pinheiro baixo na frente e um marco de pedra mais acima. Teste a passagem atrás de ambos. Deixe a encosta central livre. Faça uma nuvem distante correr devagar, a ponta do pinheiro ceder à rajada e pequenos flocos cruzarem perto do chão. Como estudo de interação, indique um ponto protegido para beber do degelo e dois pousos de uma ave. Confirme o suporte a cada ação no jogo antes de registrar a entrega como interativa.
