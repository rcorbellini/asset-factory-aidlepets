# Breu

Golem adulto de Sombra com Brasa. Os dois chifres de ametista, os punhos de pedra e os pés se movem em torno do tronco. O veio do ombro e o núcleo de Brasa são parte da pintura.

[Ver os movimentos](../../examples/breu/movimentos.gif) · [Sequência completa](../../examples/breu/preview.gif)

No formulário Personagem, escolha **Redesenhar como Breu**, nome `breu`, Adulto, Golem e Sombra. Anexe [o sprite original](referencia.png). A imagem determina a paleta e a seed. A anatomia vem da [prancha de sete peças](partes.png), criada com ImageGen a partir desse sprite. O perfil `profiles/breu.yaml` orienta o ComfyUI local. A animação usa a grade de 48 px.

Para repetir a partir da raiz da fábrica, com os modelos instalados, rode

```sh
uv run asset-character art/breu/referencia.png --name breu --body golem --element sombra --stage adulto --rig breu
```

Pela API, use `POST /characters?name=breu&body=golem&element=sombra&stage=adulto&rig=breu` com o PNG no corpo. O pacote guarda a seed, o workflow, as versões e os hashes. No AIdlePets, preserve o emblema lendário de Sombra ao importar e mantenha as cinco variações de afinidade. A forma pura de Sombra usa luz violeta.
