"""Narrator voice 25 for every channel (picked by abdul 23 Dec 2026): VoxCPM2 (Apache 2.0) with the sound of voice 22, film narrator delivery.
python -m witness.voice25 WEIGHTS_DIR witness/<story>/script25.json OUT_DIR   (runs on a Linux runner: witness-voice25.yml)

The whole script is read in ONE take, so the story flows from line to line; the take is then cut into the script's lines.
script25.json = the same fields as script22.json (lines with id, who, text, at, pre, post; "style" is ignored). Differences:
  "post" / "pre"                the pause after / before a line; never shorter than the pause the narrator made. Without them the narrator's own pause stays
  "at"                          earliest start of a line, as before
  "speed": 1.08                 fixed speed; without it every reel gets the same words per second
  "fit_to": "<timeline.json>"   re-voice a finished reel: every line goes on the old line's start time and length
  line "say"                    respelled text for the voice; needed when "text" has digits ("nineteen forty five" for "1945")
Every word is checked with speech recognition; a take with a wrong word is recorded again (up to 5 seeds, best one kept).
Writes OUT_DIR/voice.flac + voice.mp3 + timeline.json (24 kHz mono, same shape as witness/voice22.py, word times measured) and lines/<id>.wav."""
import difflib, json, re, subprocess, sys, time
from pathlib import Path

import numpy as np
import soundfile as sf

from witness.voice22 import SR, ffmpeg, heard, resample16, word_times
from witness.voice22 import plain as words_only

STYLE = "(film documentary narrator, confident and dramatic, firm steady delivery)"
REF = Path(__file__).with_name("voice25_ref.wav")
SEEDS = (2, 5, 11, 42, 7)
# VOICE=31 (picked by abdul 24 Dec): Qwen3-TTS 1.7B Base (Apache 2.0) copies sample 31 (the British
# history narrator Qwen designed in audio-round8), so every take keeps that sound. WEIGHTS_DIR is not used then.
# The clip has no stops inside its sentences: he copies the rhythm of the clip, and the first one made him hesitate.
QWEN = __import__("os").environ.get("VOICE") == "31"
REF31 = Path(__file__).with_name("voice31_ref.wav")
REF31_TEXT = ("In eighteen seventy three, Frank Woolworth worked three months for free, just to get a job in a shop. His boss said he was too green to sell. "
              "Then the shop tried a table where everything cost five cents. It was a hit. So he opened his own five cent store. Within months, it failed. "
              "He tried again in Lancaster. On the first day, he sold a hundred and twenty eight dollars. "
              "Thirty four years later, he built the tallest building in the world. And he paid for all of it, thirteen and a half million dollars, in cash.")
PACE = 3.4          # words per second of the sample abdul picked
LOUDNESS = -16      # LUFS of voice.flac
STOPS_OK = 0        # voice 31: a take with more stops inside sentences is recorded again
SAME_MAN = 1.5      # voice 31: a take this many semitones higher or lower sounds like another man, record it again
MAX_WORDS = 120     # longer scripts are read in parts of about 40 s, split between lines
HOP = SR // 100
BEGAN, RETAKE_UNTIL = time.time(), 45 * 60     # no more retakes after 45 minutes, so a long script still finishes
ENDS = "silenceremove=start_periods=1:start_threshold=-42dB,areverse,silenceremove=start_periods=1:start_threshold=-42dB,areverse"
PAUSES = "silenceremove=stop_periods=-1:stop_duration=0.3:stop_silence=0.3:stop_threshold=-42dB"


ORDINALS = set("""third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth thirteenth fourteenth fifteenth sixteenth seventeenth
eighteenth nineteenth twentieth thirtieth""".split())


def american(word):
    """one spelling for armour/armor, sulphur/sulfur, metres/meters, realised/realized (used on both sides, so it only has to be the same)"""
    word = re.sub(r"our(?=s?$|ed$)", "or", word.replace("ph", "f"))
    return re.sub(r"is(?=e[sd]?$|ing$)", "iz", re.sub(r"(?<=[^aeiou])re(?=s?$)", "er", word))


def plain(text):
    """words_only, and a whole amount is one '#' too, because the recogniser writes 'a hundred and twenty eight dollars' as $128"""
    said = " ".join("#" if w in ORDINALS else american(w) for w in words_only(text))
    said = re.sub(r"(?<!\S)(?:a )?#(?: and a half| and| point| #)*(?: dollars| percent)?(?!\S)", "#", said)
    return re.sub(r"#(?: #)+", "#", said).split()       # "$128. 34 years": two amounts side by side


def differences(want, got):
    """where the take differs from the script; "Panzer Faust" is Panzerfaust, and a long name may be spelled a little differently"""
    out = []
    for op, a, b, c, d in difflib.SequenceMatcher(None, want, got, autojunk=False).get_opcodes():
        x, y = "".join(want[a:b]), "".join(got[c:d])
        near = len(x) >= 8 and b - a == 1 and difflib.SequenceMatcher(None, x, y).ratio() >= 0.75
        if op != "equal" and x != y and not near:
            out.append(f"{' '.join(want[a:b]) or '-'} -> {' '.join(got[c:d]) or '-'}")
    return out


def spoken(line):
    return line.get("say", line["text"])


def parts(lines):
    """the script in parts of at most about MAX_WORDS, evenly long, split between lines"""
    total = sum(len(spoken(l).split()) for l in lines)
    size, out, count = total / -(-total // MAX_WORDS), [[]], 0
    for line in lines:
        if out[-1] and count >= size * len(out):
            out.append([])
        out[-1].append(line)
        count += len(spoken(line).split())
    return out


class Aligner:
    """times of known words in a recording"""

    def __init__(self):
        from transformers import Wav2Vec2ForCTC, Wav2Vec2CTCTokenizer
        name = "facebook/wav2vec2-base-960h"
        self.model, self.vocab = Wav2Vec2ForCTC.from_pretrained(name).eval(), Wav2Vec2CTCTokenizer.from_pretrained(name).get_vocab()

    def __call__(self, audio, words):
        """-> [(start, end, score 0-1)] for every word"""
        import torch
        from torchaudio.functional import forced_align, merge_tokens
        x = torch.from_numpy(resample16(audio))
        with torch.inference_mode():
            logp = self.model(((x - x.mean()) / (x.std() + 1e-7))[None]).logits.log_softmax(-1)
        letters = [re.sub(r"[^A-Z']", "", w.upper().replace("’", "'")) for w in words]
        ids, owner = [], []
        for i, word in enumerate(letters):
            for c in word + "|":
                ids.append(self.vocab[c])
                owner.append(i if c != "|" else -1)
        path, score = forced_align(logp, torch.tensor([ids]), blank=self.vocab["<pad>"])
        spans, sec = merge_tokens(path[0], score[0].exp(), blank=self.vocab["<pad>"]), len(audio) / SR / logp.shape[1]
        out, last = [], 0.0
        for i in range(len(words)):
            mine = [s for s, o in zip(spans, owner) if o == i]
            if mine:
                last = mine[-1].end * sec
            out.append((mine[0].start * sec, last, float(np.mean([s.score for s in mine]))) if mine else (last, last, 1.0))
        return out


def level(audio):
    """loudness of every 10 ms in dB"""
    n = len(audio) // HOP
    return 10 * np.log10((audio[:n * HOP].reshape(n, HOP) ** 2).mean(1) + 1e-12)


def hesitations(audio, words, times):
    """stops of 0.13 s or more between two words with no punctuation: ["three_hundred 0.46", ...]"""
    db, out = level(audio), []
    quiet = db < np.percentile(db, 90) - 26
    for word, after, one, two in zip(words, words[1:], times, times[1:]):
        if word.rstrip("\"'”’)")[-1:] in tuple(".,;:!?…-–—"):
            continue
        run = longest = 0
        for q in quiet[int((one[0] + one[1]) * 50):int((two[0] + two[1]) * 50)]:
            run = run + 1 if q else 0
            longest = max(longest, run)
        if longest >= 13:
            out.append(f"{word}_{after} {longest / 100:.2f}")
    return out


def pitch(audio):
    """the middle pitch of the voice in Hz"""
    x, found = resample16(audio), []
    for i in range(0, len(x) - 1024, 320):
        w = x[i:i + 1024] * np.hanning(1024)
        if (w ** 2).mean() > 1e-5:
            r = np.fft.irfft(np.abs(np.fft.rfft(w, 4096)) ** 2)[:267]
            k = 53 + int(r[53:].argmax())       # 60 to 300 Hz
            if r[k] > 0.5 * r[0]:
                found.append(16000 / k)
    return float(np.median(found))


def record(model, asr, lines, folder, name, align=None):
    """one take of these lines -> (audio with long pauses cut, differences to the script)
    with align, the takes are also compared for stops inside a sentence and the smoothest right one is kept"""
    import torch
    text, best, seen = " ".join(spoken(l) for l in lines), None, set()
    want = plain(" ".join(l["text"] for l in lines))
    for seed in SEEDS:
        path = folder / f"{name}_{seed}.wav"
        if not path.exists():
            torch.manual_seed(seed)
            if QWEN:
                wavs, sr = model().generate_voice_clone(text=text, language="English", ref_audio=str(REF31), ref_text=REF31_TEXT)
                sf.write(path, wavs[0], sr)
            else:
                sf.write(path, model().generate(text=STYLE + text, reference_wav_path=str(REF), cfg_value=2.0, inference_timesteps=10),
                         model().tts_model.sample_rate)
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-af", f"aresample={SR},{ENDS},{PAUSES}", "-f", "f32le", "-ac", "1", "-"],
                             capture_output=True, check=True).stdout
        audio = np.frombuffer(raw, np.float32).copy()
        said = " ".join(w.word.strip() for w in heard(asr, audio))
        diff = differences(want, plain(said))
        stops = hesitations(audio, text.split(), align(audio, text.split())) if align else []
        drift = abs(12 * np.log2(pitch(audio) / pitch(sf.read(REF31, dtype="float32")[0]))) if align else 0      # semitones away from sample 31
        other = drift > SAME_MAN
        print(f"take {name} seed {seed}: {len(audio) / SR:.1f}s, {len(diff)} differences {diff}, {len(stops)} stops {stops}, pitch {drift:.1f} semitones off\n  heard: {said}", flush=True)
        if best is None or (len(diff), other, len(stops), drift) < (len(best[1]), *best[2:]):
            best = (audio, diff, other, len(stops), drift)
        if time.time() - BEGAN > RETAKE_UNTIL or set(diff) <= seen and len(stops) <= STOPS_OK and not other:       # all right, or heard the same way twice: that is spelling (sulphur/sulfur) or needs "say", not a new take
            break
        seen |= set(diff)
    return best[:2]


def split(audio, lines, align):
    """-> for every line (audio with the pauses around it, speech start, speech end, word times); times are inside that audio"""
    words = [spoken(l).split() for l in lines]
    times, db = align(audio, [w for ws in words for w in ws]), level(audio)
    loud, cuts, k, rows = db > max(db.max() - 45, -55), [0], 0, []
    for ws in words[:-1]:
        k += len(ws)
        a, b = int(times[k - 1][1] * 100), max(int(times[k][0] * 100), int(times[k - 1][1] * 100) + 3)
        quiet = np.convolve(db, np.ones(3) / 3, "same")[a:b + 1]
        still = np.flatnonzero(quiet <= quiet.min() + 3)
        cuts.append((a + int(still[len(still) // 2])) * HOP)
    cuts.append(len(audio))
    k = 0
    for line, ws, a, b in zip(lines, words, cuts, cuts[1:]):
        on = np.flatnonzero(loud[a // HOP:b // HOP])
        start, end = on[0] / 100, (on[-1] + 1) / 100
        mine = [(min(max(s - a / SR, start), end), min(max(e - a / SR, start), end), p) for s, e, p in times[k:k + len(ws)]]
        k += len(ws)
        shown = line["text"].split()
        if len(shown) == len(ws):
            stamps = [{"w": w, "s": s, "e": e} for w, (s, e, _) in zip(shown, mine)]
        else:
            stamps = word_times(line["text"], start, end - start)
        rows.append({"line": line, "audio": audio[a:b], "start": start, "end": end, "words": stamps,
                     "unclear": [f"{w} {p:.2f}" for w, (_, _, p) in zip(ws, mine) if p < 0.5]})
    return rows


def main(weights, script_path, out_dir):
    from faster_whisper import WhisperModel

    out = Path(out_dir).resolve()
    (out / "takes").mkdir(parents=True, exist_ok=True)
    (out / "lines").mkdir(exist_ok=True)
    script = json.loads(Path(script_path).read_text())
    lines = script["lines"]
    digits = [l["id"] for l in lines if re.search(r"\d", spoken(l))]
    if digits:
        raise SystemExit(f"digits in {digits}: add \"say\" to these lines with the numbers written as words")
    old = json.loads(Path(script["fit_to"]).read_text()) if script.get("fit_to") else None
    was = {l["id"]: l for l in old["lines"]} if old else {}
    cache = []

    def model():
        if not cache and QWEN:
            import torch
            from qwen_tts import Qwen3TTSModel
            cache.append(Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", device_map="cpu", dtype=torch.float32))
        if not cache:
            from voxcpm import VoxCPM
            cache.append(VoxCPM.from_pretrained(weights, load_denoiser=False, optimize=False))
        return cache[0]

    asr, align, rows, wrong = WhisperModel("medium.en", device="cpu", compute_type="int8"), Aligner(), [], []
    for n, part in enumerate(parts(lines)):
        audio, diff = record(model, asr, part, out / "takes", f"p{n + 1}", align if QWEN else None)
        wrong += diff
        speed = 1.0 if old else script.get("speed") or min(1.15, max(1.0, PACE * len(audio) / SR / sum(len(spoken(l).split()) for l in part)))
        audio = ffmpeg(audio, f"atempo={speed:.4f}")
        print(f"part {n + 1}: speed {speed:.3f}")
        rows += split(np.concatenate([audio, np.zeros(int(SR * 0.3), np.float32)]), part, align)

    track, timeline, t, spoke, pause = [], [], 0.0, 0.0, 0.0      # t = written so far, spoke = end of the last word
    for row in rows:
        line, audio, start, end, words, late = row["line"], row["audio"], row["start"], row["end"], row["words"], ""
        if old:
            goal = was[line["id"]]
            a, b = max(0, start - 0.03), min(len(audio) / SR, end + 0.06)
            speed = min(1.2, max(0.94, (end - start) / (goal["end"] - goal["start"])))
            audio = ffmpeg(audio[int(a * SR):int(b * SR)], f"atempo={speed:.4f}")
            words = [{**w, "s": (w["s"] - a) / speed, "e": (w["e"] - a) / speed} for w in words]
            start, end = (start - a) / speed, (end - a) / speed
            begin = goal["start"]
            if begin + end - start > goal["end"] + 0.1:
                late = f"  LATE {begin + end - start - goal['end']:.2f}s"
        else:
            begin = line["at"] if "at" in line else spoke + pause + line.get("pre", 0.0)
            begin = max(begin, spoke + pause)
        gap = max(0.0, begin - start - t)
        track += [np.zeros(round(gap * SR), np.float32), audio]
        t += gap
        timeline.append({"id": line["id"], "who": line["who"], "text": line["text"], "start": round(t + start, 3), "end": round(t + end, 3),
                         "words": [{"w": w["w"], "s": round(t + w["s"], 3), "e": round(t + w["e"], 3)} for w in words]})
        sf.write(out / "lines" / f"{line['id']}.wav", audio[int(start * SR):int(end * SR)], SR)
        spoke, pause = t + end, line.get("post", 0.0)
        t += len(audio) / SR
        print(f"{line['id']:4s} {timeline[-1]['start']:7.2f}-{spoke:7.2f}{late}  unclear: {', '.join(row['unclear']) or 'none'}", flush=True)
    end = old["duration"] if old else max(spoke + pause, script.get("duration", 0))
    if end > t:
        track.append(np.zeros(round(SR * (end - t)), np.float32))
    voice = np.concatenate(track)
    if not old:
        voice = voice[:round(SR * end)]
    log = subprocess.run(["ffmpeg", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", "ebur128", "-f", "null", "-"],
                         input=voice.tobytes(), capture_output=True, check=True).stderr.decode()
    gain = LOUDNESS - float(re.findall(r"I:\s+(-?[\d.]+) LUFS", log)[-1])
    voice = ffmpeg(voice, f"volume={gain:.2f}dB,alimiter=limit=0.84:level=0:latency=1")
    sf.write(out / "voice.flac", voice, SR)
    (out / "timeline.json").write_text(json.dumps({"duration": round(len(voice) / SR, 3), "lines": timeline}, indent=1))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out / "voice.flac"), "-b:a", "160k", str(out / "voice.mp3")], check=True)
    numbers = [l["id"] for l in lines if "#" in plain(l["text"])]
    if numbers:
        print("NUMBERS are not checked, read what was heard above for:", ", ".join(numbers))
    print("WRONG WORDS:", "; ".join(wrong) if wrong else "none, every word matched")


if __name__ == "__main__":
    main(*sys.argv[1:4])
