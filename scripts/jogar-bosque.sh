#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
exec uv run --frozen asset-factory play examples/bosque
