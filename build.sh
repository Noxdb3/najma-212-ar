#!/bin/sh
# Draw the UFO sources, then build every font. Needs: pip install -r requirements.txt
set -e
cd "$(dirname "$0")"
python3 sources/drawing/build.py
gftools builder sources/config.yaml
python3 - <<'CHECK'
# the font builder drops a glyph's weights without a word when the masters do not match
import ufoLib2
from fontTools.ttLib import TTFont
v=TTFont('fonts/variable/Najma212[wght].ttf')['gvar'].variations
a,b=(ufoLib2.Font.open(f'sources/Najma212-{s}.ufo') for s in('Light','Bold'))
xy=lambda g:[[(p.x,p.y) for p in c] for c in g]
flat=[n for n in a.keys() if xy(a[n])!=xy(b[n]) and not v.get(n)]
if flat:raise SystemExit(f'No weight variation in: {flat}')
print('All weights present')
CHECK
