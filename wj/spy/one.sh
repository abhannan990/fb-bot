# one.sh SHOT FRAC : one full HD still into /tmp/f
python3 - $1 $2 <<'P' 2>&1 | grep -E "Error|line "
import sys,os; s,q=sys.argv[1],float(sys.argv[2]); sys.path.insert(0,'.'); sys.argv=['shots.py']
import shots as h, comp, cv2, bpy
h.w.S=h.start(h.FPS); h.hs.S=h.w.S; n=h.LEN[s]; m,l=getattr(h,s)(n); h.passes(); f=int(n*q); h.w.S.frame_set(f); [g(f) for g in h.CB]; bpy.context.view_layer.update(); os.makedirs('/tmp/f',exist_ok=True)
h.render(f'/tmp/f{s}.exr',100,8,m,threads=2); cv2.imwrite(f'/tmp/f/{s}.jpg',comp.look(f'/tmp/f{s}.exr',l,h.EX.get(s,1),seed=f))
P
