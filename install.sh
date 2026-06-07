#!/bin/bash
# ============================================================
#  INSTALACJA — Cennik Złota
#  Uruchom raz: bash install.sh
# ============================================================

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
echo ""
echo "=================================================="
echo "  CENNIK ZŁOTA — Instalacja"
echo "  Katalog projektu: $SCRIPT_DIR"
echo "=================================================="
echo ""

# ── 1. Sprawdź Python ────────────────────────────────────
echo "▶ Sprawdzanie Python..."
if ! command -v python3 &>/dev/null; then
    echo "✗ Python3 nie znaleziony. Zainstaluj z https://python.org"
    exit 1
fi
PYTHON=$(command -v python3)
echo "✓ Python: $($PYTHON --version)"

# ── 2. Wirtualne środowisko ───────────────────────────────
echo ""
echo "▶ Tworzenie środowiska wirtualnego (.venv)..."
if [ ! -d "$SCRIPT_DIR/.venv" ]; then
    $PYTHON -m venv "$SCRIPT_DIR/.venv"
    echo "✓ Środowisko utworzone"
else
    echo "✓ Środowisko już istnieje"
fi

VENV_PYTHON="$SCRIPT_DIR/.venv/bin/python"
VENV_PIP="$SCRIPT_DIR/.venv/bin/pip"

# ── 3. Zależności Python ──────────────────────────────────
echo ""
echo "▶ Instalacja zależności Python..."
$VENV_PIP install --upgrade pip -q
$VENV_PIP install \
    playwright \
    openpyxl \
    requests \
    -q
echo "✓ Zainstalowano: playwright, openpyxl, requests"

# ── 4. Playwright browsers ───────────────────────────────
echo ""
echo "▶ Instalacja przeglądarki Chromium (Playwright)..."
"$SCRIPT_DIR/.venv/bin/playwright" install chromium
echo "✓ Chromium zainstalowany"

# ── 5. Katalog wyjściowy ──────────────────────────────────
echo ""
mkdir -p "$SCRIPT_DIR/output"
mkdir -p "$SCRIPT_DIR/logs"
echo "✓ Katalogi output/ i logs/ gotowe"

# ── 6. Uprawnienia ────────────────────────────────────────
chmod +x "$SCRIPT_DIR/main.py"
chmod +x "$SCRIPT_DIR/run.sh"

# ── 7. Konfiguracja launchd (scheduler Mac) ───────────────
echo ""
echo "▶ Konfiguracja automatycznego uruchamiania o 8:50..."

PLIST_NAME="pl.cennikzlota.daily"
PLIST_PATH="$HOME/Library/LaunchAgents/${PLIST_NAME}.plist"

cat > "$PLIST_PATH" << EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN"
  "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>${PLIST_NAME}</string>

    <key>ProgramArguments</key>
    <array>
        <string>${SCRIPT_DIR}/.venv/bin/python</string>
        <string>${SCRIPT_DIR}/main.py</string>
        <string>--output</string>
        <string>${SCRIPT_DIR}/output</string>
    </array>

    <key>WorkingDirectory</key>
    <string>${SCRIPT_DIR}</string>

    <key>StartCalendarInterval</key>
    <dict>
        <key>Hour</key>
        <integer>8</integer>
        <key>Minute</key>
        <integer>50</integer>
    </dict>

    <key>StandardOutPath</key>
    <string>${SCRIPT_DIR}/logs/launchd_stdout.log</string>

    <key>StandardErrorPath</key>
    <string>${SCRIPT_DIR}/logs/launchd_stderr.log</string>

    <key>EnvironmentVariables</key>
    <dict>
        <key>PATH</key>
        <string>/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin:${SCRIPT_DIR}/.venv/bin</string>
    </dict>

    <key>RunAtLoad</key>
    <false/>
</dict>
</plist>
EOF

# Załaduj do launchd
launchctl unload "$PLIST_PATH" 2>/dev/null || true
launchctl load "$PLIST_PATH"
echo "✓ Scheduler załadowany — uruchomienie codziennie o 08:50"

# ── 8. Test kursu spot ────────────────────────────────────
echo ""
echo "▶ Test połączenia z kursem spot złota..."
"$VENV_PYTHON" -c "
import sys
sys.path.insert(0, '${SCRIPT_DIR}')
from spot import get_spot_pln_per_oz
spot = get_spot_pln_per_oz()
print(f'✓ Kurs spot: {spot[\"price_pln_oz\"]:,.2f} PLN/oz ({spot[\"source\"]})')
"

# ── Podsumowanie ──────────────────────────────────────────
echo ""
echo "=================================================="
echo "  ✅ INSTALACJA ZAKOŃCZONA POMYŚLNIE"
echo ""
echo "  Uruchomienie ręczne:"
echo "    bash run.sh"
echo ""
echo "  Test jednej mennicy:"
echo "    bash run.sh --mint TAVEX"
echo ""
echo "  Scheduler: codziennie o 08:50"
echo "  Wyniki: $SCRIPT_DIR/output/"
echo "=================================================="
echo ""
