"""The masked vlogger speaks for himself (Mission 01): Qwen3-TTS VoiceDesign (Apache 2.0) invents his voice from words. python voice.py KIND SEED OUT_DIR"""
import json, sys
from pathlib import Path

import librosa
import soundfile as sf
import torch
from faster_whisper import WhisperModel
from qwen_tts import Qwen3TTSModel

TEXTS = {
 "serious": ("I don't know my name. I don't know this room. I only know one thing. In sixty seconds... it kills me. "
   "And this mask... it won't come off. Like it grew on me. "
   "Last time? "
   "Six lines. Someone counted. Someone was here before me. Or... I was. "
   "Don't panic. Look. Think. "
   "The light... bounces off me. The mask is a mirror. They gave me the key... and locked it on my face. "
   "Six masks. Six men. And a photo of a man I don't remember being."),
 "keeper": ("Welcome back, Number Seven. Last time, you lasted four seconds. "
   "Good. Now you remember how to run."),
}
DESIGN = {
    "serious": "A man of about thirty with a deep, low, slightly rough baritone voice, alone and trapped, speaking his thoughts quietly to himself. Tense, scared but controlled, breathing between phrases, long pauses, a whisper at times, then cold determination. Cinematic and emotional, never funny, never a narrator, never an announcer.",
    "keeper": "An older man with a calm, smooth, very deep voice speaking through a prison loudspeaker. Polite, slow and quietly menacing, slightly amused, like he owns the place. Every word is calm and precise.",
    "hype": "A man of about thirty with a strong, low baritone voice, filming himself on a crazy challenge. Very energetic and excited like a top YouTube challenge creator, loud and punchy, quick reactions, funny pain, real panic, then a big happy shout. Baritone throughout, natural speech, not a narrator.",
    "dry": "A calm confident man of about thirty talking to his own camera during a dangerous stunt. Low, slightly husky voice, dry humour, relaxed at first and then truly alarmed. Natural vlogger speech with small pauses and quick bursts, not a narrator, not an announcer.",
    "deep": "A grown man of about thirty with a deep, low, masculine chest voice, filming his own adventure vlog. Lively and playful, fast everyday speech, joking with his viewers, grinning, then alarmed, then triumphant. His voice stays deep even when he is excited. Not a narrator, not an announcer.",
    "rogue": "A daring man of about thirty with a low, warm, slightly rough baritone voice, talking into his phone in the middle of a crazy mission. Energetic, quick, cheeky and funny, half whispering at times, bursting out when he gets excited. Baritone throughout, natural speech, not a narrator.",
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
