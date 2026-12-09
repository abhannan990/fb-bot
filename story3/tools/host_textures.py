"""Make the channel host's skin/eye textures from the CC-BY 'Free Cartoon Game Man' model (Canino3d, Sketchfab):
wheat-tan skin, full dark beard + moustache (from the painted stubble), dark-brown eyes.
python story3/tools/host_textures.py story3/assets/sketchfab/man_game.glb story3/assets/host
"""
import io, json, struct, sys
import numpy as np
from PIL import Image, ImageFilter

SKIN_SCALE = np.array([0.80, 0.86, 0.92])        # model skin ~ (240,154,124) -> photo-like tan ~ (192,132,114)
BEARD = np.array([26, 20, 18], float)
IRIS = np.array([70, 42, 26], float)


def images_by_material(path):
    b = open(path, 'rb').read()
    n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); binc = b[20 + n + 8:]
    out = {}
    for m in j['materials']:
        t = m.get('pbrMetallicRoughness', {}).get('baseColorTexture')
        if t is None: continue
        im = j['images'][j['textures'][t['index']]['source']]; bv = j['bufferViews'][im['bufferView']]
        o = bv.get('byteOffset', 0); out[m['name']] = Image.open(io.BytesIO(binc[o:o + bv['byteLength']])).convert('RGB')
    return out


def skin(img):
    a = np.asarray(img).astype(float)
    return a * SKIN_SCALE


def head(img):
    a = np.asarray(img).astype(float); lum = a.mean(2)
    H, W = lum.shape
    ref = np.asarray(Image.fromarray(lum.astype(np.uint8)).filter(ImageFilter.GaussianBlur(25))).astype(float)
    dark = np.clip((ref - lum - 6) / 30, 0, 1)                     # painted stubble / brows / scalp
    m = Image.fromarray((dark * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(4))
    mask = np.clip(np.asarray(m).astype(float) / 255 * 1.35, 0, 1) ** 1.2
    # keep lips and eyes out of the beard: beard only in the lower-face block of the UV (texture is upside-down)
    yy, xx = np.mgrid[0:H, 0:W] / [H, W][0]
    region = ((yy > 0.28) & (yy < 0.66)).astype(float)
    region = np.asarray(Image.fromarray((region * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(20))).astype(float) / 255
    hair_zone = np.asarray(Image.fromarray(((yy > 0.66) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(20))).astype(float) / 255
    k = np.clip(mask * np.maximum(region, hair_zone), 0, 1)[..., None]
    noise = np.random.default_rng(3).normal(0, 6, a.shape)
    return np.clip(skin(img) * (1 - k) + (BEARD + noise) * k, 0, 255)


def eye(img):
    a = np.asarray(img).astype(float); sclera = np.median(a.reshape(-1, 3), 0)
    d = np.abs(a - sclera).sum(2); lum = a.mean(2)[..., None]
    k = np.clip((d - 40) / 40, 0, 1)[..., None]
    brown = IRIS * (0.55 + lum / 160)
    return np.clip(a * (1 - k) + np.minimum(brown, a + 40) * k, 0, 255)


if __name__ == '__main__':
    src, out = sys.argv[1], sys.argv[2]
    ims = images_by_material(src)
    Image.fromarray(head(ims['Std_Skin_Head']).astype(np.uint8)).save(f'{out}/skin_head.jpg', quality=92)
    for n in ['Body', 'Arm', 'Leg']:
        Image.fromarray(np.clip(skin(ims[f'Std_Skin_{n}']), 0, 255).astype(np.uint8)).save(f'{out}/skin_{n.lower()}.jpg', quality=90)
    for s in 'LR':
        Image.fromarray(eye(ims[f'Std_Eye_{s}']).astype(np.uint8)).save(f'{out}/eye_{s}.png')
    open(f'{out}/CREDITS.txt', 'w').write('Textures adapted from "Free Cartoon Game Man Character (Rigged)" by Canino3d, '
                                          'https://sketchfab.com/3d-models/a69c8962f4a14ea89bf623d716a81411, CC BY 4.0. '
                                          'Changes: skin tone, beard, eye colour.\n')
