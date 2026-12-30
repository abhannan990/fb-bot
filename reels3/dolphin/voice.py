"""the dolphins speak: Qwen3-TTS VoiceDesign (Apache 2.0) invents both voices from words. python voice.py KIND SEED OUT_DIR"""
import json, sys
from pathlib import Path

import librosa
import soundfile as sf
import torch
from faster_whisper import WhisperModel
from qwen_tts import Qwen3TTSModel

TEXTS = {
 "ma": "Wake up! ... Swim! Don't look back! ... Stay under me! ... Listen to me. When I say now, go left. ... Now! ... No. ... For tonight.",
 "kid": "Mama, it's right behind us! ... I can't! I can't! ... Mama! ... Mama... get up. ... Is it gone?",
}
DESIGN = {
 "ma": "A tough mother in her forties with a deep, rough, husky low voice, running for her life with her child beside her. Breathless, urgent, commanding, fear held down by force. The last two lines are very quiet and exhausted. Raw realistic acting from a dark survival thriller for adults, never a narrator, never an announcer, not a cartoon voice.",
 "kid": "A frightened boy of about eleven, out of breath, running from something that wants to kill him. Real panic, voice shaking and breaking, then whispering in tears near the end. Raw realistic acting from a dark survival thriller for adults, not cute, not cheerful, not a cartoon voice.",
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
