#!/usr/bin/env bash
set -euo pipefail

# Prepara el borrador semanal (exportación privada y vista previa en la tailnet).
project_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

exec "$project_dir/.venv/bin/python" -m semanario.draft \
  --config "$project_dir/config.json" "$@"
