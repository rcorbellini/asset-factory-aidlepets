#!/bin/bash
# espera.sh PID arquivo pasta sementes [chaves]: quando a rodada de agora acaba, começa a próxima
cd ~/gerador-cenarios; while kill -0 $1 2>/dev/null; do sleep 3; done; HF_HOME=$PWD/hf HF_HUB_OFFLINE=1 v/bin/python g3.py "${@:2}" > log8.txt 2>&1
