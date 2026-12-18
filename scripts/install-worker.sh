#!/usr/bin/env bash
# Instala a fila local sem conceder ao GitHub um terminal na máquina da GPU.
set -euo pipefail
cd "$(dirname "$0")/.."
test -x .venv/bin/python
test -x runtime/venv/bin/python
test "$(gh api user --jq .id)" = 151217
dir="$HOME/.config/systemd/user"
mkdir -p "$dir"
cat >"$dir/asset-factory.service" <<UNIT
[Unit]
Description=Asset Factory - executar um pedido aprovado
[Service]
Type=oneshot
WorkingDirectory=$PWD
ExecStart="$PWD/.venv/bin/python" "$PWD/issue_ops.py"
Environment=PYTHONUNBUFFERED=1
NoNewPrivileges=true
UMask=0077
TimeoutStartSec=45min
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
systemctl --user enable --now asset-factory.timer
