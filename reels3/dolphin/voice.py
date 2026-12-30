"""the dolphins speak: Qwen3-TTS VoiceDesign (Apache 2.0) invents both voices from words. python voice.py KIND SEED OUT_DIR"""
import json, sys
from pathlib import Path

import librosa
import soundfile as sf
import torch
from faster_whisper import WhisperModel
from qwen_tts import Qwen3TTSModel

TEXTS = {
 "echo": "Snapping shrimp, love. That's our alarm clock. ... Half of me was. ... The other half was watching you. ... Every night, Pip. ... Come on. Up we go. ... Breathe.",
 "pip": "Mum? ... Mum! What's that noise? ... Were you asleep? ... Which half? ... All night? ... Every single night?",
}
DESIGN = {
 "echo": "A warm mother in her late thirties with a soft, low, slightly husky voice, just waking up before dawn and speaking close to her little son. Gentle, calm, a little sleepy and quietly amused. Natural film acting, intimate, never a narrator, never an announcer, not a cartoon voice.",
 "pip": "A curious little boy of about seven years old with a clear, light, natural child voice, just woken by a strange noise. Whispering at first, then wide awake and full of questions. Natural film acting, real child, not a cartoon voice.",
}
kind, seed, out = sys.argv[1], int(sys.argv[2]), Path(sys.argv[3])
out.mkdir(parents=True, exist_ok=True)
model = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.float32)
torch.manual_seed(seed)
wavs, sr = model.generate_voice_design(text=TEXTS[kind], language="English", instruct=DESIGN[kind])
wav = out / f"{kind}_{seed}.wav"
sf.write(wav, wavs[0], sr)
audio = librosa.resample(wavs[0].astype('float32'), orig_sr=sr, target_sr=16000)
words = [w for s in WhisperModel("small.en", compute_type="int8").transcribe(audio, word_timestamps=True)[0] for w in s.words]
wav.with_suffix(".json").write_text(json.dumps([[w.word.strip(), round(w.start, 2), round(w.end, 2)] for w in words]))
print(kind, seed, f"{len(wavs[0]) / sr:.1f}s", " ".join(w.word.strip() for w in words))
