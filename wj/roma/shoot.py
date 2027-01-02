"""python shoot.py OUT PART N [scale spp step shots]  -> S_0000.jpg every frame (moving) or S_0000.jpg one picture; S.json marks per frame [x px, y px, px per metre]; S_z.png distance (still shots, 2 mm steps)"""
import sys, os, json, time; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import sets as Q, cv2, numpy as np, OpenEXR; from sets import *; from bpy_extras.object_utils import world_to_camera_view as wc
MOVE = dict(ST1=110, BK4=75, BG1=95, CN1=100, MLT=90, BRZ=90, VL1=110, HL2=110, HL4=120, PL1=120, CTY=110); STILL = 'ST2 BK1 BK2 BK3 CN2 VL2 KIT DIN DIS HL1 HL3 HL5 BKN PL2 PL3 MAP ROM'.split()
def film(x): return np.clip((x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14), 0, 1) ** (1 / 2.2)
def rd(p):
    O = {}
    for q in OpenEXR.File(p, separate_channels=True).parts:
        for k, c in q.channels.items(): O[k.split('.', 1)[-1]] = np.nan_to_num(c.pixels.astype(np.float32))
    return O
def look(O, ex, warm, seed, haze=(.62, .60, .58)):
    x = np.stack([O[f'Combined.{k}'] for k in 'RGB'], -1) * ex; h, w_ = x.shape[:2]; mk = [v for q, v in O.items() if 'Mist' in q][0]; m = np.clip(mk, 0, 1)[..., None]; sky_ = (O.get('Depth.Z', O.get('Depth.V')) > 1e6)[..., None]; L = float(np.median(x)); a = (1 - np.exp(-1.5 * m)) * .32 * (1 - sky_); x = x * (1 - a) + np.array(haze, np.float32) * min(1, L * 2.2) * a
    b = np.clip(x - .9, 0, 5); x = x + .22 * cv2.GaussianBlur(b, (0, 0), w_ / 70) + .15 * cv2.GaussianBlur(b, (0, 0), w_ / 200); x = film(x * .92); l = x @ np.array([.3, .59, .11], np.float32); x = (l[..., None] + (x - l[..., None]) * 1.16) * np.array(warm, np.float32); x = x + (x - cv2.GaussianBlur(x, (0, 0), w_ / 1100)) * .3; x += np.random.default_rng(seed).normal(0, .005, (h, w_, 1)); return (np.clip(x, 0, 1)[..., ::-1] * 255).astype(np.uint8)
def main():
    a = sys.argv[1:]; OUT, PART, N = a[0], int(a[1]), int(a[2]); a = a[3:] + ['100', '24', '1', ''][len(a[3:]):]; SC, SP, STEP = int(a[0]), int(a[1]), int(a[2]); only = a[3].split(',') if a[3] else STILL + list(MOVE); os.makedirs(OUT, exist_ok=True)
    F = [(s, f) for s in only for f in (range(0, MOVE[s], STEP) if s in MOVE else [0])]; F = [q for i, q in enumerate(F) if i % N == PART]; F.sort(key=lambda q: q[0]); cur = None; x = f'/tmp/rm_{os.getpid()}.exr'
    for s, f in F:
        t0 = time.time(); n = MOVE.get(s, 1)
        if s != cur: LIB.clear(); CB.clear(); MK.clear(); w.S = start(30); Q.w.S = w.S; mist, ex, warm = getattr(Q, s)(n); bpy.context.view_layer.use_pass_z = True; cur = s; bpy.context.view_layer.update()
        w.S.frame_set(f); [g(f) for g in CB]; bpy.context.view_layer.update(); c = w.S.camera
        if PART == 0 or N == 1 or s not in MOVE:
            J = {}
            for ff in (range(n) if s in MOVE else [0]):
                [g(ff) for g in CB]; bpy.context.view_layer.update(); J[ff] = {}
                for k, p in MK.items(): u = wc(w.S, c, p); fl = c.data.lens / 36 * 1920; J[ff][k] = [round(u.x * 1920, 1), round((1 - u.y) * 1080, 1), round(fl / max(u.z, 1e-4), 2)]
            json.dump(J, open(f'{OUT}/{s}.json', 'w')); [g(f) for g in CB]; bpy.context.view_layer.update()
        elif f == 0: pass
        render(x, SC, SP, mist); O = rd(x); cv2.imwrite(f'{OUT}/{s}_{f:04d}.jpg', look(O, ex, warm, f), [1, 95])
        if s not in MOVE: Z = O.get('Depth.Z', O.get('Depth.V')); cv2.imwrite(f'{OUT}/{s}_z.png', np.clip(Z * 500, 0, 65535).astype(np.uint16))
        print('FRAME', s, f, round(time.time() - t0, 1), flush=True)
main()
