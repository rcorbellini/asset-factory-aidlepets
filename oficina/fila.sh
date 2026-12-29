#!/bin/bash
# fila.sh: um pedido de cada vez na placa
cd ~/gerador-cenarios; exec 9>fila.lock; flock 9
HF_HOME=$PWD/hf HF_HUB_OFFLINE=1 v/bin/python "$@"
