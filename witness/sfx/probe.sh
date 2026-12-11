#!/bin/bash
# List Sonniss GDC bundle download links (royalty-free, commercial use, no attribution; raw files must NOT be redistributed -> kept in Actions cache only)
set -x
mkdir -p previews/witness/sfx
curl -sL -A "Mozilla/5.0" https://gdc.sonniss.com/ -o /tmp/gdc.html; ls -la /tmp/gdc.html
grep -oiE 'href="[^"]+"' /tmp/gdc.html | sed 's/href=//I; s/"//g' | sort -u > previews/witness/sfx/links.txt
grep -iE 'torrent|zip|download|cdn|\.7z|part' previews/witness/sfx/links.txt | head -80
head -c 3000 /tmp/gdc.html | sed 's/<[^>]*>/ /g' | tr -s ' \n' | head -c 1500 > previews/witness/sfx/page.txt
