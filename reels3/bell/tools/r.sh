cd /home/user/fb-bot/reels3/bell
for P in flat normal; do Q="&pass=$P$EXTRA" WIDE=1 DPR=1.5 ANIM_BROWSER=chrome GL=swiftshader timeout 300 node render.mjs stills ${T:-1.0} /tmp/bell/$P 2>&1 | grep -i "error\|still" ; done
for f in /tmp/bell/flat/*.png; do python3 -I /tmp/bell/tools/ink.py $f /tmp/bell/normal/$(basename $f) /tmp/bell/out_$(basename $f); done
