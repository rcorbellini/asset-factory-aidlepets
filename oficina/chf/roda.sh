#!/bin/bash
# roda.sh pedidos.json pasta sementes [chaves]: pinta na fila da placa, com o log ao lado da pasta
cd ~/gerador-cenarios; export PYTHONPATH=$PWD PYTHONWARNINGS=ignore TRANSFORMERS_VERBOSITY=error
./fila.sh g4.py "$1" "$2" "$3" ${4:+"$4"} 2>&1 | tr '\r' '\n' | grep --line-buffered -v "Loading\|transformers\]\|it/s\]\|s/it\]" >> "$2.log"
echo "fim $(date +%H:%M:%S)" >> "$2.log"
