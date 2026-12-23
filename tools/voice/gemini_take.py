"""Narrator auditions in Google's Gemini voices, one request per voice. -> out/<voice>.wav + out/log.txt
The free tier counts requests (about 10 a day per model), not seconds: a whole reel script fits in one request."""
import base64, os, re, sys, time, wave
import requests

MODELS = ["gemini-3.8-flash-tts", "gemini-3.1-flash-tts-preview", "gemini-2.5-flash-preview-tts"]
STORY = ("Every night, German shells fell on the tank crews. So some of them crawled under their tanks to sleep. "
         "Thirty tons of steel made a perfect roof. Then the rain came.")
STYLE = "calm, low and natural, a man telling a true war story to one friend, never like an announcer or an advert"
VOICES = ["Algenib", "Charon", "Sadaltager", "Enceladus", "Achird", "Gacrux"]


def ask(model, voice):
    # only 3.8 takes the style as metadata; the older models get it as a short prompt
    part = ({"text": STORY, "speech_metadata": {"style": STYLE}} if model.startswith("gemini-3.8")
            else {"text": f"Say {STYLE}: {STORY}"})
    return requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                         headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"]}, timeout=120,
                         json={"contents": [{"role": "user", "parts": [part]}],
                               "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {
                                   "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}})


def save(answer, path):
    blobs = [p["inlineData"] for p in answer["candidates"][0]["content"]["parts"] if "inlineData" in p]
    data = b"".join(base64.b64decode(b["data"]) for b in blobs)
    if data[:4] == b"RIFF":
        open(path, "wb").write(data)
        return
    rate = re.search(r"rate=(\d+)", blobs[0].get("mimeType", ""))
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(int(rate.group(1)) if rate else 24000)
        w.writeframes(data)


os.makedirs("out", exist_ok=True)
log = open("out/log.txt", "w")
made, models = 0, list(MODELS)
for voice in VOICES:
    while models:
        r = ask(models[0], voice)
        note = "ok" if r.ok else " ".join(r.text.split())[:600]
        print(voice, models[0], r.status_code, note, file=log, flush=True)
        print(voice, models[0], r.status_code, note, flush=True)
        if r.ok:
            save(r.json(), f"out/{voice}.wav"); made += 1
            time.sleep(21)  # free tier: 3 requests a minute
            break
        models.pop(0)  # limit reached or model refused: go on with the next model
sys.exit(made < len(VOICES))
