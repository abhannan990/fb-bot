"""Samples of free open-source commentary voices over the real crowd, to compare by ear.

python -m live.voice_free chatterbox|pocket -> previews/voices-free/<engine>-<voice>.mp3 (+ speed.txt lines)
Each line is timed: "speed" = seconds of speech made per second of computing (above 1 is faster than real time).
"""
import os
import subprocess
import sys
import time

import numpy as np

SR = 48000
OUT = "previews/voices-free"
CROWD = "assets/crowd/"
# (text, mood, gap after in seconds): mood is calm | excited | expert
LINES = [
    ("Shaheen runs in... to Kohli.", "calm", 1.2),
    ("Driven! Beautifully timed... and that's four, through extra cover!", "excited", 1.5),
    ("What a shot. Kohli is looking dangerous now, fifty-eight off thirty-nine balls.", "expert", 1.6),
    ("Full and straight. Defended back to the bowler. No run.", "calm", 1.4),
    ("Oh, he's bowled him! Shaheen has done it! The off stump is cartwheeling!", "excited", 1.8),
    ("And listen to this crowd in Lahore. That is the wicket Pakistan needed.", "expert", 1.0),
]
VCTK = "https://huggingface.co/kyutai/tts-voices/resolve/main/vctk/{}_023_enhanced.wav"   # CC BY 4.0 voices


def crowd(name, db, n, start=0.0):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(start), "-i", CROWD + name, "-ar", str(SR), "-ac", "2",
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.float32).reshape(-1, 2)
    a = np.concatenate([a] * (n // len(a) + 1))[:n]
    return a * (10 ** (db / 20)) / (np.sqrt(np.mean(a ** 2)) + 1e-9)


def to48(wav, sr):
    pcm = (np.clip(np.asarray(wav, np.float32).reshape(-1), -1, 1) * 32767).astype("<i2").tobytes()
    out = subprocess.run(["ffmpeg", "-v", "error", "-f", "s16le", "-ar", str(sr), "-ac", "1", "-i", "-",
                          "-af", "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse",
                          "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"], input=pcm, capture_output=True, check=True).stdout
    a = np.frombuffer(out, np.float32).reshape(-1, 2)
    return a * (10 ** (-17 / 20)) / (np.sqrt(np.mean(a ** 2)) + 1e-9)


def mix(clips, path):
    total = sum(len(c) / SR + g for c, (_, _, g) in zip(clips, LINES)) + 2.0
    n = int(total * SR)
    bed = crowd("360703-eguobyte-large-crowd-medium-distance-stereo.ogg", -27, n) + \
          crowd("211146-unfa-another-crowd.ogg", -29, n, 5)
    out = bed.copy(); t = 1.0
    for c, (_, mood, g) in zip(clips, LINES):
        i = int(t * SR); j = min(n, i + len(c))
        if mood == "excited":   # the crowd erupts with the call
            r = crowd("arrowhead-stadium-crowd-noise.ogg", -17, int(5 * SR))
            r[:SR // 4] *= np.linspace(0, 1, SR // 4)[:, None]; r[-SR * 2:] *= np.linspace(1, 0, SR * 2)[:, None]
            k = min(n, i + len(r)); out[i:k] += r[:k - i] * 0.8
        out[max(0, i - 2400):j + 4800] *= 0.6       # duck under the voice
        out[i:j] += c[:j - i]
        t += len(c) / SR + g
    out = np.tanh(out * 1.1) / np.tanh(1.1) * 0.8
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                    "-af", "loudnorm=I=-16:TP=-1.5", "-ar", str(SR), "-b:a", "192k", path], input=out.astype(np.float32).tobytes(), check=True)


def run(engine, voice, say):
    clips, made, spent = [], 0.0, 0.0
    for text, mood, _ in LINES:
        t0 = time.time(); wav, sr = say(text, mood); dt = time.time() - t0
        clips.append(to48(wav, sr)); made += len(np.asarray(wav).reshape(-1)) / sr; spent += dt
    path = f"{OUT}/{engine}-{voice}.mp3"
    mix(clips, path)
    line = f"{engine}-{voice}: {made:.1f}s of speech in {spent:.1f}s of computing, speed {made / spent:.2f}x real time"
    print(line, flush=True)
    open(f"{OUT}/speed-{engine}.txt", "a").write(line + "\n")


def ref(spk):
    import urllib.request
    p = f"/tmp/{spk}.wav"
    if not os.path.exists(p):
        urllib.request.urlretrieve(VCTK.format(spk), p)
    return p


def chatterbox():
    import torch
    torch.set_num_threads(os.cpu_count())
    from chatterbox.tts import ChatterboxTTS
    from chatterbox.tts_turbo import ChatterboxTurboTTS
    m = ChatterboxTTS.from_pretrained(device="cpu")
    for spk, name in [("p315", "george"), ("p254", "charles")]:
        r = ref(spk)
        def say(text, mood, m=m, r=r):
            ex = {"calm": 0.4, "expert": 0.5, "excited": 0.85}[mood]
            w = m.generate(text, audio_prompt_path=r, exaggeration=ex, cfg_weight=0.35 if mood == "excited" else 0.5)
            return w.squeeze(0).numpy(), m.sr
        run("chatterbox", name, say)
    tm = ChatterboxTurboTTS.from_pretrained(device="cpu")
    r = ref("p315")
    def say_t(text, mood):
        return tm.generate(text, audio_prompt_path=r).squeeze(0).numpy(), tm.sr
    run("chatterbox-turbo", "george", say_t)


def pocket():
    from pocket_tts import TTSModel
    m = TTSModel.load_model()
    for v in ["stuart_bell", "peter_yearsley", "bill_boerst", "george", "michael"]:
        try:
            st = m.get_state_for_audio_prompt(v)
        except Exception as e:
            print("skip", v, e); continue
        def say(text, mood, st=st):
            return m.generate_audio(st, text).numpy(), m.sample_rate
        run("pocket", v, say)


def cbonnx():
    """Chatterbox Turbo as ONNX on CPU, at several precisions (speed vs quality)."""
    import numpy as np
    import onnxruntime as ort
    import librosa
    from transformers import AutoTokenizer
    from huggingface_hub import hf_hub_download
    MID, CSR = "ResembleAI/chatterbox-turbo-ONNX", 24000
    tok = AutoTokenizer.from_pretrained(MID)
    so = ort.SessionOptions(); so.intra_op_num_threads = os.cpu_count()
    def dl(name, dtype):
        suf = "" if dtype == "fp32" else "_quantized" if dtype == "q8" else f"_{dtype}"
        f = f"{name}{suf}.onnx"; g = hf_hub_download(MID, subfolder="onnx", filename=f)
        try:
            hf_hub_download(MID, subfolder="onnx", filename=f + "_data")
        except Exception:
            pass
        return ort.InferenceSession(g, so, providers=["CPUExecutionProvider"])
    audio = librosa.load(ref("p315"), sr=CSR)[0][None, :].astype(np.float32)
    for dtype in ["q4", "q8", "fp32"]:
        try:
            S = {k: dl(n, dtype) for k, n in [("sp", "speech_encoder"), ("em", "embed_tokens"), ("lm", "language_model"), ("de", "conditional_decoder")]}
        except Exception as e:
            print("skip", dtype, e); continue
        cond = S["sp"].run(None, {"audio_values": audio})
        def say(text, mood, S=S, cond=cond):
            cond_emb, prompt_tok, spk_emb, spk_feat = cond
            ids = tok(text, return_tensors="np")["input_ids"].astype(np.int64)
            gen = np.array([[6561]], np.int64)
            for step in range(700):
                te = S["em"].run(None, {"input_ids": ids})[0]
                if step == 0:
                    emb = np.concatenate((cond_emb, te), axis=1); b, L, _ = emb.shape
                    past = {i.name: np.zeros([b, 16, 0, 64], np.float16 if i.type == "tensor(float16)" else np.float32)
                            for i in S["lm"].get_inputs() if "past_key_values" in i.name}
                    mask = np.ones((b, L), np.int64); pos = np.arange(L, dtype=np.int64)[None, :]
                else:
                    emb = te
                logits, *pres = S["lm"].run(None, dict(inputs_embeds=emb, attention_mask=mask, position_ids=pos, **past))
                lg = logits[:, -1, :].astype(np.float32)
                pk = np.take_along_axis(lg, gen, axis=1)
                np.put_along_axis(lg, gen, np.where(pk < 0, pk * 1.2, pk / 1.2), axis=1)
                nid = np.argmax(lg, axis=-1, keepdims=True).astype(np.int64)
                gen = np.concatenate((gen, nid), axis=-1)
                if nid[0, 0] == 6562:
                    break
                mask = np.concatenate([mask, np.ones((b, 1), np.int64)], axis=1); pos = pos[:, -1:] + 1
                for j, k in enumerate(past):
                    past[k] = pres[j]
                ids = nid
            sp = np.concatenate([prompt_tok, gen[:, 1:-1], np.full((1, 3), 4299, np.int64)], axis=1)
            wav = S["de"].run(None, dict(speech_tokens=sp, speaker_embeddings=spk_emb, speaker_features=spk_feat))[0].squeeze(0)
            return wav, CSR
        run("chatterbox-turbo-onnx-" + dtype, "george", say)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    {"chatterbox": chatterbox, "pocket": pocket, "cbonnx": cbonnx}[sys.argv[1]]()
