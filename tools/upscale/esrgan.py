"""Real-ESRGAN x4plus (BSD-3) video upscaler on CPU/GPU via spandrel. usage: python esrgan.py in.mp4 out.mp4 [height=1920] [weights=x4.pth]
AI clips from free Spaces come out ~352x640; this makes them 1080x1920-ready (then ffmpeg lanczos to the exact size)."""
# Tested 15 Dec on the Animate swap: sharper edges but waxy skin (loses texture), ~30 s/frame on CPU. Not worth it; prefer native resolution from the generator.
import sys, os, subprocess, tempfile, glob
import torch, numpy as np
from PIL import Image
from spandrel import ModelLoader
src, dst = sys.argv[1], sys.argv[2]; H = int(sys.argv[3]) if len(sys.argv) > 3 else 1920
w = sys.argv[4] if len(sys.argv) > 4 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'x4.pth')
m = ModelLoader().load_from_file(w).eval(); dev = 'cuda' if torch.cuda.is_available() else 'cpu'; m.to(dev); torch.set_num_threads(os.cpu_count())
td = tempfile.mkdtemp(); fps = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=r_frame_rate', '-of', 'csv=p=0', src]).decode().strip()
subprocess.check_call(['ffmpeg', '-v', 'error', '-i', src, f'{td}/i_%05d.png'])
for f in sorted(glob.glob(f'{td}/i_*.png')):
    x = torch.from_numpy(np.asarray(Image.open(f).convert('RGB'))).permute(2, 0, 1)[None].float().div(255).to(dev)
    with torch.no_grad(): y = m(x).clamp(0, 1)
    Image.fromarray((y[0].permute(1, 2, 0).cpu().numpy() * 255).round().astype('uint8')).save(f.replace('/i_', '/o_')); print('.', end='', flush=True)
subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-framerate', fps, '-i', f'{td}/o_%05d.png', '-vf', f'scale=-2:{H}:flags=lanczos', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', dst])
print('\nok', dst)
