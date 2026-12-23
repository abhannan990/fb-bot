"""Narrator voice 22 for every channel (picked by abdul 23 Dec 2026): Caramel-2 (Apache 2.0), voice caramel-2-male, style serious.
python -m witness.voice22 CARAMEL_DIR witness/<story>/script22.json OUT_DIR   (runs on a Mac runner: witness-voice22.yml)

script22.json = the same fields as script.json (lines with id, who, text, at, pre, post; "voices" and "emo" are ignored). Extra, optional:
  "speed": 1.08                 how much faster than the raw voice (1.08 = our reel pace)
  "fit_to": "<timeline.json>"   re-voice a finished reel: every line goes on the old line's start time and length
  line "say"                    respelled text for the voice when it says a word wrong ("woar" for "wore"); captions keep "text"
  line "style"                  tone of that line: serious (default), normal, thinking, happy, excited or shout
Every line is checked with speech recognition; a line with a wrong word is recorded again (4 seeds, best one kept).
Writes OUT_DIR/voice.flac + voice.mp3 + timeline.json (24 kHz mono, same shape as witness/voice.py) and lines/<id>.wav."""
import difflib, json, os, re, subprocess, sys
from pathlib import Path

import numpy as np
import soundfile as sf

SR = 24000
VOICE, STYLE = "caramel-2-male", "serious"
NUMBERS = set("""zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen
nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand million billion""".split())


def plain(text):
    """words without punctuation; every number becomes one '#', because the recogniser writes 'nineteen forty-five' as 1945"""
    out = []
    for w in re.sub(r"[^a-z0-9 ]", " ", re.sub(r"['’,](?=\w)", "", text.lower())).split():
        w = "#" if w in NUMBERS or w[0].isdigit() else w
        if w != "#" or out[-1:] != ["#"]:
            out.append(w)
    return out


def ffmpeg(audio, chain):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", chain,
                          "-f", "f32le", "-ar", str(SR), "-ac", "1", "-"], input=audio.astype(np.float32).tobytes(),
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def load(path):
    """a take as 24 kHz mono with the silence at both ends cut"""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-af",
                          "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse",
                          "-f", "f32le", "-ar", str(SR), "-ac", "1", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def heard(asr, audio):
    segments, _ = asr.transcribe(resample16(audio), language="en", word_timestamps=True)
    return [w for s in segments for w in s.words]


def resample16(audio):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-f", "f32le", "-ar", "16000", "-"],
                         input=audio.astype(np.float32).tobytes(), capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def record(engine, asr, line, folder, want=None):
    """-> (audio, match 0-1, what was heard); stops at the first take with every word right (and, with want, about that many seconds)"""
    best = None
    for seed in (697, 11, 42, 5):
        path = folder / f"{line['id']}_{seed}.wav"
        engine.generate(line.get("say", line["text"]), voice=VOICE, style=line.get("style", STYLE), seed=seed, best_of=4, output=path)
        audio = load(path)
        said = " ".join(w.word.strip() for w in heard(asr, audio))
        match = difflib.SequenceMatcher(None, plain(line["text"]), plain(said)).ratio()
        off = abs(np.log(len(audio) / SR / want)) if want else 0
        if best is None or (match, -off) > (best[1], -best[3]):
            best = (audio, match, said, off)
        if match == 1 and off < 0.12:
            break
    return best[:3]


def word_times(text, start, length):
    """same spread as witness/voice.py: words share the line by their length"""
    words = text.split()
    total, done, out = sum(len(w) + 1 for w in words), 0, []
    for w in words:
        out.append({"w": w, "s": round(start + length * done / total, 3), "e": round(start + length * (done + len(w)) / total, 3)})
        done += len(w) + 1
    return out


def main(caramel_dir, script_path, out_dir):
    sys.path.insert(0, str(Path(caramel_dir).resolve()))
    from caramel import STYLES, CaramelEngine
    from faster_whisper import WhisperModel

    out = Path(out_dir).resolve()
    (out / "takes").mkdir(parents=True, exist_ok=True)
    (out / "lines").mkdir(exist_ok=True)
    script = json.loads(Path(script_path).read_text())
    old = {l["id"]: l for l in json.loads(Path(script["fit_to"]).read_text())["lines"]} if script.get("fit_to") else {}
    unknown = {l["style"] for l in script["lines"] if "style" in l} - set(STYLES)
    if unknown:
        raise SystemExit(f"unknown style {sorted(unknown)}, use one of {sorted(STYLES)}")
    engine, asr = CaramelEngine(), WhisperModel("medium.en", device="cpu", compute_type="int8")

    track, timeline, t, wrong = [], [], 0.0, []
    for line in script["lines"]:
        was = old.get(line["id"])
        audio, match, said = record(engine, asr, line, out / "takes", was["end"] - was["start"] if was else None)
        speed = script.get("speed", 1.08)
        if was:
            speed = min(1.2, max(0.94, len(audio) / SR / (was["end"] - was["start"])))
        audio = ffmpeg(audio, f"atempo={speed:.4f}")
        start = old[line["id"]]["start"] if old else line["at"] if "at" in line else t + line.get("pre", 0.0)
        if start > t:
            track.append(np.zeros(int(SR * (start - t)), np.float32))
            t = start
        length = len(audio) / SR
        timeline.append({"id": line["id"], "who": line["who"], "text": line["text"], "start": round(t, 3), "end": round(t + length, 3),
                         "words": word_times(line["text"], t, length)})
        sf.write(out / "lines" / f"{line['id']}.wav", audio, SR)
        track.append(audio)
        t += length
        late = f"  LATE {t - was['end']:.2f}s" if old and t - was["end"] > 0.1 else ""
        print(f"{line['id']:4s} {timeline[-1]['start']:7.2f}-{t:7.2f} {line.get('style', STYLE)} speed {speed:.2f} match {match:.2f}{late}  {said}", flush=True)
        if match < 1:
            wrong.append(line["id"])
        if not old:
            post = line.get("post", 1.0)
            track.append(np.zeros(int(SR * post), np.float32))
            t += post
    end = json.loads(Path(script["fit_to"]).read_text())["duration"] if old else script.get("duration", 0)
    if end > t:
        track.append(np.zeros(int(SR * (end - t)), np.float32))
        t = end
    voice = np.concatenate(track)
    sf.write(out / "voice.flac", voice, SR)
    (out / "timeline.json").write_text(json.dumps({"duration": round(t, 3), "lines": timeline}, indent=1))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out / "voice.flac"), "-af", "loudnorm=I=-16:TP=-1.5", "-b:a", "160k", str(out / "voice.mp3")], check=True)
    numbers = [l["id"] for l in script["lines"] if "#" in plain(l["text"])]
    if numbers:
        print("NUMBERS are not checked, read what was heard above for:", ", ".join(numbers))
    print("CHECK BY EAR OR ASR:", ", ".join(wrong) if wrong else "none, every word matched")


if __name__ == "__main__":
    main(*sys.argv[1:4])
