# A fábrica de arte do AIdlePets

Pinta a arte do [AIdlePets](https://aidlepets.com) no PC do dono, com o mesmo gerador que fez os cenários, os bichinhos, os monstrinhos, os
chefões, os itens e as magias do jogo.

**[Pedir uma arte](https://github.com/rcorbellini/asset-factory-aidlepets/issues/new/choose)** · [Como pedir e o que volta](docs/pedidos.md)

Só o dono do repositório pede. O pedido de outra pessoa não entra na fila.

## Como funciona

1. A issue de um formulário ganha a etiqueta `asset-fila` ([pedido.yml](.github/workflows/pedido.yml)).
2. Um temporizador no PC da placa olha a fila a cada 45 segundos e roda o [pedidos.py](pedidos.py).
3. O texto entra num molde nosso ([tipos.py](tipos.py)): o traço, a luz, a pose e o fundo já vêm prontos, e uma pintura nossa vai junto como referência.
4. O pintor ([oficina/g4.py](oficina/g4.py), o FLUX.2 klein 4B) faz de uma a quatro propostas. A placa é uma só, e a fila dela é a mesma das sessões.
5. O [acabamento.py](acabamento.py) tira o fundo, reduz ao tamanho do jogo e monta a folha.
6. A entrega sai numa release, e a resposta na issue mostra a folha.

Nada entra no jogo sozinho. O corte das peças, o esqueleto e a montagem são de uma sessão do
[aidlepets](https://github.com/rcorbellini/aidlepets), com os guias de lá.

## O que há aqui

| Pasta | O que é |
|---|---|
| `pedidos.py`, `tipos.py`, `acabamento.py` | a fila, os moldes e a entrega |
| `estilo/` | as nossas pinturas que dão o traço, e os 17 lugares inteiros, em 752 × 1200 |
| `oficina/` | a bancada: os scripts e os pedidos que fizeram a arte do jogo |
| `entregas/` | os pedidos já pintados. Fica só no PC, e o [Variar] parte daqui |

Na oficina, `lugares/` são os cenários, `mon/` os monstrinhos, `chf/` os chefões, `pet/` os bichinhos, `itens/` os itens e `magia/` as magias. Os
`pNNN.json` são os pedidos de cada rodada, e as pinturas dela ficam em `rNNN/`, só no PC. Os scripts chamam a oficina de `~/gerador-cenarios`, que é
um atalho para cá.

## Pintar pelo terminal

```bash
~/gerador-cenarios/fila.sh g4.py p300.json r300 1,2,3    # os pedidos do arquivo, nas sementes 1, 2 e 3
```

## Montar num PC novo

Precisa de Ubuntu, `uv`, `gh` e uma placa NVIDIA de 8 GB. Os modelos ocupam uns 16 GB.

```bash
scripts/instalar-pintor.sh   # o ambiente, os modelos e o atalho
scripts/instalar-fila.sh     # liga a fila das issues
uv run -q pytest -q          # os testes não usam a placa nem a rede
```

Para parar a fila: `systemctl --user stop asset-factory.timer`. O que ela fez: `journalctl --user -u asset-factory`.

## A origem

Os modelos são o FLUX.2 klein 4B e o SAM 2.1, os dois com licença Apache 2.0. As referências são só nossas, e nenhum desenho de outro jogo entra.
A fábrica anterior está na etiqueta [`fabrica-antiga`](https://github.com/rcorbellini/asset-factory-aidlepets/tree/fabrica-antiga).
