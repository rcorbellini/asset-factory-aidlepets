# Pedir e receber assets pelo GitHub

Abra [Pedir um asset](https://github.com/rcorbellini/asset-factory-aidlepets/issues/new?template=asset.yml), mantenha o início `[Asset]` no título e envie. O formulário, as imagens de referência e os resultados são públicos. Não anexe dados pessoais, material confidencial ou arte que não possa redistribuir.

- **Imagem** gera de um a quatro candidatos com seeds consecutivas. Só com texto usa o grafo text2img-v1. Com referência usa img2img-v1. Cole uma imagem no campo Referência ou use a URL raw deste projeto em art ou examples. Use PNG, JPEG ou WebP estático de até 8 MiB e 12 megapixels. A grade é de 128 × 128, com ampliação de 3× sem interpolação. O alfa de um PNG transparente condiciona a silhueta. Se a borda for uniforme o ZIP também inclui cutout.png com alfa. Confira a silhueta antes de usar. Fundos complexos exigem recorte posterior. Descreva uma peça por pedido, preferencialmente em inglês para o modelo local.
- **Cena modular** refaz Praia ou Bosque com um candidato. O texto opcional orienta o terreno. A composição, as máscaras e os objetos vêm da receita versionada. O ZIP contém bundle, prévia e partes. Uma composição inédita precisa de nova receita.
- **Ator articulado** exporta a receita do caranguejo com um candidato, sem texto ou referência. Perfil e seed não alteram o desenho. Para outro personagem, prepare a arte conforme a skill ator-modular.

A abertura ou reabertura de uma issue do dono dispara o Actions. A etapa na nuvem termina quando adiciona asset-fila. O serviço local procura um pedido a cada 45 segundos, inicia o ComfyUI sob demanda e o fecha se ele mesmo iniciou. Acompanhe asset-gerando e depois asset-pronto ou asset-erro. A entrega aparece em comentário com a prévia e o ZIP de uma release própria. O histórico de rodadas completas fica em runs. Para corrigir um pedido, edite o corpo preservando os títulos, feche e reabra. Faça isso após terminar a execução anterior. Remover a issue não apaga uma release.

## Operação no Ubuntu

O repositório é público. O workflow usa um runner hospedado pelo GitHub sem checkout e só pode escrever em issues. O worker local consome os campos permitidos e só executa a versão já instalada. Ele não registra o computador como runner para workflows arbitrários. Não há acesso de entrada na GPU. O serviço usa a autenticação existente do GitHub CLI do usuário local. Mantenha a conta autorizada para ler e atualizar issues e publicar releases neste repositório.

Após configurar o ambiente da fábrica e autenticar o gh, rode na raiz desta cópia de trabalho.

```bash
bash scripts/install-worker.sh
systemctl --user list-timers asset-factory.timer
journalctl --user -u asset-factory.service -n 30
systemctl --user start asset-factory.service
systemctl --user disable --now asset-factory.timer
```

O último comando interrompe novas coletas. Uma rodada em andamento continua. Se houver queda do PC, a próxima coleta retoma primeiro os pedidos em asset-gerando. Em falha de rede durante a publicação, confira as releases antes de repetir. Para atualizar a instalação local, revise e aplique as mudanças no checkout antes de reiniciar o timer. Não faça pull automático de código de issues ou pull requests. Nenhuma entrega altera o CardLine.
