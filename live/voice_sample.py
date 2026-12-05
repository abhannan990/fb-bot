"""Voice sample (v3): the same 30 seconds of commentary in the old voice (edge-tts) and in Gemini's voice.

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


def real_lines(n=7):
    """Real ball-by-ball commentary lines (written by ESPNcricinfo's commentators) from a recent match."""
    from live import espn
    for lg, ev, state, name, start in espn.matches():
        if state not in ("post", "in"):
            continue
        try:
            balls = espn.Match(lg, ev).load_all(max_pages=6)
        except Exception:
            continue
        picked, plain = [], []
        import json as _j
        with open(f"{OUT}/espn-ball-example.json", "w") as f:
            _j.dump(balls[-3:], f, indent=1)
        for it in balls:
            short, text = (it.get("shortText") or "").strip(), (it.get("text") or "").strip()
            if not short:
                continue
            line = f"{short}. {text}" if text and text.lower() not in short.lower() else short
            big = any(w in short.upper() for w in ("FOUR", "SIX", "OUT"))
            (picked if big else plain).append(line)
        if len(picked) >= 3:
            print(f"Lines from: {name}")
            mix = []
            for b in picked[-4:]:
                if plain:
                    mix.append(plain.pop())
                mix.append(b)
            return mix[:n]
    return []


STYLE = ("an experienced, professional international TV cricket commentator. Calm and authoritative on ordinary "
         "balls, natural lift in the voice on a four, six or wicket, never shouting, never theatrical")


def gemini_en(lines, voice):
    key = os.environ["GEMINI_API_KEY"]
    body = {"contents": [{"role": "user", "parts": [{"text": " <short pause> ".join(lines),
                                                     "speech_metadata": {"style": STYLE}}]}],
            "generationConfig": {"responseModalities": ["AUDIO"],
                                 "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}
    for model in MODELS:
        r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                          headers={"x-goog-api-key": key}, json=body, timeout=180)
        if r.ok:
            try:
                pcm, _ = _audio(r.json())
                if pcm:
                    return pcm
            except Exception as e:
                print(f"{model}: no audio ({e})")
        else:
            print(f"{model}: {r.status_code} {r.text[:300]}")
    return None


def main():
    os.makedirs(OUT, exist_ok=True)
    lines = real_lines()
    print("\n".join(lines))
    with open(f"{OUT}/english-lines.txt", "w") as f:
        f.write("\n".join(lines) + "\n")
    os.environ["LIVE_LANG"] = "en"
    import edge_tts  # noqa: F401
    from live import commentary as C
    C.CALLER = "en-GB-RyanNeural"
    pcm = C.speak_lines([(ln, False, False) for ln in lines])
    if pcm:
        save_pcm(pcm, 48000, 2, f"{OUT}/english-old-voice.mp3")
    for voice in ("Charon", "Iapetus", "Algenib"):
        pcm = gemini_en(lines, voice)
        if pcm:
            save_pcm(pcm, 24000, 1, f"{OUT}/english-{voice.lower()}.mp3")
            print(f"saved {voice}")


if __name__ == "__main__":
    main()
