#!/bin/bash
# espera a placa ficar livre (menos de 1500 MiB usados)
while [ "$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits)" -gt 1500 ]; do sleep 5; done
