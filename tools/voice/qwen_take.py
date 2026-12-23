"""Qwen3-TTS (Apache 2.0) reads the Woolworth script in one take.  python qwen_take.py clone|ryan|aiden|veteran|british|deep SEED OUT_DIR
clone = the sound of voice 22 copied from voice22_ref.wav; ryan = the model's own English voice, directed in words (aiden = the other one);
veteran, british, deep = new voices the model invents from the description in DESIGN"""
import sys, time
from pathlib import Path

import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel

HERE = Path(__file__).parent
TEXT = ("In eighteen seventy three, Frank Woolworth worked three months for free, just to get a job in a shop. His boss said he was too green to sell. "
        "Then the shop tried a table where everything cost five cents. It was a hit. So he opened his own five cent store. Within months, it failed. "
        "He tried again in Lancaster. On the first day, he sold a hundred and twenty eight dollars. "
        "Thirty four years later, he built the tallest building in the world. And he paid for all of it, thirteen and a half million dollars, in cash.")
REF = ("And while the men slept, the steel above them slowly sank. After that, most crews slept beside their tank, under a sheet of canvas. "
       "So some crews crawled under their tanks to sleep. Thirty tons of steel made a perfect roof.")
DESIGN = {
    "veteran": "An American man around sixty, a retired soldier. Deep, warm, slightly rough voice. He tells a true story seriously and calmly, with weight on the key words and natural pauses.",
    "british": "A British man in his fifties, a classic history documentary narrator. Rich, low, clear voice. Serious and authoritative, builds tension, natural human rhythm.",
    "deep": "An American man around forty, a film documentary narrator. Very deep, full chest voice, close to the microphone. Serious, confident and gripping, never casual, steady pace.",
}
kind, seed, out = sys.argv[1], int(sys.argv[2]), Path(sys.argv[3])
out.mkdir(parents=True, exist_ok=True)
model = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-" + {"clone": "Base", "ryan": "CustomVoice", "aiden": "CustomVoice"}.get(kind, "VoiceDesign"), device_map="cpu", dtype=torch.float32)
torch.manual_seed(seed)
start = time.time()
if kind == "clone":
    wavs, sr = model.generate_voice_clone(text=TEXT, language="English", ref_audio=str(HERE / "voice22_ref.wav"), ref_text=REF)
elif kind in DESIGN:
    wavs, sr = model.generate_voice_design(text=TEXT, language="English", instruct=DESIGN[kind])
else:
    wavs, sr = model.generate_custom_voice(text=TEXT, language="English", speaker=kind.capitalize(),
                                           instruct="A film documentary narrator. Serious, confident and dramatic, with a firm steady delivery. Never casual.")
sf.write(out / f"{kind}_{seed}.wav", wavs[0], sr)
print(kind, seed, f"{len(wavs[0]) / sr:.1f}s made in {time.time() - start:.0f}s")
