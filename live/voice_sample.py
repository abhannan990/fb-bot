"""Voice sample: the same 30 seconds of commentary in the old voice (edge-tts) and in Gemini's voice.

python -m live.voice_sample   -> previews/voice/old.mp3, new-urdu.mp3, new-hindi.mp3 (needs GEMINI_API_KEY)
"""
import base64
import os
import subprocess
import time

import requests

from live.commentary import speak_lines

OUT = "previews/voice"
MODELS = ["gemini-3.8-flash-tts", "gemini-3.1-flash-tts-preview", "gemini-2.5-flash-preview-tts"]
VOICE = {"Caller": os.environ.get("TTS_CALLER", "Fenrir"), "Expert": os.environ.get("TTS_EXPERT", "Charon")}

# (speaker, style, Urdu, Hindi)
LINES = [
    ("Caller", "tense, low and building, like the whole stadium is holding its breath, then relieved",
     "بمراہ دوڑتے ہوئے آ رہے ہیں... بابر تیار... اور یہ... روک دی! کوئی رن نہیں۔",
     "बुमराह दौड़ते हुए आ रहे हैं... बाबर तैयार... और ये... रोक दी! कोई रन नहीं।"),
    ("Expert", "calm, thoughtful former player, warm",
     "بہت اچھی گیند تھی، آف اسٹمپ کے بالکل باہر۔ بابر کو یہاں صبر دکھانا ہوگا۔",
     "बहुत अच्छी गेंद थी, ऑफ़ स्टंप के बिल्कुल बाहर। बाबर को यहाँ सब्र दिखाना होगा।"),
    ("Caller", "starts quick and tense, rises fast, then SHOUTS with joy on the six like a live TV commentator",
     "اگلی گیند... شارٹ ہے... اور بابر نے کھینچ دیا! اوپر... اوپر... اور یہ چھکا! زبردست!",
     "अगली गेंद... शॉर्ट है... और बाबर ने खींच दिया! ऊपर... ऊपर... और ये छक्का! ज़बरदस्त!"),
    ("Expert", "laughing, delighted, excited",
     "واہ! کیا شاٹ ہے! بیک فٹ سے، بالکل آرام سے۔ یہ ہوتی ہے کلاس!",
     "वाह! क्या शॉट है! बैक फुट से, बिल्कुल आराम से। ये होती है क्लास!"),
    ("Caller", "whispering tension at first, then an explosive shout on the wicket",
     "اوور کی آخری گیند... بمراہ پھر آئے... یارکر... اور آؤٹ! بولڈ! اسٹمپس اڑ گئے!",
     "ओवर की आख़िरी गेंद... बुमराह फिर आए... यॉर्कर... और आउट! बोल्ड! स्टंप्स उड़ गए!"),
    ("Expert", "stunned, slower, disbelief",
     "اوہ... کیا گیند تھی۔ بابر کچھ نہیں کر سکے۔ میچ پلٹ گیا ہے!",
     "ओह... क्या गेंद थी। बाबर कुछ नहीं कर सके। मैच पलट गया है!"),
]


def save_pcm(pcm, rate, channels, path):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "s16le", "-ar", str(rate), "-ac", str(channels),
                    "-i", "-", "-b:a", "128k", path], input=pcm, check=True)


def _audio(j):
    parts = j["candidates"][0]["content"]["parts"]
    data = b"".join(base64.b64decode(p["inlineData"]["data"]) for p in parts if "inlineData" in p)
    mime = next((p["inlineData"].get("mimeType", "") for p in parts if "inlineData" in p), "")
    if data[:4] == b"RIFF":           # WAV: skip the header
        data = data[44:]
    return data, mime


def gemini(lang_index):
    key = os.environ["GEMINI_API_KEY"]
    speakers = [{"speaker": s, "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": v}}} for s, v in VOICE.items()]
    # newest shape: one part per turn, the style kept out of the spoken text
    body_new = {"contents": [{"role": "user", "parts": [
        {"text": ln[lang_index], "speech_metadata": {"speaker": ln[0], "style": ln[1]}} for ln in LINES]}],
        "generationConfig": {"responseModalities": ["AUDIO"],
                             "speechConfig": {"multiSpeakerVoiceConfig": {"speakerVoiceConfigs": speakers}}}}
    # older shape: directions in a prompt, the transcript after it
    script = "\n".join(f"{ln[0]}: ({ln[1]}) {ln[lang_index]}" for ln in LINES)
    body_old = {"contents": [{"parts": [{"text":
        "Read this as two live TV cricket commentators in Pakistan, fast and natural, the way real commentators "
        "talk over each other's energy. Follow the direction in brackets for each line but do not read it out.\n\n"
        + script}]}],
        "generationConfig": {"responseModalities": ["AUDIO"],
                             "speechConfig": {"multiSpeakerVoiceConfig": {"speakerVoiceConfigs": speakers}}}}
    for model in MODELS:
        for name, body in (("turns", body_new), ("prompt", body_old)):
            for attempt in range(3):
                r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                                  headers={"x-goog-api-key": key}, json=body, timeout=180)
                if r.status_code in (429, 500, 503):
                    time.sleep(15 * (attempt + 1))
                    continue
                break
            if r.ok:
                try:
                    pcm, mime = _audio(r.json())
                    if pcm:
                        print(f"Gemini voice: {model} ({name}), {mime}, {len(pcm) / 48000:.1f}s")
                        return pcm
                except Exception as e:
                    print(f"{model} {name}: no audio ({e})")
            else:
                print(f"{model} {name}: {r.status_code} {r.text[:300]}")
    return None


def main():
    os.makedirs(OUT, exist_ok=True)
    old = speak_lines([(ln[2], ln[0] == "Expert", "SHOUT" in ln[1] or "shout" in ln[1]) for ln in LINES])
    if old:
        save_pcm(old, 48000, 2, f"{OUT}/old.mp3")
        print("old voice saved")
    for idx, name in ((2, "urdu"), (3, "hindi")):
        pcm = gemini(idx)
        if pcm:
            save_pcm(pcm, 24000, 1, f"{OUT}/new-{name}.mp3")
            print(f"new voice ({name}) saved")


if __name__ == "__main__":
    main()
