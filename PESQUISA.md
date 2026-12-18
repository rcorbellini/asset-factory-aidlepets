# Escolha do fluxo local

Pesquisa e ensaio em Ubuntu, RTX 3060 Ti de 8 GiB e 32 GB de RAM. Tamanhos dos arquivos não representam o pico de VRAM. Só o fluxo escolhido foi medido.

| Opção | Licença declarada e compatibilidade | Decisão |
|---|---|---|
| [ComfyUI](https://github.com/Comfy-Org/ComfyUI/tree/a9d0f809a72b3987c2eb14592d2d8911493578fa) | GPL-3.0, processo separado por HTTP, gerenciamento de memória e offload | Fixar a revisão e usar nós nativos, modo offline, reserva de 1,5 GB e um candidato por vez |
| [SD 1.5 FP16](https://huggingface.co/Comfy-Org/stable-diffusion-1.5) e [SedatAl Pixel Art](https://huggingface.co/SedatAl/pixel-art-LoRa) | Ambos CreativeML OpenRAIL-M. Pesos de 2,13 GB e 3,23 MB, mesma família SD 1.5 | Escolhidos. O conversor troca nomes Diffusers por Kohya sem treinar ou alterar os tensores. O log confirmou 128 adaptações |
| [All-In-One Pixel Model](https://huggingface.co/PublicPrompts/All-In-One-Pixel-Model) | CreativeML OpenRAIL-M. DreamBooth com gatilhos pixelsprite e 16bitscene | Alternativa para sprites e cenários. Sem checkpoint único safetensors na raiz consultada. Exigiria outro empacotamento e o autor aponta a necessidade de corrigir a grade |
| [SDXL Base](https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0) e [nerijs Pixel Art XL](https://huggingface.co/nerijs/pixel-art-xl) | OpenRAIL++ para a base e CreativeML OpenRAIL-M declarada pela LoRA. 6,94 GB e 171 MB. Incompatível com a base 1.5 | Possível com descarregamento para RAM. Menor folga para ativações em 8 GiB, sem medição local |
| [ComfyUI Pixel Snapper](https://github.com/comfyrob/comfyui-pixel-snapper) | [MIT](https://github.com/comfyrob/comfyui-pixel-snapper/blob/main/LICENSE), NumPy, API V3, sem pesos adicionais | Útil quando a grade precisa ser inferida. Para dimensões conhecidas, usar células fixas e paleta independente no pós-processamento |
| [Sprite Fusion Pixel Snapper](https://github.com/Hugo-Dz/spritefusion-pixel-snapper) | MIT, referência do port para ComfyUI | A detecção adaptativa pode alterar as dimensões entre candidatos. Nenhum código do projeto foi incorporado |

As licenças de pesos têm restrições de uso. Consulte os termos de cada modelo antes de redistribuir pesos ou derivados. O instalador baixa as revisões indicadas em scripts/models.sh e verifica SHA-256. Nem os modelos nem as referências são distribuídos no repositório.

## Ensaio local

ComfyUI 0.49.0 e PyTorch 2.9.1+cu128. O nvidia-smi amostrou a memória total da placa a cada 150 a 200 ms. O maior valor observado foi 3.349 MiB, incluindo a área de trabalho. Essa amostragem pode perder picos breves.

- Praça, 432 × 528 para 48 × 58, seeds 104–106. A 106 preservou melhor os detalhes da copa. A 105 formou manchas claras maiores. Todas usam a mesma máscara da árvore.
- Trilha, 768 × 288 para 256 × 96, seeds 88–90. Com denoise 0,54 a seed 88 perdeu as juntas das pedras. Com 0,43 as três mantiveram o caminho legível. O perfil usa um recorte contínuo do atlas de chão.
- A API gerou as árvores e a CLI repetiu o lote. A CLI gerou a trilha e a API repetiu após reiniciar o ComfyUI. A comparação binária de cada par de pastas só apontou diferença no manifesto, que registra novos IDs de trabalho.
