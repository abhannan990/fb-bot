"""Voice samples with Kokoro-82M (Apache 2.0): python tools/voices/make.py out_dir"""
import sys, os, subprocess
import numpy as np, soundfile as sf
from kokoro import KPipeline
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
text = open(os.path.join(os.path.dirname(__file__), 'sample.txt')).read().strip()
paras = [p.strip() for p in text.split('\n\n') if p.strip()]
VOICES = [('a', 'am_michael', 'US male'), ('a', 'am_fenrir', 'US male 2'), ('a', 'af_heart', 'US female'),
          ('b', 'bm_george', 'UK male'), ('b', 'bm_fable', 'UK male 2'), ('b', 'bf_emma', 'UK female')]
pipes = {}
for lang, v, label in VOICES:
    p = pipes.setdefault(lang, KPipeline(lang_code=lang, repo_id='hexgrad/Kokoro-82M'))
    chunks = []
    for para in paras:
        for _, _, audio in p(para, voice=v, speed=0.95):
            chunks.append(audio.numpy() if hasattr(audio, 'numpy') else np.asarray(audio))
        chunks.append(np.zeros(int(24000 * 0.45), dtype=np.float32))     # breath between ideas
    wav = os.path.join(out, f'{v}.wav'); sf.write(wav, np.concatenate(chunks), 24000)
    mp3 = os.path.join(out, f'{label.replace(" ", "-").lower()}_{v}.mp3')
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', wav, '-af', 'loudnorm=I=-16:TP=-1.5', '-b:a', '160k', mp3], check=True)
    os.remove(wav); print('made', mp3, flush=True)
