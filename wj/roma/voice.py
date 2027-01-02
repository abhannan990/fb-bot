"""Voices of the Roman story's people: Qwen3-TTS VoiceDesign (Apache 2.0). python voice.py KIND SEED OUT"""
import json, sys
from pathlib import Path
import librosa, numpy as np, soundfile as sf, torch
from faster_whisper import WhisperModel
from qwen_tts import Qwen3TTSModel
LINES = {
 'L': ["Is this a leaf?", "Take it. Pay me when you are rich.", "This buys two hundred loaves! I have no change!", "Sell the house. Hide the gold. Rich men do not get old here.", "Quick! Into the flour!", "My new statue. It was cheap."],
 'S': ["My dear friend! I have always loved you!", "I have never met this man."],
 'E': ["You are the rich one. Funny. I need money, and you have it.", "No hurry, my friend. Tomorrow is fine."],
 'G': ["What is that?", "It is ugly."]}
HOW = {
 'L': "A clever young woman of about twenty-two who sells bread. Warm, quick and dry, with a small smile in her voice, natural everyday speech, light British accent. Not a narrator.",
 'S': "A fat, rich Roman politician of about fifty-five, pompous and fake-friendly, plummy British accent, theatrical.",
 'E': "A spoiled, dangerous Roman emperor of about twenty-seven. Soft, sweet, slow voice, amused and quietly menacing, British accent. Every word is calm.",
 'G': "A tired Roman soldier of about forty, deep rough voice, bored and deadpan, short words, British accent."}
k, seed, out = sys.argv[1], int(sys.argv[2]), Path(sys.argv[3]); out.mkdir(parents=True, exist_ok=True)
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.float32); torch.manual_seed(seed)
# one take with all lines, so it is one and the same person
w, sr = m.generate_voice_design(text=" ... ".join(LINES[k]), language="English", instruct=HOW[k]); w = np.asarray(w[0], np.float32); sf.write(out / f'{k}_{seed}.flac', w, sr)
a = librosa.resample(w, orig_sr=sr, target_sr=16000); seg, _ = WhisperModel('small.en', device='cpu', compute_type='int8').transcribe(a, word_timestamps=True)
W = [dict(w=q.word.strip(), s=round(q.start, 2), e=round(q.end, 2)) for s in seg for q in s.words]; f0 = librosa.yin(a, fmin=60, fmax=400, sr=16000); json.dump(dict(words=W, f0=float(np.median(f0)), dur=len(w) / sr), open(out / f'{k}_{seed}.json', 'w'), indent=0); print(k, seed, round(len(w) / sr, 1), 's', round(float(np.median(f0))), 'Hz:', ' '.join(q['w'] for q in W))
