#!/bin/bash
# Full site build (17 Dec 2026). Service pages in the light design are rendered from their old-design sources in
# _held/src. Edit a service page in _held/src/<slug>.html, never the rendered page at the root.
# 1 put the sources back at the root so every builder and the translations work on them as before
# 2 run the builders  3 save the sources again  4 render the light pages over them  5 audit
set -e
cd "$(dirname "$0")"
for f in _held/src/*.html; do cp "$f" "./$(basename "$f")"; done
python3 build_lp.py >/dev/null
python3 build_prices.py >/dev/null
python3 build_llms.py >/dev/null
python3 build_i18n.py >/dev/null
for f in _held/src/*.html; do cp "./$(basename "$f")" "$f"; done
mkdir -p _held/lp && cp a/*.html _held/lp/   # ad landing pages as built, the source for their light versions
python3 make_light.py
python3 audit.py >/tmp/audit.txt 2>&1 && echo audit=0 || { echo audit=FAIL; sed -n 5,40p /tmp/audit.txt; exit 1; }
