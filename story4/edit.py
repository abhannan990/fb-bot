"""Edited story4 reels (since 12 Dec, after the 0/10 edit review): every beat is its OWN voice take with planned
pauses, so a pause, a beat of silence or a single slammed word lands where the picture needs it.

Story beat keys (story3/reels/first3.json, stories with "edit": 1):
  say    str, or a list of str and pause seconds: ["Whoever hits first,", 0.4, "lives."]
  rate   voice speed for this beat (x the story's "speed")
  pre / post / min   silence before / after the voice, minimum beat length
  radio  [[line, kokoro_voice, at_s], ...] crew lines through the intercom (no narrator in that beat)
  mus    music section: drive | tension | silence | build | reveal | hit | resolve  (story4/score.py)
  hit    big impact at this time ("@word" or seconds); cut_music_at: music stops this many s before the beat ends (<0)
  sfx    [[name, at, gain, len], ...]   at = seconds into the beat or "@word" (the word's start)
  stamps [[TEXT, at, until, colour], ...] big top text; keys = words drawn yellow in the captions; fx = picture effects
Every "@word" is resolved to seconds here, so the scene code and the compose step get plain numbers.

python -m story4.edit STORY.json --timeline TL.json   -> TL.json (beats with start/dur/words) + TL.f32 (final mix)
"""
import argparse
import json
import re

import numpy as np

from explainer import voice
from story4 import sfx as SFX, score

SR = voice.SR


def _clean(w): return re.sub(r"[^a-z0-9']", "", w.lower())


def word_at(b, key, default=0.0):
    """'@word' -> seconds into the beat (start of the first word that matches); numbers pass through"""
    if key is None or isinstance(key, (int, float)): return key if key is not None else default
    if isinstance(key, str) and key.startswith('@'):
        k = _clean(key[1:])
        for w, s, e in b['words']:
            if _clean(w) == k: return round(s - b['start'], 3)
        print('word not found', key, flush=True)
        return default
    return float(key)


def narrate(story):
    base = float(story.get('speed', 1.1))
    pieces, words, t = [], [], 0.0
    tl = []
    for i, b in enumerate(story['beats']):
        start = t
        segs = b.get('say') or []
        if isinstance(segs, str): segs = [segs] if segs.strip() else []
        t += float(b.get('pre', 0.0)); bw = []
        for s in segs:
            if isinstance(s, (int, float)): t += float(s); continue
            pcm, times = voice.narrate(s, speed=base * float(b.get('rate', 1.0)))
            pcm = _trim(pcm)
            lead = _lead(pcm)
            pcm = pcm[lead:]
            pieces.append((t, pcm))
            for w, (ws, we) in zip(s.split(), times):
                bw.append([w, round(t + ws - lead / SR, 3), round(t + we - lead / SR, 3)])
            t += len(pcm) / SR
        t += float(b.get('post', 0.0))
        t = max(t, start + float(b.get('min', story.get('min_beat', 0.0))))
        tl.append(dict(b, i=i, start=round(start, 3), words=bw))
        tl[-1]['dur'] = round(t - start, 3)
    total = t
    vo = np.zeros((int(total * SR) + SR, 2), np.float32)
    for at, pcm in pieces:
        i0 = int(at * SR); vo[i0:i0 + len(pcm)] += pcm[:len(vo) - i0]
    return vo, tl, total


def _lead(pcm, th=0.01):
    """samples of silence before the first sound (each take starts exactly on its first word)"""
    a = np.abs(pcm).max(1); idx = np.argmax(a > th)
    return max(0, int(idx) - int(0.03 * SR))


def _trim(pcm, th=0.01):
    a = np.abs(pcm).max(1); nz = np.nonzero(a > th)[0]
    return pcm[:nz[-1] + int(0.08 * SR)] if len(nz) else pcm


def resolve(tl):
    """turn every '@word' time in sfx / stamps / fx / hit into seconds into the beat"""
    for b in tl:
        b['sfx'] = [[c[0], word_at(b, c[1])] + list(c[2:]) for c in b.get('sfx') or []]
        b['stamps'] = [[s[0], word_at(b, s[1])] + [word_at(b, x, None) if j == 0 else x for j, x in enumerate(s[2:])]
                       for s in b.get('stamps') or []]
        if 'hit' in b: b['hit'] = word_at(b, b['hit'])
        if 'pass' in b: b['pass'] = word_at(b, b['pass'])
        fx = b.get('fx') or {}
        if 'flash' in fx: fx['flash'] = [word_at(b, x) for x in fx['flash']]
        if 'shake' in fx: fx['shake'] = [[word_at(b, x[0]), x[1]] for x in fx['shake']]
        b['wl'] = {_clean(w): round(s - b['start'], 3) for w, s, e in reversed(b['words'])}   # word -> local start (scenes)
    return tl


def mix(vo, tl, total):
    n = len(vo)
    music = score.score(tl, total, n)
    # duck the music under the voice (fast attack, slow release) so every word is clear
    env = (np.abs(vo).max(1) > 0.015).astype(np.float32)
    k = int(0.25 * SR); env = np.convolve(env, np.ones(k) / k, mode='same')
    music *= (1 - 0.55 * np.clip(env * 2.5, 0, 1))[:, None]
    fx = np.zeros(n, np.float32)

    def add(sig, at, g):
        i = int(max(0, at) * SR)
        if i < n: fx[i:i + len(sig)] += sig[:n - i] * g

    for b in tl:
        for c in b.get('sfx') or []:
            name, off, g = c[0], float(c[1]), float(c[2])
            ln = c[3] if len(c) > 3 and isinstance(c[3], (int, float)) else max(0.2, b['dur'] - off)
            if len(c) > 3 and c[3] == 'end': ln = max(0.2, b['dur'] - off)
            try:
                sig = SFX.make(name, ln)
                if sig is None: continue
                if name == 'riser' and c[3:4] == ['end']:       # riser peaks exactly at the end of the beat
                    off = b['dur'] - len(sig) / SR
                add(sig, b['start'] + off, g)
            except Exception as e:
                print('sfx failed', name, e, flush=True)
        for line, vc, at in b.get('radio') or []:
            add(SFX.radio(line, vc), b['start'] + at, 0.75)
        if b.get('bleeps'):                                    # beeps on every bump (hull pitch turning) during this beat
            for at in b.get('bumps', []): add(SFX.make('beep', 0.12), b['start'] + at, 0.35)
    fx = np.tanh(fx * 1.1) / 1.1
    out = vo + music + fx[:, None] * np.array([1.0, 1.0], np.float32)
    f = int(SR * 0.5); out[-f:] *= np.linspace(1, 0, f)[:, None]
    pk = np.abs(out).max()
    if pk > 0.98: out *= 0.98 / pk
    return out.astype(np.float32)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('story'); ap.add_argument('--timeline', required=True)
    a = ap.parse_args()
    story = json.load(open(a.story))
    vo, tl, total = narrate(story)
    tl = resolve(tl)
    try:                                                       # bump times for the 'bleeps' beat come from the scene physics
        from story4.scenes import bumps
        for b in tl:
            if b.get('bleeps'): b['bumps'] = bumps.times(story.get('scene'), b['i'], b['dur'])
    except Exception as e:
        print('bumps skipped', e)
    audio = mix(vo, tl, total)
    json.dump({'total': total, 'lead': 0.0, 'edit': 1, 'beats': tl}, open(a.timeline, 'w'), indent=1)
    audio.astype('<f4').tofile(a.timeline.replace('.json', '.f32'))
    print('total', round(total, 2), [round(b['dur'], 2) for b in tl])


if __name__ == '__main__':
    main()
