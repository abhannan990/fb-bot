"""Which reference clip makes voice 31 hesitate less?  python qwen_ref.py now|smooth SEED OUT_DIR"""
import json, sys
from pathlib import Path

import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel

from qwen_text import REF31

HERE = Path(__file__).parent
ref, seed, out = sys.argv[1], int(sys.argv[2]), Path(sys.argv[3])
out.mkdir(parents=True, exist_ok=True)
model = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", device_map="cpu", dtype=torch.float32)
for name, lines in json.loads((HERE / "ref31_lines.json").read_text()).items():
    torch.manual_seed(seed)
    wavs, sr = model.generate_voice_clone(text=" ".join(lines), language="English", ref_audio=str(HERE / f"ref31_{ref}.wav"), ref_text=REF31)
    sf.write(out / f"{name}_{ref}_{seed}.wav", wavs[0], sr)
    print(name, ref, seed, f"{len(wavs[0]) / sr:.1f}s", flush=True)
