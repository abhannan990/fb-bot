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
elif eng in ("qwen_design", "qwen_custom"):
    import torch, soundfile as sf, time
    from qwen_tts import Qwen3TTSModel
    torch.set_num_threads(os.cpu_count())
    BASE = "A deep, weathered American male documentary narrator in his fifties, warm low voice, unhurried, like telling a true war story by a fire. "
    MOOD = {"quiet": "Quiet and close, almost hushed, slow.", "light": "Lighter, a friendly young soldier's voice, a small smile.",
            "slow": "Slow, heavy, building suspense.", "firm": "Firm and clipped, like an officer giving an order.",
            "low": "Very low and grave, almost a whisper, ominous.", "": "Calm, steady storytelling with natural pauses."}
    if eng == "qwen_design":
        m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.float32)
        fs = []
        for i, (mood, t) in enumerate(L):
            t0 = time.time(); w, sr = m.generate_voice_design(text=t, language="English", instruct=BASE + MOOD[mood])
            f0 = tmpwav(i, "qd0"); sf.write(f0, w[0], sr); f = tmpwav(i, "qd"); conv(f0, f); fs.append(f); print("design", i, round(time.time() - t0), flush=True)
        join(fs, "qwen3-voicedesign-narrator")
    else:
        m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice", device_map="cpu", dtype=torch.float32)
        for spk in ("Ryan", "Aiden"):
            fs = []
            for i, (mood, t) in enumerate(L):
                t0 = time.time(); w, sr = m.generate_custom_voice(text=t, language="English", speaker=spk, instruct=MOOD[mood])
                f0 = tmpwav(i, spk + "0"); sf.write(f0, w[0], sr); f = tmpwav(i, spk); conv(f0, f); fs.append(f); print(spk, i, round(time.time() - t0), flush=True)
            join(fs, f"qwen3-{spk.lower()}")
elif eng == "qwen_flow":
    # one take per paragraph (no per-line resets): natural flow
    import torch, soundfile as sf, time
    from qwen_tts import Qwen3TTSModel
    torch.set_num_threads(os.cpu_count())
    P1 = "September nineteenth, nineteen forty-four. Germany, just outside Aachen. A jeep stops beside a Sherman tank, and a young soldier jumps out. Paul King. Twenty years old, from Tennessee. \"I'm your loader for the day.\""
    P2 = "The tank is called In the Mood. Its regular loader has been sent to the back... to see a dentist. And the man in the turret has just been given an order he hates. \"No spearheading today, Pool.\" For eighty-one days, his tank has gone first. Today, for once, it will not. By tonight... that won't matter."
    INS = ("Speak like a real person telling a true story to a friend late at night, not like an announcer. Natural, conversational, "
           "varied rhythm, small pauses, slightly hushed, a hint of emotion, never flat or robotic.")
    m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice", device_map="cpu", dtype=torch.float32)
    for spk in ("Ryan", "Aiden"):
        fs = []
        for i, t in enumerate((P1, P2)):
            torch.manual_seed(11); w, sr = m.generate_custom_voice(text=t, language="English", speaker=spk, instruct=INS, temperature=0.9, top_p=0.95)
            f0 = tmpwav(i, spk + "0"); sf.write(f0, w[0], sr); f = tmpwav(i, spk); conv(f0, f); fs.append(f); print(spk, i, flush=True)
        join(fs, f"qwen3-flow-{spk.lower()}", gap=0.7)
    md = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.float32)
    VD = ("A man in his late fifties with a low, slightly gravelly American voice, warm and human, like an old veteran quietly telling a story he knows by heart. "
          "Relaxed, conversational, natural breaths and pauses, emotion in the voice, never like an announcer or a robot.")
    w, sr = md.generate_voice_design(text=P1 + " " + P2, language="English", instruct=VD, temperature=0.9, top_p=0.95)
    f0 = tmpwav(0, "vd0"); sf.write(f0, w[0], sr); fin(["-i", f0], "qwen3-flow-veteran")
elif eng == "qwen_clone":
    # clone the person's own voice: ref/me.wav + ref/me.txt (exact words). One take per paragraph.
    import torch, soundfile as sf
    from qwen_tts import Qwen3TTSModel
    torch.set_num_threads(os.cpu_count())
    P = ["September nineteenth, nineteen forty-four. Germany, just outside Aachen. A jeep stops beside a Sherman tank, and a young soldier jumps out. Paul King. Twenty years old, from Tennessee. \"I'm your loader for the day.\"",
         "The tank is called In the Mood. Its regular loader has been sent to the back... to see a dentist. And the man in the turret has just been given an order he hates. \"No spearheading today, Pool.\" For eighty-one days, his tank has gone first. Today, for once, it will not. By tonight... that won't matter."]
    m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", device_map="cpu", dtype=torch.float32)
    ref = f"{D}/ref/me.wav"; rt = open(f"{D}/ref/me.txt").read().strip()
    for seed in (3, 11):
        fs = []
        for i, t in enumerate(P):
            torch.manual_seed(seed); w, sr = m.generate_voice_clone(text=t, language="English", ref_audio=ref, ref_text=rt)
            f0 = tmpwav(i, f"c{seed}0"); sf.write(f0, w[0], sr); f = tmpwav(i, f"c{seed}"); conv(f0, f); fs.append(f); print("clone", seed, i, flush=True)
        join(fs, f"clone-your-voice-take{seed}", gap=0.7)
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
