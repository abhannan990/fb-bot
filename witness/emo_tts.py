"""Expressive lines (fear, shouting) with Chatterbox TTS (Resemble AI, MIT licence), run in its own venv by witness/voice.py.
python witness/emo_tts.py jobs.json ; each job: text, ref (a calm Kokoro clip of that character = the voice to keep),
emo (exaggeration 0.25-1.0), cfg (pace/adherence, lower = faster and wilder), out wav. Nothing leaves the runner."""
import json, sys
import torch, torchaudio
from chatterbox.tts import ChatterboxTTS

jobs = json.load(open(sys.argv[1]))
m = ChatterboxTTS.from_pretrained(device='cuda' if torch.cuda.is_available() else 'cpu')
for j in jobs:
    torch.manual_seed(j.get('seed', 7))
    wav = m.generate(j['text'], audio_prompt_path=j['ref'], exaggeration=j['emo'], cfg_weight=j.get('cfg', 0.3),
                     temperature=j.get('temp', 0.8))
    torchaudio.save(j['out'], wav, m.sr)
    print('emo', j['out'], round(wav.shape[-1] / m.sr, 2), 's', flush=True)
