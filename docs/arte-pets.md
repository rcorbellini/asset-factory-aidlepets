# Guia de produção dos pets do AIdlePets

Use este guia antes de começar uma família ou revisar um desenho. A meta é **pixel art naturalista de fantasia em 16 bits**, com anatomia estilizada e materiais que respondem à luz do cenário. De longe, procure primeiro o rosto, depois a silhueta e o gesto. De perto, descubra a textura e os sinais do elemento. O pet precisa pertencer ao mesmo mundo que o bosque, a praia e o pico.

![Seis famílias em seis afinidades, na mesma câmera e escala do compositor](../examples/afinidades/pacote-idle.png)

A linha dourada indica a forma pura. Cada outra coluna acrescenta uma segunda afinidade. Esta é uma fotografia da implementação, inclusive dos pontos a melhorar. Use [Brotinho em movimento](../examples/brotinho/movimentos.gif) para estudar o peso e a flexão, [Mino](../examples/mino/movimentos.gif) para superfícies minerais e a [Clareira](../art/bosque/clareira.png) para luz e atmosfera. Um personagem antigo orienta a identidade, o jogo orienta o enquadramento e a Clareira orienta o acabamento. Recorte a interface antes de enviar qualquer referência ao modelo.

## 1. Como desenhar

1. **Silhueta.** Escreva três características que ainda devem aparecer após a mudança. Desenhe a mancha escura a 48 px e confira a 24 px. Separe a cabeça do dorso, deixe ar entre os membros e identifique a direção pelo focinho ou pelo olhar. Duas espécies precisam se distinguir sem cor. Reserve os punhos de pedra para corpos que realmente pedem isso.
2. **Câmera.** Projeção ortográfica em três quartos, ligeiramente de cima, olhando à direita no mestre. Mostre o topo e a lateral. Desloque o par de olhos para o lado do focinho. O membro distante fica um pouco mais alto, menor e mais escuro. Espelhe no jogo, inclusive o ponto de disparo.
3. **Valor e volume.** Luz quente do alto à esquerda, sombra mais fria para baixo e à direita. Faça primeiro três massas grandes, luz, meio-tom e sombra. Acrescente sombra de contato sob folhas, placas e sobreposições. Use uma rampa curta de quatro a seis tons por material, compartilhada entre ações. Comece com 20 a 32 cores no corpo e só acrescente uma cor se ela mudar a leitura a 48 px.
4. **Contorno.** Deixe a borda externa escura nos lados em sombra. No lado iluminado, troque trechos da linha pelo tom escuro local. Emendas internas recebem um degrau de sombra. Evite contornar cada peça com preto, cobrir o corpo de riscos ou espalhar pixels de ruído. Agrupe cor em planos com bordas decididas. Guarde os pontos isolados para brilho de olho, orvalho e faíscas.
5. **Materiais.** Folhas têm nervura e borda translúcida sugerida por cor clara opaca. Pelo pede tufos curtos no perfil. Quitina pede reflexo curvo e uma faixa de transição entre luz e sombra. Metal pede luz estreita quebrada. Cristal tem faces com valores distintos. Faça o branco mais forte aparecer no olhar ou na emissão deliberada de um poder.
6. **Expressão.** Use olhos com pupila, sombra da pálpebra e reflexo coerente com a luz. Preserve o olhar durante o movimento. Teste sem rótulo se é possível distinguir sono, alegria, raiva, dano e derrota. Sombras no chão, nomes, medalhas e efeitos transitórios ficam fora do corpo.

### Diagnóstico do Jougofix

Preserve o besouro baixo em três quartos, as antenas e o casco turquesa com gema dorsal. Na prancha, a viseira e o friso dourado formam faixas contínuas, e as emendas têm tanto contraste quanto o rosto. A gema alta retangular e os filetes claros deixam a figura mais próxima de um emblema plano que dos outros animais. O movimento novo das patas ajuda a leitura, mas o acabamento ainda pede uma passada própria.

Na próxima pintura, arredonde os élitros em dois grandes planos, faça a luz deslizar pela curva e escureça a junção sob a viseira. Interrompa o ouro nas áreas em sombra. Reserve o amarelo quase branco para duas ou três quinas. Abra uma área tranquila ao redor do olho próximo. Diferencie os três pares de patas por sobreposição, deixe o par distante na sombra e faça a pétala ou nadadeira nascer debaixo do casco. A gema só disputa o foco com o rosto durante a carga. Compare ao lado do Brotinho e da Samambaia em repouso, na passada e no ataque. Se a primeira leitura ainda for uma barra de ouro, volte às massas de luz antes de acrescentar detalhes.

## 2. Separação para animar

Para novas famílias, adote como **mínimo de autoria sete peças de movimento e três controles de expressão por anatomia**. São dez partes editáveis. Uma função que redesenha uma parte ou uma máscara independente vale como peça. Os olhos, pálpebras e boca podem ficar no mesmo atlas do corpo depois da montagem. Uma prancha de sete recortes sem os controles de expressão é um ponto de partida. Estes mínimos são uma orientação para arte nova. Os importadores atuais também aceitam pacotes legados.

| Corpo do jogo | Peças de movimento antes da montagem | Mínimo com expressão |
| --- | --- | ---: |
| Bolota | corpo, dois brotos ou orelhas, dois braços, dois pés | 10 |
| Bípede | cabeça, tronco, dois braços, duas pernas, cauda ou crista | 10 |
| Quadrúpede | cabeça, peito, quadril, quatro patas, cauda | 11 |
| Ave | cabeça, peito, duas asas, dois pés, leque da cauda | 10 |
| Serpente | cabeça, pescoço, quatro segmentos sobrepostos, ponta da cauda | 10 |
| Fantasma | capuz, corpo, dois braços, dois pavios, cauda | 10 |
| Inseto | cabeça, tórax, abdômen, seis patas, duas antenas, dois élitros, gema ou leque | 17 |
| Golem | cabeça, tronco, dois antebraços, dois punhos, dois pés, núcleo | 12 |
| Anfíbio | cabeça, tronco, dois braços, duas coxas, dois pés, bolsa vocal | 12 |

Os três controles são olhar, pálpebras e boca ou mandíbula. Se a anatomia não tiver boca, use um sinal expressivo equivalente. Uma folha não precisa virar orelha para caber no molde. Divida ainda as pontas que atrasam, dobram ou passam à frente do rosto. No Jougofix, separe também a carga luminosa da gema.

- Desenhe cada peça inteira sob a vizinha. Deixe dois pixels nativos de sobreposição nas juntas quando possível. Marque pivô, lado, ordem de desenho e limites de rotação. Olhe as juntas na flexão máxima.
- Guarde os mestres em RGBA, recortes ou funções de desenho reproduzíveis. Exporte pelo menos quatro planos lógicos para uma nova família articulada, fundo anatômico, corpo e rosto, membros próximos, luz e efeitos. O compositor pode juntar planos no atlas final. Preserve a fonte separada.
- Mantenha apêndices de afinidade, máscara de pele, emblema lendário, raros, chapéu e equipamento em camadas condicionais quando aplicáveis. Identifique o que está desativado no manifesto. Não grave a sombra do cenário, o projétil em voo ou o impacto no atlas de repouso.
- Use uma referência mestre por anatomia. Faça a difusão da prancha uma vez, fixe seed, perfil, workflow e hashes e articule os quadros na grade. Não gere cada quadro isoladamente. Salve também o original, a prancha recortada, as peças, o manifesto e a prévia.

## 3. Cobertura que precisa ser declarada

Uma família corresponde a **corpo + elemento principal**. O nome da conta ou do pet não escolhe a arte. Com principal Folha, por exemplo, confira Folha pura, Folha com Brasa, Maré, Raio, Sombra e Rocha. Principal Maré com secundário Folha é outra família. Afinidade ausente, neutra ou repetida usa a forma pura. Um corpo de elemento principal neutro precisa de decisão própria.

| Eixo | Entrega completa por família |
| --- | --- |
| Idades | Filhote, jovem, adulto e veterano. Quatro leituras de silhueta e proporção |
| Elementos | Uma forma pura e cinco secundárias por idade. Seis referências visuais lado a lado |
| Ações | 20 clipes em cada combinação, nos dois sentidos |
| Total | 24 aparências, 480 combinações de aparência e ação, 960 verificações contando o espelho |

A 157 quadros por conjunto, são 3.768 quadros compostos antes do espelho. Não são 3.768 imagens pintadas à mão. Reutilize articulação, máscaras, atlas e o espelho do motor. Uma família com quatro anatomias distintas e sete peças móveis por idade tem 28 peças móveis de origem, além das expressões e afinidades. Para inseto são 56 peças móveis nas quatro idades. Uma peça pode ser gerada por código com parâmetros de idade.

**Idade.** Filhote tem cabeça relativamente grande, membros curtos e brotos pequenos. Jovem alonga as pernas e desenvolve o apêndice. Adulto abre a forma completa. Veterano muda perfil, postura ou superfície com uma marca de história. Referências de altura na grade de 48 são 27, 33, 40 e 44 px. Escala sozinha é cobertura provisória. Adulto e veterano podem compartilhar arquivos se a camada de veterano produzir uma diferença visível. Se houver anatomia exclusiva, registre o caminho de veterano no seletor do jogo.

**Afinidade.** Mude pelo menos uma forma na silhueta e um detalhe de material ou movimento. Brasa sobe em línguas de fogo. Maré dobra em barbatana ou gota. Folha abre frondes. Raio quebra o perfil em pontas angulosas. Sombra curva a ponta e reduz a luz interna. Rocha forma placas e facetas. Traduza o motivo para cada animal. Use cauda na raposa, flor na muda, cristal na orelha do Mino, leque no besouro. Preserve o elemento principal e a leitura sem efeitos. Separe a variação anatômica da tinta, do brilho, da raridade e das formas especiais. Confira também o emblema do elemento principal no lendário.

## 4. Ações e tempo

Padrão de produção de novos kits em `cardline_spec.CLIPS` e `round_rig.CONTACTS`. O relógio usa milissegundos por quadro. Os índices começam em zero.

| Clipe | Quadros × ms | Repete | Leitura mínima |
| --- | ---: | :---: | --- |
| idle | 8 × 150 | sim | Respira e move a ponta com atraso |
| walk | 8 × 100 | sim | Alterna os apoios sem arrastar o pé |
| run | 8 × 72 | sim | Amplia a passada e inclina o corpo |
| attack | 12 × 95 | não | Prepara, solta no 6, recupera |
| critical | 12 × 85 | não | Maior antecipação e extensão, solta no 6 |
| power | 12 × 104 | não | Carrega na anatomia correta e solta no 6 |
| hurt | 5 × 82 | não | Recua e volta a apoiar |
| dodge | 8 × 78 | não | Tira o corpo da linha e retorna |
| eat | 8 × 115 | sim | Membro ou focinho traz comida à boca |
| drink | 8 × 125 | não | Boca encontra água no 4 |
| pick | 8 × 125 | não | Garra, pata ou folha encontra o fruto no 4 |
| sleep | 6 × 240 | sim | Abaixa, fecha os olhos e respira |
| blink | 4 × 72 | não | Aberto, fecha, reabre |
| victory | 10 × 110 | não | Expande a silhueta e pousa |
| defeat | 8 × 130 | não | Perde o apoio e termina abatido |
| guard | 6 × 132 | sim | Protege a frente mantendo leitura do rosto |
| watch | 6 × 142 | sim | Olhar e cabeça buscam o alvo |
| happy | 8 × 110 | sim | Sorriso e salto leve |
| angry | 6 × 110 | sim | Tensiona olhos e postura |
| sad | 6 × 145 | sim | Recolhe o apêndice e baixa a cabeça |

Na arte legada, leia `frameDurationMs`, `releaseFrame` e `contactFrame` do manifesto. O Jougofix atual usa quatro quadros por ação e eventos no índice 2. Não force o índice 6 em um atlas de quatro quadros. A simulação resolve dano e impacto. A arte declara onde e quando o gesto acontece.

## 5. Entrega e verificação

- Grade física de 48 × 48, com transparência recortada. Amplie 8× por vizinho mais próximo. Atlas de 384 × 384 por célula, quatro colunas, origem [192, 365]. A última linha nativa do apoio é 45. O deslocamento vertical de −3 no atlas deixa a borda inferior em 365. Reserve margem superior e lateral em todas as poses.
- Em cada quadro, mantenha pelo menos 14 âncoras inteiras e todas as referenciadas pelas camadas. Confira cabeça, olhos, boca, crista, ombros, mãos, pés, dorso, núcleo, raiz, saída do poder, contato e emblema. Se a anatomia mudar com a afinidade, ajuste também as âncoras. Verifique se o fruto continua preso à mão e se o disparo espelhado troca o sinal do eixo horizontal.
- Publique uma matriz com seis colunas e quatro linhas por família. Entregue tiras de ações, prévia animada, referências e receita. Registre em cada linha se a arte é própria, compartilhada, provisória ou antiga. Separe a cobertura disponível no jogo da meta de produção. Uma pasta existente não comprova que há um desenho exclusivo.
- Confira em movimento, no chão claro e escuro, no rancho e no combate, em 320, 390 e 1200 px. Veja o retrato a 48 px e o pet a 24 px. Inspecione olhos, bordas, emendas, apoio, espelho, ataque, poder, contato, movimento reduzido e emblema. Valide o manifesto, carregue os arquivos pelo compositor real e rode os testes da fábrica e do jogo.
- Para o pacote atual, consulte [a matriz e as receitas](../examples/afinidades/README.md). Jougofix possui quatro desenhos de idade e seis afinidades, com animação curta. Mino, Breu e Brotinho aproveitam os mesmos atlas em escalas diferentes. Samambaia e Luar só têm a forma de filhote redesenhada. Esses limites devem acompanhar qualquer entrega parcial.
