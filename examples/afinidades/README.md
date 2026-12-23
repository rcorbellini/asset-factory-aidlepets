# Seis famílias do AIdlePets

![Comparação das seis famílias em repouso](pacote-idle.png)

Consulte o [guia de produção](https://github.com/rcorbellini/asset-factory-aidlepets/blob/main/docs/arte-pets.md) para novos desenhos.

O traço dourado marca a forma pura de cada família. As outras cinco colunas mostram como o segundo elemento muda a aparência. A espécie continua definida pelo corpo e pelo elemento principal. Os nomes neste guia são os nomes das artes, independentes do nome que o jogador escolheu.

[Andar](pacote-walk.png) · [Ataque](pacote-attack.png) · [Poder](pacote-power.png) · [Beber](pacote-drink.png) · [Colher](pacote-pick.png)

| Família | Origem | O que varia |
| --- | --- | --- |
| Brotinho | Bolota de Folha | A flor que aparece na haste e a cor das folhas |
| Mino | Bolota de Rocha | Os cristais junto à orelha e o tom da pedra |
| Breu | Golem de Sombra | O veio do ombro e o brilho do núcleo |
| Jougofix | Inseto de Folha | O leque, o casco e a faceta da gema |
| Samambaia | Quadrúpede de Folha | A fronde da cauda e a marca na testa |
| Luar | Fantasma de Sombra | A forma da cauda e os dois pavios |

## Reproduzir

Os três primeiros usam uma prancha mestre por família, com variações desenhadas em código na grade nativa. As receitas estão em [Brotinho](https://github.com/rcorbellini/asset-factory-aidlepets/tree/main/art/brotinho), [Mino](https://github.com/rcorbellini/asset-factory-aidlepets/blob/main/docs/cardline.md) e [Breu](https://github.com/rcorbellini/asset-factory-aidlepets/tree/main/art/breu). A geração por CLI, API e formulário inclui as afinidades. Para refazer só os crescimentos, rode `uv run python affinities.py PASTA_PETS` numa cópia dos três modelos. O compositor usa a paleta de `affinityColors` e os encaixes `growth`. O filhote e o jovem compartilham o atlas do adulto, em escala menor.

Na raiz do AIdlePets, rode `uv run python scripts/bichinho_jougofix.py` para gerar as quatro idades do besouro. Na raiz da fábrica, rode `uv run python nursery.py PASTA_PETS --preview filhotes.png` para gerar Samambaia e Luar. Essas duas famílias receberam a forma filhote. As demais fases mantêm o desenho anterior.

Para refazer o ZIP, rode `uv run python scripts/pack_pets.py PASTA_DO_AIDLEPETS pets.zip`. Use a versão do jogo com o [PR 74](https://github.com/rcorbellini/aidlepets/pull/74) integrado. A montagem de referência usa o commit `cd24c144` do AIdlePets. O ZIP contém os atlas do jogo, manifestos, emblemas usados, pranchas comparativas e uma lista de hashes SHA-256.
