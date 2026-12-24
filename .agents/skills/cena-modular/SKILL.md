---
name: cena-modular
description: Use na Asset Factory para criar ou revisar cenários vivos, separar planos e peças, planejar oclusão, água, vento, fauna e interações, regenerar com ComfyUI e exportar pacotes.
---

# Cena modular

Leia o [guia de cenários vivos](../../../docs/arte-cenarios.md). Esboce a travessia, os apoios e os alvos antes de gerar. Use a Praça como referência de comportamento. Registre quais ações foram testadas no consumidor e quais ainda dependem de integração.

1. Leia AGENTS.md e docs/cenas.md. Abra a guia aprovada e a última prévia. Para o AIdlePets, use art/dunas/estudo-2.png como referência comum de acabamento. Preserve os marcos e as cores do bioma. Valide com o dono a base de 376 × 600 sem interface e com Mino, Jougofix, Dante e Leiteiro antes dos recortes. A Praça orienta as interações. Use scripts/scene_study.py para preparar a prova de alta resolução na grade final. Consulte a revisão dos 17 lugares ligada no guia. Reproduza as receitas antigas apenas para comparar ou manter os pacotes existentes. A interface do consumidor só informa o espaço livre, a escala e as sobreposições.
2. Escolha a operação mais barata. Para reposicionar ou mudar o vento, edite a receita e reexporte. Para variar uma única peça, use remake. Para uma nova composição, comece pelo rascunho de asset-scene-draft a partir da pintura do lugar, revise a prévia marcada e gere com build-scene.
3. Antes da difusão, registre na receita o que fica no chão, o que passa à frente, o que se dobra, destaca, acende ou troca de estado. Dê uma máscara, apoio e contato a cada elemento. Planeje o preenchimento atrás de toda parte que sai do lugar.
4. Inspecione terreno sem peças, folha de recortes, PNGs isolados e animação. Confira o personagem atrás e à frente, colheita, bordas, transparência e o estado parado. Confira também o atlas no consumidor quando houver importação.
5. Rode os testes e indique a pasta bundle, a receita, as seeds e os limites da prova. Não distribua runs, o ambiente, os dados de QA ou a captura de referência. Só envie os arquivos de entrega ao destino solicitado.

Na Praia use scenes/praia-estudo-2.yaml e scripts/painted_scene.py. A receita praia.yaml reproduz a edição anterior de seed 813. Confira a passagem sob os cinco gomos, a corda do barco, os contatos na espuma em (140, 120) e (242, 126), a silhueta entre as folhas com key e a virada do Natal no jogo. A faixa central precisa ficar aberta para chegadas de qualquer direção.
