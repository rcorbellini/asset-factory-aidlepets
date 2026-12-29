#!/bin/bash
# roda.sh lugares/vulcao.py [args]: roda um arquivo com o ambiente do gerador
cd ~/gerador-cenarios; export PYTHONPATH=$PWD HF_HOME=$PWD/hf HF_HUB_OFFLINE=1 PYTHONWARNINGS=ignore TRANSFORMERS_VERBOSITY=error
v/bin/python "$@" 2>&1 | grep -v "Loading\|transformers\]"
