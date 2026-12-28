"""The masked vlogger speaks for himself (Mission 01): Qwen3-TTS VoiceDesign (Apache 2.0) invents his voice from words. python voice.py KIND SEED OUT_DIR"""
import json, sys
from pathlib import Path

import librosa
import soundfile as sf
import torch
from faster_whisper import WhisperModel
from qwen_tts import Qwen3TTSModel

TEXT = ("Behind me is a prison that nobody escapes. So tonight, I'm breaking in! "
        "One mask. One lantern. Zero plan. Let's go! "
        "See that light? If it touches me, it's over. "
        "Go, go, go! Why does it keep finding me? "
        "Wait. I brought a lantern, to hide in the dark. Genius. "
        "Sorry, little guy. You're going on a boat trip. "
        "Ha! They're chasing an empty boat! "
        "And who is watching the gate? Nobody. "
        "I'm in! So, how do I get out? I did not think about that. Help me in the comments!")
DESIGN = {
    "vlog": "A cheerful young man of about twenty five filming his own adventure vlog outside, holding the camera at arm's length. Bright, warm, playful voice with a grin, fast and energetic, big changes of tone, talking to his viewers like close friends. Real spontaneous reactions, not a narrator, not an actor. Neutral international English accent.",
    "hype": "A famous young adventure YouTuber opening his video with huge excitement. Fast, punchy, breathless and funny, he jumps from thrilled to scared to joking. Clear low male voice, everyday speech, talking straight into his phone, never a narrator or announcer. Neutral international English accent.",
    "cheeky": "A confident cheeky man in his twenties filming himself doing something forbidden at night. Quick, lively, half laughing, dry humour, urgent and excited, close to the microphone. Slightly husky natural voice, like joking with his best friend on a video call, not a narrator.",
}
kind, seed, out = sys.argv[1], int(sys.argv[2]), Path(sys.argv[3])
out.mkdir(parents=True, exist_ok=True)
model = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.float32)
torch.manual_seed(seed)
wavs, sr = model.generate_voice_design(text=TEXT, language="English", instruct=DESIGN[kind])
wav = out / f"{kind}_{seed}.wav"
sf.write(wav, wavs[0], sr)
audio = librosa.resample(wavs[0].astype('float32'), orig_sr=sr, target_sr=16000)
words = [w for s in WhisperModel("small.en", compute_type="int8").transcribe(audio, word_timestamps=True)[0] for w in s.words]
wav.with_suffix(".json").write_text(json.dumps([[w.word.strip(), round(w.start, 2), round(w.end, 2)] for w in words]))
print(kind, seed, f"{len(wavs[0]) / sr:.1f}s", " ".join(w.word.strip() for w in words))
