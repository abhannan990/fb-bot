"""python3 look.py in.exr out.jpg LOOK : haze by distance, glow, film grade, vignette, grain"""
import sys, numpy as np, cv2, OpenEXR
LOOKS = dict(shop=dict(haze=(.085, .10, .105), amt=.75, ex=1.5, sat=.78, warm=(.97, 1.0, 1.04)), under=dict(haze=(.035, .06, .055), amt=.9, ex=1.5, sat=.8, warm=(.95, 1.03, 1.0)), gloom=dict(haze=(.16, .165, .18), amt=.9, ex=1.35, sat=.75, warm=(1.0, .99, 1.02)),
             dawn=dict(haze=(.47, .52, .56), amt=.97, ex=1.25, sat=.72, warm=(.98, 1.0, 1.03)), grey=dict(haze=(.40, .45, .42), amt=.85, ex=1.2, sat=.74, warm=(.98, 1.01, .99)), night=dict(haze=(.020, .034, .052), amt=.95, ex=1.7, sat=.72, warm=(.9, 1.0, 1.12)),
             city=dict(haze=(1.0, .80, .58), amt=.5, ex=1.15, sat=1.16, warm=(1.04, 1.0, .95)), jungle=dict(haze=(.72, .80, .50), amt=.62, ex=1.15, sat=1.12, warm=(1.0, 1.02, .93)), deep=dict(haze=(.075, .135, .115), amt=.9, ex=1.45, sat=1.0, warm=(.97, 1.02, 1.0)), dusk=dict(haze=(.40, .50, .78), amt=.55, ex=1.15, sat=1.1, warm=(.95, 1.0, 1.1)))
def look(p, name, ex=1.0, seed=0):
    L = LOOKS[name]; P = {q.name(): q.channels for q in OpenEXR.File(p, separate_channels=True).parts}; c = P['ViewLayer.Combined']
    rgb = np.stack([c['ViewLayer.Combined.' + k].pixels for k in 'RGB'], -1); m = list(P['ViewLayer.Mist'].values())[0].pixels
    x = np.nan_to_num(rgb.astype(np.float32)) * L['ex'] * ex; h, w = x.shape[:2]; m = np.clip(np.nan_to_num(m.astype(np.float32)), 0, 1); m = cv2.GaussianBlur(cv2.medianBlur(cv2.medianBlur(m, 5), 5), (0, 0), w / 1600)[..., None]
    a = (1 - np.exp(-2.2 * m)) * L['amt']; x = x * (1 - a) + np.array(L['haze'], np.float32) * a
    g = cv2.GaussianBlur(np.clip(x - .85, 0, 6), (0, 0), w / 60) + .6 * cv2.GaussianBlur(np.clip(x - .85, 0, 6), (0, 0), w / 220); x = x + g * .28
    x = np.clip((x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14), 0, 1) ** (1 / 2.2)       # film curve
    if name in ('dawn', 'grey', 'night', 'shop', 'under', 'gloom'): d = np.maximum(0, x[..., 1] - np.maximum(x[..., 0], x[..., 2])); x[..., 1] -= .55 * d; x[..., 0] += .12 * d; x *= (1 - .5 * d)[..., None]      # no neon leaves
    l = x @ np.array([.3, .59, .11], np.float32); x = l[..., None] + (x - l[..., None]) * L['sat']; x *= np.array(L['warm'], np.float32)
    x = x + (x - cv2.GaussianBlur(x, (0, 0), w / 900)) * (.22 if name in ('dawn', 'grey', 'night', 'shop', 'under', 'gloom') else .45)
    yy, xx = np.mgrid[0:h, 0:w]; x *= (1 - .32 * np.clip((((xx / w - .5) ** 2 + (yy / h - .5) ** 2) * 2 - .2), 0, 1))[..., None]; x += np.random.default_rng(seed).normal(0, .010, (h, w, 1))
    return (np.clip(x, 0, 1)[..., ::-1] * 255).astype(np.uint8)
if __name__ == '__main__': cv2.imwrite(sys.argv[2], look(sys.argv[1], sys.argv[3], float(sys.argv[4]) if len(sys.argv) > 4 else 1), [1, 94])
