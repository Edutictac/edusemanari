#!/usr/bin/env bash
set -euo pipefail

# Redacta el borrador con Claude en una carpeta aislada. No publica ni avisa a los grupos.
project_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$project_dir"

exec "$project_dir/.venv/bin/python" -m semanario.redaccion \
  --config "$project_dir/config.json" "$@"
