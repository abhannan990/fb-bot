"""WITNESS voice track: python -m witness.voice witness/<story>/script.json OUT_DIR
Kokoro-82M (Apache 2.0) narrator + one voice per character, radio/PA filters, pauses between lines.
A line with "emo" (0.25-1.0) is spoken by Chatterbox (witness/emo_tts.py, venv python in $EMO_PY) cloned from a calm Kokoro
clip of the same character, so voices stay the same people but can panic and shout. "at" pins a line's start time (s).
Writes OUT_DIR/voice.wav (24 kHz mono) and OUT_DIR/timeline.json (each line's start/end + word times)."""
import json, os, subprocess, sys
import numpy as np, soundfile as sf
from kokoro import KPipeline

SR = 24000


def fx(audio, chain, tmp):
    a, b = tmp + '_in.wav', tmp + '_out.wav'
    sf.write(a, audio, SR)
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', a, '-af', chain, '-ar', str(SR), '-ac', '1', b], check=True)
    out, _ = sf.read(b, dtype='float32')
    return out


REF_TEXT = ("This is the flight deck. We're cruising at thirty-seven thousand feet over the Indian Ocean, and everything "
            "looks normal tonight. The passengers are asleep, the weather is calm, and we expect to land in Perth on time.")


def kokoro(pipes, S, who, text):
    lang, voice, speed = S['voices'][who]
    p = pipes.setdefault(lang, KPipeline(lang_code=lang, repo_id='hexgrad/Kokoro-82M'))
    return p(text, voice=voice, speed=speed)


def emo_lines(S, pipes, out):
    """render every "emo" line with Chatterbox in one batch -> {line id: float32 audio at SR}"""
    em = [ln for ln in S['lines'] if ln.get('emo')]
    if not em: return {}
    jobs = []
    for who in sorted({ln['who'] for ln in em}):
        ref = os.path.join(out, f'ref_{who}.wav')
        a = np.concatenate([(r.audio.numpy() if hasattr(r.audio, 'numpy') else np.asarray(r.audio)).astype(np.float32)
                            for r in kokoro(pipes, S, who, REF_TEXT)])
        sf.write(ref, a, SR)
    for ln in em:
        jobs.append({'text': ln['text'], 'ref': os.path.join(out, f"ref_{ln['who']}.wav"), 'emo': ln['emo'],
                     'cfg': ln.get('cfg', 0.3), 'seed': ln.get('seed', 7), 'out': os.path.join(out, f"emo_{ln['id']}.wav")})
    jp = os.path.join(out, 'emo_jobs.json'); json.dump(jobs, open(jp, 'w'), indent=1)
    here = os.path.dirname(os.path.abspath(__file__))
    subprocess.run([os.environ.get('EMO_PY', sys.executable), os.path.join(here, 'emo_tts.py'), jp], check=True)
    res = {}
    for ln, j in zip(em, jobs):
        b = j['out'][:-4] + '_24k.wav'
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', j['out'], '-af',
                        'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse',
                        '-ar', str(SR), '-ac', '1', b], check=True)
        res[ln['id']], _ = sf.read(b, dtype='float32')
    return res


def main(spath, out):
    os.makedirs(out, exist_ok=True)
    S = json.load(open(spath)); pipes = {}; track = []; t = 0.0; tl = []
    EMO = emo_lines(S, pipes, out)
    for ln in S['lines']:
        pre = ln.get('pre', 0.0)
        if 'at' in ln: pre = max(0.0, ln['at'] - t)
        if pre: track.append(np.zeros(int(SR * pre), np.float32)); t += pre
        chunks, words, off = [], [], 0.0
        if ln['id'] in EMO:          # no word times from Chatterbox: spread the words over the line by length
            a = EMO[ln['id']]; chunks.append(a); d = len(a) / SR; ws = ln['text'].split(); tot = sum(len(w) + 1 for w in ws); c = 0
            for w in ws:
                words.append({'w': w, 's': round(t + d * c / tot, 3), 'e': round(t + d * (c + len(w)) / tot, 3)}); c += len(w) + 1
        for r in ([] if ln['id'] in EMO else kokoro(pipes, S, ln['who'], ln['text'])):
            a = r.audio.numpy() if hasattr(r.audio, 'numpy') else np.asarray(r.audio)
            for tok in (getattr(r, 'tokens', None) or []):
                if getattr(tok, 'start_ts', None) is not None and tok.text.strip():
                    words.append({'w': tok.text, 's': round(t + off + tok.start_ts, 3), 'e': round(t + off + (tok.end_ts or tok.start_ts), 3)})
            chunks.append(a.astype(np.float32)); off += len(a) / SR
        audio = np.concatenate(chunks)
        if ln.get('fx'): audio = fx(audio, S['fx'][ln['fx']], os.path.join(out, 'tmp'))
        dur = len(audio) / SR
        tl.append({'id': ln['id'], 'who': ln['who'], 'text': ln['text'], 'start': round(t, 3), 'end': round(t + dur, 3), 'words': words})
        track.append(audio); t += dur
        post = ln.get('post', 1.0); track.append(np.zeros(int(SR * post), np.float32)); t += post
        print(f"{ln['id']:4s} {ln['who']:9s} {tl[-1]['start']:7.2f}-{tl[-1]['end']:7.2f}", flush=True)
    if S.get('duration') and t < S['duration']:          # keep the film length when lines are pinned with "at"
        track.append(np.zeros(int(SR * (S['duration'] - t)), np.float32)); t = S['duration']
    sf.write(os.path.join(out, 'voice.wav'), np.concatenate(track), SR)
    sf.write(os.path.join(out, 'voice.flac'), np.concatenate(track), SR)
    json.dump({'duration': round(t, 3), 'lines': tl}, open(os.path.join(out, 'timeline.json'), 'w'), indent=1)
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', os.path.join(out, 'voice.wav'), '-af', 'loudnorm=I=-16:TP=-1.5', '-b:a', '160k', os.path.join(out, 'voice.mp3')], check=True)
    for f in ('tmp_in.wav', 'tmp_out.wav'):
        try: os.remove(os.path.join(out, f))
        except OSError: pass
    print('total', round(t, 1), 's', flush=True)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
