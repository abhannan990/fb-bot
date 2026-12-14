"""Image-to-video through public Hugging Face ZeroGPU Spaces (free GPU time, open models: Wan 2.2 I2V, Apache-2.0).
python witness/ai/hf_run.py witness/ai/hf.txt OUTDIR ; hf.txt lines: image | seconds | prompt"""
import sys, os, shutil, time, json
from gradio_client import Client, handle_file
SPACES = ['zerogpu-aoti/wan2-2-fp8da-aoti-faster', 'r3gm/wan2-2-fp8da-aoti-preview']
NEG = ('plastic skin, deformed face, extra fingers, blurry, low quality, text, watermark, '
       'static, frozen, morphing')
lst, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True); log = []
for line in open(lst):
    if not line.strip() or line.startswith('#'): continue
    img, sec, prompt = [x.strip() for x in line.split('|', 2)]
    name = os.path.splitext(os.path.basename(img))[0]; ok = False
    for sp in SPACES:
        t = time.time()
        try:
            c = Client(sp)
            kw = dict(last_image=None) if sp.startswith('r3gm/') else {}     # r3gm's Space also takes an (optional) last frame
            r = c.predict(input_image=handle_file(img), prompt=prompt, steps=6, negative_prompt=NEG, duration_seconds=float(sec),
                          guidance_scale=1, guidance_scale_2=1, seed=42, randomize_seed=False, api_name='/generate_video', **kw)
            v = r[0]['video'] if isinstance(r[0], dict) else r[0]
            shutil.copy(v, os.path.join(out, name + '.mp4')); ok = True
            log.append(dict(name=name, space=sp, s=round(time.time() - t, 1))); print('ok', name, sp, round(time.time() - t, 1), 's', flush=True)
            break
        except Exception as e:
            log.append(dict(name=name, space=sp, err=str(e)[:300])); print('fail', name, sp, str(e)[:300], flush=True)
json.dump(log, open(os.path.join(out, 'log.json'), 'w'), indent=1)
json.dump(log, open(os.path.join(out, 'log-' + os.path.splitext(os.path.basename(lst))[0] + '.json'), 'w'), indent=1)
