"""WITNESS voice track: python -m witness.voice witness/<story>/script.json OUT_DIR
Kokoro-82M (Apache 2.0) narrator + one voice per character, radio/PA filters, pauses between lines.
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


def main(spath, out):
    os.makedirs(out, exist_ok=True)
    S = json.load(open(spath)); pipes = {}; track = []; t = 0.0; tl = []
    for ln in S['lines']:
        lang, voice, speed = S['voices'][ln['who']]
        p = pipes.setdefault(lang, KPipeline(lang_code=lang, repo_id='hexgrad/Kokoro-82M'))
        pre = ln.get('pre', 0.0)
        if pre: track.append(np.zeros(int(SR * pre), np.float32)); t += pre
        chunks, words, off = [], [], 0.0
        for r in p(ln['text'], voice=voice, speed=speed):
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
