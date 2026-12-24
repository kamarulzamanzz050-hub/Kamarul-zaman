#!/usr/bin/env bash
# Sekali per sesi baru. Aman dijalankan berulang.
set -e
cd "$(dirname "$0")/.."
python3 -c "import skia, numpy, requests" 2>/dev/null || {
  pip install -q skia-python numpy requests 2>&1 | grep -v -i "root user" || true
  python3 -c "import skia" 2>/dev/null || { (apt-get install -y -qq libegl1 libgl1 libgles2 || { apt-get update -qq; apt-get install -y -qq libegl1 libgl1 libgles2; }) >/dev/null 2>&1; }
}
command -v ffmpeg >/dev/null || { echo "ffmpeg belum terpasang"; exit 1; }
python3 -m unittest tes.tes_mesin 2>&1 | tail -1
echo "Mesin siap. Coba: python3 -m mesin --help"
