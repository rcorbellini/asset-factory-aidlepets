#!/bin/bash
# monta.sh lugar: monta e importa o pacote no worktree
S=/tmp/claude-1000/s/905935378736/scratchpad; cd ~/aidlepets-bosque
for p in "$@"; do rm -rf $S/pac/$p; uv run -q python scripts/cena_pintada.py $p $S/pac/$p && uv run -q python scripts/import_scene.py $S/pac/$p --place $p && du -k cardline/web/scenes/$p/*.webp; done
