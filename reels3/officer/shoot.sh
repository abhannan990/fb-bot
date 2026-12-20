#!/bin/bash
# render every pass of the officer portrait to /tmp/off/pass/<pass>.png (1080x1920)
mkdir -p /tmp/off/pass
for P in ${@:-beauty albedo normal depth mask toon clay thermal xray}; do
  Q="&pass=$P" DPR=1.5 ANIM_BROWSER=chrome GL=swiftshader node render.mjs stills 1 /tmp/off/tmp_$P 2>&1 | grep -v "GL Driver\|PropertyBinding" | tail -3
  mv /tmp/off/tmp_$P/t_1.00.png /tmp/off/pass/$P.png
done
