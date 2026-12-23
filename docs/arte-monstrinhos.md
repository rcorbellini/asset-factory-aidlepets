# Monstrinhos da defesa · guia de direção e produção

**Primeira proposta de direção, dezembro de 2026.** O jogador deve identificar a criatura, entender como ela se desloca e distinguir o perigo no meio de uma leva. Para decidir se o desenho funciona, comece pelo menor tamanho de combate. O retrato ampliado vem depois.

A referência de luz é a [Clareira do Ent](../art/bosque/clareira.png). Para comparar volumes, veja os [pets em movimento](../examples/afinidades/pacote-walk.png). Dentro desse mundo de fantasia em pixel art naturalista de 16 bits, o pet concentra a expressão no rosto. O monstrinho entrega primeiro **o corpo em ação**. Uma asa aberta, um casco baixo ou uma barriga prestes a saltar deve contar a história mesmo sem o nome. Deixe para o chefão a escala monumental e as mudanças de fase.

## Primeiro ensaio · Caranguejo da Praia

![Estudo esquemático em três vistas do caranguejo, em silhueta, cor e grupos afastados](caranguejo-estudo.svg)

O esquema mostra como revisar as massas. Os grupos estão simplificados e a imagem é um estudo. A referência final será escolhida depois do ensaio na [Praia](../examples/praia/preview.png).

O Caranguejo compartilha o tipo de defesa do Besouro. Preserve o casco resistente e desenhe outra anatomia. Apoie o peso em patas laterais, abra um vão entre as pinças e os olhos altos e deixe a pinça dominante proteger um lado. O corpo avança de lado enquanto o olhar vigia o destino. Na reação a um golpe, os olhos descem e a pinça fecha antes de o casco voltar a subir.

Produza duas propostas com a mesma câmera e o mesmo tamanho aparente. Em **A**, explore um casco trapezoidal largo, baixo e fosco, com uma pinça em escudo. Em **B**, arredonde o casco como um seixo molhado, alongue as pernas e abra as duas pinças em alturas diferentes. Compare as duas em preto sobre areia e espuma. Se o vão dos olhos fechar, solte as pontas das pinças antes de adicionar contorno. Escolha uma estrutura e termine a pintura somente nela.

## Como pintar

1. **Câmera e massa.** Observe o dorso em três quartos de cima. Mostre o plano de cima, a face que recebe luz e a lateral em sombra. Reserve espaço para a extensão máxima do golpe, o adereço e o contato com o chão. Faça a criatura olhar para onde vai mesmo quando o movimento é lateral.
2. **Valores.** Bloqueie três famílias em cinza. Use a massa intermediária no corpo, a escura para juntar a face inferior aos apoios e a clara para a face ou ferramenta de ação. Em fundo claro reforce a sombra inferior. Em fundo escuro abra uma quebra clara no lado iluminado. Confira em cinza com e sem a sombra projetada.
3. **Matéria.** A luz quente vem do alto à esquerda. No piloto, junte vinho frio nas articulações, telha na casca, coral no plano superior e um acento de pêssego na aresta úmida. Na gosma, deixe a cor do miolo atravessar a borda e concentre reflexos na curva. Em asas finas, escureça as nervuras junto ao corpo e deixe espaço entre as pontas. Em fungos, faça uma aba opaca projetar sombra sobre as lamelas.
4. **Grade.** Faça o primeiro bloqueio sobre a caixa lógica de 28 × 28 do AIdlePets, com apoio (14, 26). Para testar detalhe fino, trabalhe em múltiplo inteiro e volte à escala de jogo. Fixe a grade durante o clipe. Una pixels em manchas contínuas, interrompa o contorno onde a luz recorta a forma e preserve vãos transparentes. Exporte com vizinho mais próximo. Elimine halos, serrilhado acidental entre quadros e detalhes que piscam.
5. **Hierarquia.** Use um gesto dominante e uma reação secundária com atraso curto. Reserve os brancos mais intensos para impacto. Um olho, duas articulações e uma borda luminosa competindo entre si pedem simplificação. Confira o inimigo ao lado de um pet, da barra e de outro inimigo sobreposto.

## Separação mínima proposta por anatomia

Conte partes que mudam de posição ou desenho independentemente. Um atlas pode conter todas. Some a sombra, os sinais e os efeitos fora da conta. Pinte a continuação escondida de cada junta. Dê um pivô local à raiz de cada apêndice e mantenha o encaixe coberto nas duas poses extremas.

| Corpo | Partes mínimas | Separação para começar | Prova de peso |
| --- | ---: | --- | --- |
| Gelatinoso | 4 | base de contato, volume, miolo, face | A base alarga antes do salto e volta a tocar o chão primeiro. |
| Alado | 7 | tronco, cabeça, duas raízes e duas pontas de asa, cauda ou pés | As pontas invertem depois das raízes. A sombra continua no chão. |
| Fungo | 5 | pé, haste, aba, chapéu, face | A haste comprime, a aba chega depois. Separe os brotos quando existirem. |
| Espectral | 5 | núcleo, face, manto, duas pontas | O núcleo lidera a curva, as pontas recuperam em tempos distintos. |
| Quadrúpede | 7 | tronco, cabeça, quatro apoios, cauda ou crista | Um par sustenta o corpo enquanto o outro passa. |
| Inseto de seis patas | 10 | cabeça, tórax, abdome, seis patas, defesa dorsal | Alterne dois tripés. Se as asas abrirem, separe cada cobertura. |
| Caranguejo | 13 | casco, dois olhos, quatro grupos de patas, dois braços e duas metades por pinça | Um apoio de cada lado segura o casco enquanto a pinça dominante fecha. |

Acrescente controle de olhar e fechamento dos olhos onde houver olhos. As peças de uma pinça precisam de uma base e um dedo móvel. Se uma variante substituir o desenho inteiro da pinça, troque também a âncora de disparo. Os números são metas de autoria. O compilador valida o formato e aceita receitas técnicas menores.

## Movimento e sinais

A [receita de demonstração](../actors/crab.yaml) mostra o formato do [compilador](../actors.py). Ela serve para testar a integração. O caranguejo de 24 × 24 dessa receita continua fora do catálogo. Cada tick dura 125 ms. Os mínimos abaixo contam poses distintas de autoria. Segurar a pose por mais ticks muda o ritmo. Ajuste o tempo exibido aos eventos reais.

| Clipe exigido no pacote | Poses propostas | Leitura e sequência |
| --- | ---: | --- |
| `idle` | 3 | repouso, inspiração, acomodação. Deixe o piscar fora da pulsação regular. |
| `walk` | 6 | apoio, passagem e impulso de cada lado. Para voo ou salto, use o ciclo equivalente. |
| `attack` | 4 | preparar, estender, tocar, recuperar. Sinais `warn → impact → recover`. |
| `cast` | 5 | antecipar, concentrar, soltar, responder ao impacto, recuperar. Sinais `warn → release → impact → recover`. |
| `hit` | 3 | contração, recuo, retorno à pose em curso. Preserve a posição simulada. |
| `fall` | 4 | perder apoio, cair, acomodar, desaparecer. Encerre o clipe uma vez. |

São **25 poses em seis clipes** por forma de combate, com prova nos dois sentidos. Registre os clipes que ficam só na biblioteca. Um inimigo que apenas avança não ganha ataque ou magia por ter esses arquivos. Para divisão, cura, proteção ou entrada subterrânea, prepare um gesto extra somente quando o evento existir.

Use `feet` para o apoio e âncoras locais para `mouth`, `launch` e `target`. Separe fundo (`far`), sinal no piso (`floor`), efeito rente ao chão (`ground`), corpo (`body`) e efeito aéreo (`air`). Mantenha projétil e impacto soltos. Ligue o projétil à saída na liberação e o impacto à posição confirmada pelo jogo. Preserve avisos estáticos com movimento reduzido.

## Variantes e aceite

Para cada espécie liste lugar, tipo, elemento e modificadores realmente recebidos. Uma espécie regional muda anatomia e gesto. Um elemento, quando variável, muda um material e um detalhe de forma, preservando a espécie. Confira a versão sem efeitos. As idades dos pets não entram nessa conta. No AIdlePets, compare normal, veloz, blindado, gigante, esquivo e furioso onde aplicáveis. Não confunda o brilho de uma afinidade com o aviso de ataque ou a proteção temporária.

Teste o caminho de entrega a partir da raiz da fábrica, com os projetos lado a lado.

```bash
lote=$(uv run --frozen -q asset-actor actors/crab.yaml)
node ../aidlepets/scripts/qa_actor.mjs "$lote"
```

Para aprovar a primeira referência, anexe ao pedido a receita, seed e versões quando houver geração, as duas silhuetas, escala de cinza, cor em tamanho real, peças afastadas e uma leva gravada. Faça outra pessoa apontar a espécie, o sentido e a ação sem ler o nome. Reprove se depender da cor, perder pés, duplicar a placa, deslizar em repouso ou encobrir o aviso. Guarde a escolha, o motivo, a revisão e as limitações junto da referência. Até essa escolha, rotule o resultado como estudo.

Veja o [roteiro do AIdlePets](https://github.com/rcorbellini/aidlepets/blob/main/docs/monstrinhos-producao.md) para testar a chave regional, a densidade, a silhueta de dano e a leva.

## Pedido reutilizável

> Redesenhe [espécie] de [lugar] para [tipo da defesa]. Preserve [três traços de identidade]. Mostre [função] pelo gesto de [parte]. Compare duas silhuetas sobre [piso claro] e [piso escuro] ao lado de [pet de escala]. Use a luz da Clareira. Liste as partes e os pontos de articulação. Separe sombra, aviso e efeitos. Monte os seis clipes e identifique quais eventos existem no jogo. Confira [variantes disponíveis] sem depender só da cor. Entregue receita, prancha, ciclo e prova em uma leva.

Para o próximo ensaio, compare **Besouro da Praça, Caranguejo da Praia e Joaninha do Bosque**. Os três podem comunicar proteção de modos distintos. O primeiro fecha as mandíbulas, o segundo levanta uma pinça e a terceira recolhe os apoios sob a cúpula. São sugestões de atuação para a revisão visual. Preserve os desenhos já aprovados até validar a substituição.
