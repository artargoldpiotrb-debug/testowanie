#!/bin/bash
# ============================================================
#  run.sh — uruchamia scraping i generuje cennik
#  Użycie:
#    bash run.sh                  # wszystkie mennice
#    bash run.sh --mint TAVEX     # tylko jedna mennica
#    bash run.sh --test           # tryb testowy
# ============================================================

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON="$SCRIPT_DIR/.venv/bin/python"

if [ ! -f "$PYTHON" ]; then
    echo "✗ Nie znaleziono środowiska .venv"
    echo "  Uruchom najpierw: bash install.sh"
    exit 1
fi

cd "$SCRIPT_DIR"
"$PYTHON" main.py --output "$SCRIPT_DIR/output" "$@"
