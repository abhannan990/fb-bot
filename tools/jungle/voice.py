"""The masked vlogger speaks for himself (Mission 01): Qwen3-TTS VoiceDesign (Apache 2.0) invents his voice from words. python voice.py KIND SEED OUT_DIR"""
import json, sys
from pathlib import Path

import soundfile as sf
import torch
from faster_whisper import WhisperModel
from qwen_tts import Qwen3TTSModel

TEXT = ("Okay. That is a prison. And tonight, I'm breaking in. "
        "I'm alone. No team. No weapon. Just this lantern. And you. "
        "See that light? If it finds me, it's over. "
        "Go, go, go! Why does it keep finding me? "
        "Wait. My lantern. They're following my lantern! "
        "Sorry, my friend. You're going to sea. "
        "Look! They're chasing an empty boat. "
        "And nobody is watching the gate. "
        "I'm in! Now, how do I get out? Tell me in the comments. Quickly.")
DESIGN = {
    "vlog": "A young man of about twenty five filming his own vlog outside at night, holding the camera at arm's length. Warm, low, friendly voice, playful and a little nervous, talking to his viewers like close friends. Quick natural everyday speech with real reactions, not a narrator, not an actor. Neutral international English accent.",
    "hushed": "A young man of about twenty five secretly filming himself somewhere dangerous at night. He keeps his voice low so the guards do not hear him, close to the microphone, excited and out of breath, with a small smile in his voice. Spontaneous everyday speech, like a video message to a friend, never a narrator.",
    "dry": "A calm confident man of about thirty talking to his own camera during a dangerous stunt. Low, slightly husky voice, dry humour, relaxed at first and then truly alarmed. Natural vlogger speech with small pauses and quick bursts, not a narrator, not an announcer.",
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
