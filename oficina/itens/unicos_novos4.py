"""a terceira volta: a luva de gosma pendurada, pingando pelos dedos (a pata para cima é a das Luvas do Tremor), e os olhos numa tira de sombra, grandes. uso: unicos_novos4.py pNNN.json"""
import json, sys
from equip import EST, PATA
from unicos import A, FIM
U = {
 'luvas_gosma_pinga': ("pale peach", "One plush paw mitten hanging down, shaped like the round paw of a toy bear, made entirely of thick shiny translucent teal slime. The wide round cuff opening is at the top, and the big round paw is at the bottom, with three fat round toe bumps pointing down, and each toe stretches into a long heavy drip of slime with one loose drop falling below. Strong white glossy shines on the upper left, two small round bubbles, and one big round pink ball floating inside the middle of the paw."),
 'olhos_famintos_tira': ("pale peach", "A strip of living black-violet shadow worn over the eyes like a bandana, seen from the front, with no metal, no glass and no frame. On it, two enormous round glowing yellow eyes with small dark pupils, side by side and taking almost the whole height of the strip: the left eye is much bigger than the right eye, and one tiny yellow eye sits above them. Both ends of the strip tear into long curling smoky wisps that rise at the left and at the right, with a thin bright lilac light along the upper edge."),
}
if __name__ == '__main__':
    def pedido(k): fundo, ideia = U[k]; fim = FIM % fundo; return EST + PATA + A + ideia + (fim.replace('no animal, no face, no hand', 'no animal, no hand') if k.startswith('olhos') else fim)
    json.dump({k: dict(cru=1, w=512, h=512, n=8, refs=['mon/estilo-praca.png'], p=pedido(k)) for k in U}, open(sys.argv[1], 'w'), indent=1); print(len(U))
