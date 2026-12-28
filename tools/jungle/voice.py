"""The masked vlogger speaks for himself (Mission 01): Qwen3-TTS VoiceDesign (Apache 2.0) invents his voice from words. python voice.py KIND SEED OUT_DIR"""
import json, sys
from pathlib import Path

import librosa
import soundfile as sf
import torch
from faster_whisper import WhisperModel
from qwen_tts import Qwen3TTSModel

TEXT = ("They locked me in the most expensive cell in the world. And I have thirty seconds! "
        "Plan A: kick the door! ... Ow. Ow, ow, ow. "
        "Plan B: go under the lasers. Easy... Nope! Nope! Nope! "
        "Wait. My mask... is a mirror. Bye bye, lasers! "
        "One second left! Okay. Now I just need to get out of the building.")
DESIGN = {
    "hype": "A man of about thirty with a strong, low baritone voice, filming himself on a crazy challenge. Very energetic and excited like a top YouTube challenge creator, loud and punchy, quick reactions, funny pain, real panic, then a big happy shout. Baritone throughout, natural speech, not a narrator.",
    "dry": "A calm confident man of about thirty talking to his own camera during a dangerous stunt. Low, slightly husky voice, dry humour, relaxed at first and then truly alarmed. Natural vlogger speech with small pauses and quick bursts, not a narrator, not an announcer.",
    "deep": "A grown man of about thirty with a deep, low, masculine chest voice, filming his own adventure vlog. Lively and playful, fast everyday speech, joking with his viewers, grinning, then alarmed, then triumphant. His voice stays deep even when he is excited. Not a narrator, not an announcer.",
    "rogue": "A daring man of about thirty with a low, warm, slightly rough baritone voice, talking into his phone in the middle of a crazy mission. Energetic, quick, cheeky and funny, half whispering at times, bursting out when he gets excited. Baritone throughout, natural speech, not a narrator.",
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
