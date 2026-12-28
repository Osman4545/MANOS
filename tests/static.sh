#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
for f in scripts/*.sh tests/*.sh config/*.sh themes/rootfs/usr/share/manos/*.sh; do bash -n "$f"; echo "OK $f"; done
python3 -c 'import ast,pathlib;[ast.parse(p.read_text()) for p in pathlib.Path("applications").glob("*.py")]' && echo "OK python"
python3 -c 'import xml.dom.minidom as m;[m.parse(f) for f in ("branding/logo.svg","wallpapers/manos.svg")]' && echo "OK svg"
python3 tests/test_sysinfo.py
python3 tests/test_assets.py
