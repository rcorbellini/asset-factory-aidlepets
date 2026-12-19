---
name: cena-modular
description: Use no Asset Factory para produzir ou revisar cenários de jogo, refazer peças com ComfyUI, recortar partes animáveis e exportar pacotes independentes. Serve para biomas novos e para atualizar o Bosque.
---

# Cena modular

1. Leia AGENTS.md e docs/cenas.md. Abra a guia aprovada e a última prévia. Para esta família, use art/bosque/clareira.png e art/bosque/bosque-722.png. A interface do consumidor só informa o espaço livre, a escala e as sobreposições.
2. Escolha a operação mais barata. Para reposicionar ou mudar o vento, edite a receita e reexporte. Para variar uma única peça, use remake. Para uma nova composição, comece pelo rascunho de asset-scene-draft a partir da pintura do lugar, revise a prévia marcada e gere com build-scene.
3. Antes da difusão, registre na receita o que fica no chão, o que passa à frente, o que se dobra, destaca, acende ou troca de estado. Dê uma máscara, apoio e contato a cada elemento. Planeje o preenchimento atrás de toda parte que sai do lugar.
4. Inspecione terreno sem peças, folha de recortes, PNGs isolados e animação. Confira o personagem atrás e à frente, colheita, bordas, transparência e o estado parado. Confira também o atlas no consumidor quando houver importação.
5. Rode os testes e indique a pasta bundle, a receita, as seeds e os limites da prova. Não distribua runs, o ambiente, os dados de QA ou a captura de referência. Só envie os arquivos de entrega ao destino solicitado.

Na Praia use scenes/praia.yaml. Confira a passagem sob os cinco gomos, os dois contatos na espuma e a silhueta entre as folhas com key. A faixa central precisa ficar aberta para chegadas de qualquer direção.
