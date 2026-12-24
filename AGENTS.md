# Asset Factory

Orquestração Python local, workflows ComfyUI em JSON e perfis YAML. Documentação e comentários em PT-BR. Identificadores de código em inglês. Mantenha o motor independente de cada jogo.

Para cenários leia docs/arte-cenarios.md e use a skill cena-modular em .agents/skills/cena-modular. Para o AIdlePets, use art/dunas/estudo-2.png como referência comum de acabamento. Preserve os marcos e as cores do bioma. Valide com o dono a base de 376 × 600 sem interface e com Mino, Jougofix, Dante e Leiteiro antes dos recortes. A Praça orienta as interações. Não leve layout da página, vidro, botões ou capturas de interface para o prompt, a paleta ou o treinamento.

Entregue terreno limpo, camadas, peças com transparência, partes móveis, estados e manifesto. Uma prévia achatada serve para conferir. Guarde a receita e o fluxo para regenerar por seed. Separe tarefas gráficas locais, difusão e montagem em tempo de execução. Nenhum serviço do jogo deve depender do ComfyUI.

Use uv run -q pytest -q e confira o cenário em movimento. As pastas runtime, references e runs são locais. Ao trocar o formato, atualize o exportador, os testes e docs/cenas.md. Avise sobre incompatibilidades com o importador do consumidor.

Para personagens, monstros, chefes e poderes visuais use .agents/skills/ator-modular/SKILL.md. Para monstrinhos da defesa, leia docs/arte-monstrinhos.md. Antes de desenhar um pet, leia docs/arte-pets.md e compare com examples/afinidades/pacote-idle.png.

O formato de entrega ao CardLine está em docs/cardline.md e em cardline_spec.py. Ao mudar uma medida, mude os dois e os testes. Cada formulário de pedido usa todos os seus campos. Campo que a geração ignora não entra no formulário.

A estrutura de um cenário novo nasce no Blender (layout.py, blender_scene.py, layouts/). O blender_scene.py roda no Python de runtime/blender, separado do resto, e só fala com a fábrica por arquivos.
