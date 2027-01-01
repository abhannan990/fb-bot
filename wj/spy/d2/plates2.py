"""Every scene of the film WITHOUT people, for the drawn cast. python plates2.py OUT PART N [scale spp step shots]
people shots -> S_pFFFF.jpg (room), S_zFFFF.png (distance, mm/2, 16 bit), S.json (where the people stood); object shots (ALL) -> S_FFFF.jpg, every frame"""
import sys, os, json; H2 = os.path.dirname(os.path.abspath(__file__)); H1 = os.path.dirname(H2); sys.path.insert(0, H1); ARG = sys.argv[1:]; sys.argv = ['x']
import shots as s1, sets2 as s2, shots2 as s3, house as hs, comp, cv2, numpy as np; from shots2 import *; from bpy_extras.object_utils import world_to_camera_view as wc
HID, PPL = [], []; MOD = (s1, s2, s3)
def wrap(name, keep=None, only=None, mods=MOD):
    for m in mods:
        f = m.__dict__.get(name)
        if f is None: continue
        def g(*a, _f=f, **k):
            b = set(w.S.objects); r = _f(*a, **k); n = [o for o in w.S.objects if o not in b]
            if only is None or CURS[0] in only: HID.extend(n)
            if keep: PPL.append((a[1] if name == 'who' else a[0], r))
            return r
        m.__dict__[name] = g
CURS = ['']; W0 = s1.who; wrap('who', keep=1); wrap('toon', only={'P1','S0'}, mods=(s1, s3)); wrap('lie', only={'S4', 'S6'}, mods=(s1,)); wrap('card', only={'S10', 'S11', 'S12', 'G15'}); wrap('rag', mods=(s3,)); wrap('phone', only={'F4'}, mods=(s3,)); wrap('put', only={'E1', 'G7'}, mods=(s3,))
PEOPLE = {s: [.5] for s in 'S1 S1b S2 S4 S10 S11 S12 C1 C3 C4 C6 D2 D3 D5 D8 E1 E2 E3 E4 E6 E11 E12 F2 F3 F4 F6 G2 G3 G4 G5 G6 G7 G11 G12 G13 G14 G15 G16 G17 G19 G20 G21 H1 H4 H6 H7 H8 P1'.split()}; PEOPLE.update(S6='all', S7='all', D4='all', G18=[.05, .9]); PEOPLE['C5'] = [.9]
ALL = ['S13', 'E8', 'E10']
LN = json.load(open(f'{HERE}/plan2.json')); CU = LN.pop('cuts'); LEN1 = s1.LEN
def main():
    OUT, PART, N = ARG[0], int(ARG[1]), int(ARG[2]); a = ARG[3:] + ['100', '32', '1', ''][len(ARG[3:]):]; SC, SP, STEP = int(a[0]), int(a[1]), int(a[2]); only = a[3].split(',') if a[3] else list(PEOPLE) + ALL; os.makedirs(OUT, exist_ok=True); F = []
    for s in only:
        n = LN.get(s) or LEN1.get(s) or 60
        if s in ALL: F += [(s, f, 0) for f in range(0, n, STEP)]
        else: F += [(s, f, 1) for f in (range(0, n, STEP * 2) if PEOPLE[s] == 'all' else [int(n * q) for q in PEOPLE[s]])]
    F = [q for i, q in enumerate(F) if i % N == PART] if N > 1 else F; F.sort(key=lambda q: q[0]); cur = None; x = f'/tmp/p2_{os.getpid()}.exr'
    for s, f, ppl in F:
        n = LN.get(s) or LEN1.get(s) or 60; t0 = time.time()
        if s != cur: w.LIB.clear(); CB.clear(); HID.clear(); PPL.clear(); CURS[0] = s; w.S = start(FPS); hs.S = w.S; s2.ZP[0] = None; s2.CUT['t'] = []; mist, lk = (s3.__dict__.get(s) or s1.__dict__[s])(n); passes(); cur = s
        w.S.frame_set(f); [g(f) for g in CB]; bpy.context.view_layer.update(); c = w.S.camera
        if ppl:
            J = []
            for nm_, E in PPL:
                try:
                    G = bpy.data.objects[E['head']]; hb = [G.matrix_world @ V(q) for q in G.bound_box]; h = sum(hb, V()) / 8; A = bpy.data.objects[E['arm']]; B = lambda k: A.matrix_world @ A.pose.bones[k].head; P = {k: [round(v, 4) for v in wc(w.S, c, p)] for k, p in dict(head=h, top=V((h.x, h.y, max(q.z for q in hb))), hips=B('Hips'), foot=B('LeftFoot'), lhand=B('LeftHand'), rhand=B('RightHand')).items()}; J.append(dict(who=nm_, **P))
                except Exception as e: J.append(dict(who=str(nm_), err=str(e)))
            json.dump(J, open(f'{OUT}/{s}_{f:04d}.json', 'w'))
            for o in w.S.objects:
                if o in HID or o.get('drop') or (s == 'S2' and o.name.split('.')[0] in ('jacket', 'hd')): o.hide_render = True
        render(x, SC, SP, mist, threads=int(os.environ.get('THREADS', 0))); im = comp.look(x, lk, EX2.get(s, s1.EX.get(s, 1)), seed=f)
        cv2.imwrite(f'{OUT}/{s}_{"p" if ppl else ""}{f:04d}.jpg', im, [1, 95])
        if ppl: O = comp.rd(x); Z = O.get('Depth.Z', O.get('Depth.V', O.get('Z.Z'))); cv2.imwrite(f'{OUT}/{s}_z{f:04d}.png', np.clip(Z * 500, 0, 65535).astype(np.uint16))
        print('FRAME', s, f, round(time.time() - t0, 1), flush=True)
main()
