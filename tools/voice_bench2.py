"""Round 2: newer Hindi TTS models (Veena, Svara, IndicF5). Quality samples + CPU speed. (test only)"""
import os, sys, time, wave
import numpy as np
import torch

OUT = "previews/voices3"
os.makedirs(OUT, exist_ok=True)
torch.set_num_threads(os.cpu_count())
HI = ("और ये गया! चौका! क्या शॉट मारा है रज़ा ने, कवर के ऊपर से, सीधा बाउंड्री के बाहर! "
      "अब बस आठ रन चाहिए, बारह गेंदें बाकी... ये मैच अब शारजाह की मुट्ठी में है!")


def save(name, audio, sr, secs):
    audio = np.asarray(audio, dtype=np.float32).flatten()
    audio = audio / (np.abs(audio).max() + 1e-6) * 0.9
    with wave.open(f"{OUT}/{name}.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((audio * 32767).astype(np.int16).tobytes())
    dur = len(audio) / sr
    print(f"RESULT {name}: {dur:.1f}s audio in {secs:.1f}s on CPU -> {secs / max(dur, 0.1):.2f}x real time", flush=True)


def run(name, fn):
    try:
        t = time.time()
        a, sr = fn()
        save(name, a, sr, time.time() - t)
    except Exception as e:
        import traceback; traceback.print_exc()
        print(f"FAIL {name}: {str(e)[:300]}", flush=True)


def orpheus_like(repo, prompts, tag, svara=False):
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from snac import SNAC
    tok = AutoTokenizer.from_pretrained(repo)
    m = AutoModelForCausalLM.from_pretrained(repo, torch_dtype=torch.float32)
    snac = SNAC.from_pretrained("hubertsiuzdak/snac_24khz").eval()
    SOS, EOS, SOH, EOH, SOA, EOA, BASE = 128257, 128258, 128259, 128260, 128261, 128262, 128266
    for pname, prompt in prompts:
        def gen(prompt=prompt):
            ids = tok.encode(prompt, add_special_tokens=False)
            inp = torch.tensor([[SOH, 156939] + ids + [EOH, 128009, SOA, SOS]] if svara else [[SOH] + ids + [EOH, SOA, SOS]])
            out = m.generate(inp, max_new_tokens=min(int(len(HI) * 1.3) * 7 + 21, 1400), do_sample=True, temperature=0.4,
                             top_p=0.9, repetition_penalty=1.05, eos_token_id=[EOS, EOA], pad_token_id=tok.eos_token_id or 0)
            gen_ = out[0, inp.shape[1]:].tolist()
            codes = [t - BASE for t in gen_ if BASE <= t < BASE + 7 * 4096]
            codes = codes[: len(codes) // 7 * 7]
            l0, l1, l2 = [], [], []
            for i in range(0, len(codes), 7):
                c = codes[i:i + 7]
                l0.append(c[0]); l1 += [c[1] - 4096, c[4] - 4 * 4096]; l2 += [c[2] - 2 * 4096, c[3] - 3 * 4096, c[5] - 5 * 4096, c[6] - 6 * 4096]
            if not l0 or min(l0 + l1 + l2) < 0 or max(l0 + l1 + l2) > 4095:
                raise RuntimeError(f"bad codes ({len(codes)})")
            with torch.no_grad():
                a = snac.decode([torch.tensor([l0]), torch.tensor([l1]), torch.tensor([l2])])
            return a.squeeze().clamp(-1, 1).numpy(), 24000
        run(f"{tag}-{pname}", gen)


which = sys.argv[1]
if which == "veena":
    orpheus_like("maya-research/veena-tts", [("agastya-male", f"<spk_agastya> {HI}"), ("kavya-female", f"<spk_kavya> {HI}")], "veena")
elif which == "svara":
    orpheus_like("kenpath/svara-tts-v1", [("hindi-male-happy", f"Hindi (Male): {HI} <happy>"),
                                          ("hindi-female-happy", f"Hindi (Female): {HI} <happy>")], "svara", svara=True)
elif which == "indicf5":
    from huggingface_hub import list_repo_files, hf_hub_download
    files = list_repo_files("ai4bharat/IndicF5")
    pr = [f for f in files if f.startswith("prompts/")]
    print("PROMPTS", pr[:80])
    from transformers import AutoModel
    try:
        m = AutoModel.from_pretrained("ai4bharat/IndicF5", trust_remote_code=True, low_cpu_mem_usage=False, device_map=None)
    except Exception as e:
        print("AUTO FAIL", e)
        # build the remote class directly, outside the meta-device init
        from transformers import AutoConfig
        from transformers.dynamic_module_utils import get_class_from_dynamic_module
        from safetensors.torch import load_file
        cfg = AutoConfig.from_pretrained("ai4bharat/IndicF5", trust_remote_code=True)
        ref = cfg.auto_map["AutoModel"]
        cls = get_class_from_dynamic_module(ref, "ai4bharat/IndicF5")
        m = cls(cfg)
        sd = load_file(hf_hub_download("ai4bharat/IndicF5", "model.safetensors"))
        print("LOAD", m.load_state_dict(sd, strict=False))
        m.eval()
    wavs = [f for f in pr if f.endswith(".wav") and ("HIN" in f.upper() or "HINDI" in f.upper())] or [f for f in pr if f.endswith(".wav")]
    refs = [("tools/ref/gemini-hindi.wav", "gemini-hindi"), ("tools/ref/parler-hindi-rohit.wav", "rohit")]
    for w in wavs[:1]:
        refs.append((hf_hub_download("ai4bharat/IndicF5", w), os.path.basename(w).rsplit(".", 1)[0]))
    for p, tag in refs:
        def g(p=p):
            a = m(HI, ref_audio_path=p, ref_text="")
            a = np.asarray(a)
            if a.dtype == np.int16:
                a = a.astype(np.float32) / 32768
            return a, 24000
        run("indicf5-" + tag, g)
    for w in []:
        base = w.rsplit(".", 1)[0]
        txt = next((f for f in pr if f.rsplit(".", 1)[0] == base and f.endswith((".txt", ".lab"))), None)
        ref_text = open(hf_hub_download("ai4bharat/IndicF5", txt)).read().strip() if txt else ""
        print("REF", w, txt, ref_text[:100])
        p = hf_hub_download("ai4bharat/IndicF5", w)
        def g(p=p, ref_text=ref_text):
            a = m(HI, ref_audio_path=p, ref_text=ref_text)
            a = np.asarray(a)
            if a.dtype == np.int16:
                a = a.astype(np.float32) / 32768
            return a, 24000
        run("indicf5-" + os.path.basename(base), g)
