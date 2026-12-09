#!/usr/bin/env bash
set -Eeuo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
gh auth status
python3 scripts/revisar_repositorios.py
