"""Emotional narration with Chatterbox TTS (MIT licence, runs on CPU). python vb/voice_cb.py script.json OUTDIR [ref.wav|-] exaggeration cfg"""
import sys, json, os, torch, torchaudio
from chatterbox.tts import ChatterboxTTS
scr, out, ref, ex, cfg = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5])
os.makedirs(out, exist_ok=True); torch.manual_seed(7)
m = ChatterboxTTS.from_pretrained(device="cpu")
for i, (ch, text) in enumerate(json.load(open(scr))):
    kw = dict(exaggeration=ex, cfg_weight=cfg)
    if ref != "-": kw["audio_prompt_path"] = ref
    w = m.generate(text, **kw); torchaudio.save(f"{out}/l{i}.wav", w, m.sr); print(i, w.shape[-1] / m.sr, flush=True)
