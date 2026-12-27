"""Sam, the jungle vlogger: Qwen3-TTS VoiceDesign (Apache 2.0) invents his voice from words. python voice.py KIND SEED OUT_DIR"""
import json, sys
from pathlib import Path

import soundfile as sf
import torch
from faster_whisper import WhisperModel
from qwen_tts import Qwen3TTSModel

TEXT = ("Don't run. Don't run. He is right behind me. "
        "My boat hit a tree. No radio. No map. Just this phone. Forty one percent. "
        "First, water. Green bamboo. If it's clear, and has no smell, you can drink it. "
        "Then I saw this. No claw marks. Cats hide their claws when they walk. "
        "So you never run. You back away, slowly, and keep watching him. "
        "It worked. I built a bed off the ground. "
        "But he followed me.")
DESIGN = {
    "hushed": "A man around thirty talking quietly into his phone while he is lost and in danger. Hushed, breathless, tense, close to the microphone, slightly hoarse and tired. Real and unpolished, like a private video message, not a narrator. Neutral international English accent.",
    "raw": "A thirty year old man filming himself alone in the jungle. Low rough voice, exhausted and scared but trying to stay calm, short breaths between sentences, almost whispering. Natural everyday speech, not an actor, not a narrator.",
}
kind, seed, out = sys.argv[1], int(sys.argv[2]), Path(sys.argv[3])
out.mkdir(parents=True, exist_ok=True)
model = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.float32)
torch.manual_seed(seed)
wavs, sr = model.generate_voice_design(text=TEXT, language="English", instruct=DESIGN[kind])
wav = out / f"{kind}_{seed}.wav"
sf.write(wav, wavs[0], sr)
words = [w for s in WhisperModel("small.en", compute_type="int8").transcribe(str(wav), word_timestamps=True)[0] for w in s.words]
wav.with_suffix(".json").write_text(json.dumps([[w.word.strip(), round(w.start, 2), round(w.end, 2)] for w in words]))
print(kind, seed, f"{len(wavs[0]) / sr:.1f}s", " ".join(w.word.strip() for w in words))
