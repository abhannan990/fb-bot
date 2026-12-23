"""A whole reel script read in one take per Gemini voice, at reel pace. usage: gemini_reel.py script.json VOICE... -> out/<voice>.wav"""
import base64, io, json, os, re, sys, time, wave
import requests

MODELS = ["gemini-3.8-flash-tts", "gemini-3.1-flash-tts-preview", "gemini-2.5-flash-preview-tts"]
STYLE = ("natural and human, a man telling a true war story to a friend; quick, tight pace with only short pauses, "
         "tension building quietly, never like an announcer or an advert")
text = " ".join(line["text"] for line in json.load(open(sys.argv[1]))["lines"])
os.makedirs("out", exist_ok=True)
log = open("out/log.txt", "w")


def ask(model, voice):
    # only 3.8 takes the style as metadata; the older models get it as a short prompt
    part = {"text": text, "speech_metadata": {"style": STYLE}} if model.startswith("gemini-3.8") else {"text": f"Say {STYLE}: {text}"}
    return requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                         headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"]}, timeout=180,
                         json={"contents": [{"role": "user", "parts": [part]}],
                               "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {
                                   "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}})


def pcm(answer):
    """-> (samples, rate); every part may be its own small WAV file"""
    data, rate = b"", 24000
    for p in answer["candidates"][0]["content"]["parts"]:
        if "inlineData" not in p:
            continue
        b = base64.b64decode(p["inlineData"]["data"])
        found = re.search(r"rate=(\d+)", p["inlineData"].get("mimeType", ""))
        rate = int(found.group(1)) if found else rate
        if b[:4] == b"RIFF":
            with wave.open(io.BytesIO(b)) as w:
                rate, b = w.getframerate(), w.readframes(w.getnframes())
        data += b
    return data, rate


made = 0
for voice in sys.argv[2:]:
    while MODELS:
        r = ask(MODELS[0], voice)
        note = "ok" if r.ok else " ".join(r.text.split())[:600]
        for f in (log, sys.stdout):
            print(voice, MODELS[0], r.status_code, note, file=f, flush=True)
        if r.ok:
            data, rate = pcm(r.json())
            with wave.open(f"out/{voice}.wav", "wb") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(data)
            made += 1
            time.sleep(21)  # free tier: 3 requests a minute
            break
        MODELS.pop(0)  # limit reached or model refused: go on with the next model
sys.exit(made < len(sys.argv) - 2)
