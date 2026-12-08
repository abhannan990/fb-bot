"""Human-sounding Hindi / Urdu commentary: which free voice is best, and fast enough on a CPU? (test only)"""
import base64, os, sys, time, wave
import numpy as np

OUT = "previews/voices2"
os.makedirs(OUT, exist_ok=True)
# spoken style, the way TV commentators really talk (Hinglish words kept in English sound)
HI = ("और ये गया! चौका! क्या शॉट मारा है रज़ा ने, कवर के ऊपर से, सीधा बाउंड्री के बाहर! "
      "अब बस आठ रन चाहिए, बारह गेंदें बाकी... ये मैच अब शारजाह की मुट्ठी में है! "
      "अरफ़ान के लिए बहुत मुश्किल ओवर, बीस रन पहले ही जा चुके हैं। "
      "और दूसरे छोर पर विंस, बाईस पर खेल रहे हैं, चालीस रन की पार्टनरशिप हो गई है।")
UR = ("اور یہ گیا! چوکا! کیا شاٹ مارا ہے رضا نے، کور کے اوپر سے، سیدھا باؤنڈری کے باہر! "
      "اب بس آٹھ رن چاہیئں، بارہ گیندیں باقی... یہ میچ اب شارجہ کی مٹھی میں ہے! "
      "عرفان کے لیے بہت مشکل اوور، بیس رن پہلے ہی جا چکے ہیں۔")


def save(name, audio, sr, secs):
    audio = np.asarray(audio, dtype=np.float32).flatten()
    audio = audio / (np.abs(audio).max() + 1e-6) * 0.9
    path = f"{OUT}/{name}.wav"
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((audio * 32767).astype(np.int16).tobytes())
    dur = len(audio) / sr
    print(f"RESULT {name}: {dur:.1f}s audio in {secs:.1f}s on CPU -> {secs / dur:.2f}x real time", flush=True)


def run(name, fn):
    try:
        t = time.time()
        audio, sr = fn()
        save(name, audio, sr, time.time() - t)
    except Exception as e:
        print(f"FAIL {name}: {str(e)[:300]}", flush=True)


which = sys.argv[1]
if which == "kokoro":
    from kokoro_onnx import Kokoro
    import requests
    for f, u in (("kokoro-v1.0.onnx", "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx"),
                 ("voices-v1.0.bin", "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin")):
        if not os.path.exists(f):
            open(f, "wb").write(requests.get(u, timeout=300).content)
    k = Kokoro("kokoro-v1.0.onnx", "voices-v1.0.bin")
    for v in ("hm_omega", "hm_psi", "hf_alpha"):
        run(f"kokoro-hindi-{v}", lambda v=v: k.create(HI, voice=v, speed=1.12, lang="hi"))
elif which == "parler":
    import torch
    from parler_tts import ParlerTTSForConditionalGeneration
    from transformers import AutoTokenizer
    torch.set_num_threads(os.cpu_count())
    m = ParlerTTSForConditionalGeneration.from_pretrained("ai4bharat/indic-parler-tts")
    tok = AutoTokenizer.from_pretrained("ai4bharat/indic-parler-tts")
    dtok = AutoTokenizer.from_pretrained(m.config.text_encoder._name_or_path)
    def gen(text, desc):
        d = dtok(desc, return_tensors="pt")
        p = tok(text, return_tensors="pt")
        a = m.generate(input_ids=d.input_ids, attention_mask=d.attention_mask, prompt_input_ids=p.input_ids,
                       prompt_attention_mask=p.attention_mask)
        return a.cpu().numpy().squeeze(), m.config.sampling_rate
    run("parler-hindi-divya", lambda: gen(HI, "Divya speaks with a very excited, energetic and fast-paced tone, like a live cricket "
                                              "commentator. The recording is very clear, close to the microphone, with no background noise."))
    run("parler-hindi-rohit", lambda: gen(HI, "Rohit speaks with a very excited, energetic and fast-paced tone, like a live cricket "
                                              "commentator. The recording is very clear, close to the microphone, with no background noise."))
    run("parler-urdu-male", lambda: gen(UR, "A male speaker speaks Urdu with a very excited, energetic and fast-paced tone, like a live "
                                            "cricket commentator. Very clear audio, close to the microphone, no background noise."))
elif which == "chatterbox":
    import torch
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    torch.set_num_threads(os.cpu_count())
    m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    run("chatterbox-hindi", lambda: (m.generate(HI, language_id="hi", exaggeration=0.8, cfg_weight=0.4).numpy(), m.sr))
elif which == "gemini":
    import requests
    key = os.environ.get("GEMINI_API_KEY", "")
    for model in ("gemini-2.5-flash-preview-tts", "gemini-2.5-flash-tts", "gemini-3-flash-tts", "gemini-2.5-pro-preview-tts"):
        for vname, text, voice in (("hindi", HI, "Puck"), ("urdu", UR, "Fenrir")):
            def g(text=text, voice=voice, model=model):
                r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                                  params={"key": key}, timeout=120, json={
                                      "contents": [{"parts": [{"text": "Say this like an excited live cricket commentator: " + text}]}],
                                      "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {
                                          "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}})
                r.raise_for_status()
                b = base64.b64decode(r.json()["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
                return np.frombuffer(b, dtype=np.int16).astype(np.float32) / 32768, 24000
            run(f"gemini-{vname}-{model}", g)
        if any(f.startswith("gemini-") and model in f for f in os.listdir(OUT)):
            break
