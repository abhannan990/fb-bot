"""Voice A/B samples for the War Daddy opening. python make.py <engine> OUTDIR   engines: kokoro chatterbox higgs orpheus"""
import sys, json, os, re, subprocess, shutil
eng, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
D = os.path.dirname(os.path.abspath(__file__)); L = json.load(open(f"{D}/lines.json"))
REF = os.path.join(D, "../../audio/v2/ref_lewis.wav")
def join(files, name, gap=0.4):
    lst = f"{out}/{name}.txt"; sil = f"{out}/sil.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono", "-t", str(gap), sil], check=True)
    with open(lst, "w") as f:
        for x in files: f.write(f"file '{os.path.abspath(x)}'\nfile '{os.path.abspath(sil)}'\n")
    fin(["-f", "concat", "-safe", "0", "-i", lst], name)
def fin(inp, name):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inp, "-af", "aresample=24000,loudnorm=I=-16:TP=-1.5", "-ac", "1", "-b:a", "128k", f"{out}/{name}.mp3"], check=True); print("made", name, flush=True)
def tmpwav(i, tag): return f"{out}/_{tag}_{i}.wav"
def conv(src, dst): subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-ar", "24000", "-ac", "1", dst], check=True)
if eng == "kokoro":
    from kokoro import KPipeline; import soundfile as sf
    for lang, voice in (("a", "am_michael"), ("a", "am_onyx"), ("b", "bm_george")):
        p = KPipeline(lang_code=lang); fs = []
        for i, (_, t) in enumerate(L):
            import numpy as np
            a = np.concatenate([x.audio.numpy() for x in p(t, voice=voice, speed=0.95)]); f = tmpwav(i, voice); sf.write(f, a, 24000); fs.append(f)
        join(fs, f"kokoro-{voice}")
elif eng == "chatterbox":
    import torch, torchaudio; from chatterbox.tts import ChatterboxTTS
    m = ChatterboxTTS.from_pretrained(device="cpu"); torch.manual_seed(7); fs = []
    for i, (_, t) in enumerate(L):
        w = m.generate(t.replace('"', ''), audio_prompt_path=REF, exaggeration=0.9, cfg_weight=0.3); f0 = tmpwav(i, "cb0"); torchaudio.save(f0, w, m.sr); f = tmpwav(i, "cb"); conv(f0, f); fs.append(f)
    join(fs, "chatterbox-lewis")
elif eng == "higgs":
    from gradio_client import Client, handle_file
    c = Client("multimodalart/higgs-audio-v3-tts", token=os.environ.get("HF_TOKEN"))
    txt = open(f"{D}/higgs.txt").read().strip()
    for name, ref in (("higgs3-lewis", REF), ("higgs3-default", None)):
        try:
            r = c.predict(txt, handle_file(ref) if ref else None, "", 0.7, 0.95, 50, 4096, 7, api_name="/synthesize")
            src = r if isinstance(r, str) else r[0]; fin(["-i", src], name)
        except Exception as e: print("FAIL", name, repr(e)[:400], flush=True)
elif eng == "orpheus":
    from gradio_client import Client
    c = Client("MohamedRashad/Orpheus-TTS", token=os.environ.get("HF_TOKEN"))
    for voice in ("leo", "dan"):
        fs = []
        try:
            for i, (_, t) in enumerate(L):
                r = c.predict(t, voice, 0.6, 0.95, 1.1, 1200, api_name="/generate_speech")
                src = r if isinstance(r, str) else r[0]; f = tmpwav(i, voice); conv(src, f); fs.append(f)
            join(fs, f"orpheus-{voice}")
        except Exception as e: print("FAIL orpheus", voice, repr(e)[:400], flush=True)
for f in os.listdir(out):
    if f.startswith("_") or f.endswith(".txt") or f == "sil.wav": os.remove(os.path.join(out, f))
