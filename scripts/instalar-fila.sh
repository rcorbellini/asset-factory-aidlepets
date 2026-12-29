#!/usr/bin/env bash
# Liga a fila de pedidos neste PC: um temporizador que olha as issues. O GitHub não ganha terminal nenhum aqui.
set -euo pipefail
cd "$(dirname "$0")/.."
test -x .venv/bin/python || { echo "Rode uv sync antes."; exit 1; }
test -x oficina/v/bin/python || { echo "Rode scripts/instalar-pintor.sh antes."; exit 1; }
test "$(gh api user --jq .id)" = 151217 || { echo "Entre no gh com a conta do dono."; exit 1; }
dir="$HOME/.config/systemd/user"
mkdir -p "$dir"
cat >"$dir/asset-factory.service" <<UNIT
[Unit]
Description=Asset Factory - pintar um pedido do GitHub
[Service]
Type=oneshot
WorkingDirectory=$PWD
ExecStart="$PWD/.venv/bin/python" "$PWD/pedidos.py"
Environment=PYTHONUNBUFFERED=1
NoNewPrivileges=true
UMask=0077
TimeoutStartSec=3h
TimeoutStopSec=25s
Nice=10
UNIT
cat >"$dir/asset-factory.timer" <<'UNIT'
[Unit]
Description=Asset Factory - conferir a fila de issues
[Timer]
OnStartupSec=15s
OnUnitInactiveSec=45s
AccuracySec=5s
[Install]
WantedBy=timers.target
UNIT
systemctl --user daemon-reload
systemctl --user enable asset-factory.timer
systemctl --user restart asset-factory.timer
echo "A fila está ligada."
