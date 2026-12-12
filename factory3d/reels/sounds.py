"""Sound design: whooshes, pops, a ding, and background music.

Sound effects are synthesised with FFmpeg on first use (no licence issues).
For music, drop royalty-free tracks (e.g. from the YouTube Audio Library or Facebook's
Sound Collection, both free for monetized use) into assets/music/. Until then a soft,
self-made background pad is used so every Reel has music.
"""
import random
import subprocess
from pathlib import Path

ASSETS = Path("assets")
SFX_DIR = ASSETS / "sfx"
MUSIC_DIR = ASSETS / "music"

SFX = {
    # soft air swoosh for zooms and cuts
    "whoosh": "anoisesrc=d=0.5:c=pink:a=0.9,highpass=f=400,lowpass=f=5000,"
              "afade=t=in:d=0.22:curve=exp,afade=t=out:st=0.22:d=0.28,volume=0.7",
    # bubbly pop for text appearing
    "pop": "aevalsrc='0.8*sin(2*PI*(420+2600*t)*t)*exp(-38*t)':d=0.16:s=48000",
    # bright ding for the end card
    "ding": "aevalsrc='0.5*(sin(2*PI*1318.5*t)+0.45*sin(2*PI*2637*t)+0.2*sin(2*PI*3955*t))*exp(-4.5*t)':d=1.4:s=48000",
    # quick riser under the hook
    "riser": "aevalsrc='0.35*sin(2*PI*(200+900*t*t)*t)*min(1,t*4)*exp(-1.2*t)':d=0.9:s=48000,"
             "aecho=0.6:0.5:60:0.3",
    # deep cinematic hit for the big reveal
    "impact": "aevalsrc='0.9*sin(2*PI*(55+90*exp(-9*t))*t)*exp(-3.2*t)+0.25*random(0)*exp(-22*t)':d=1.6:s=48000,"
              "lowpass=f=2500,aecho=0.7:0.6:90:0.25",
    # short tight swish for fast cuts
    "swish": "anoisesrc=d=0.28:c=white:a=0.8,bandpass=f=2600:w=2200,"
             "afade=t=in:d=0.14:curve=exp,afade=t=out:st=0.14:d=0.14,volume=0.6",
}

# warm major-seventh chords, 4 s each, soft tremolo: a calm "kitchen" bed
_CHORDS = [(261.6, 329.6, 392.0, 493.9), (220.0, 261.6, 329.6, 392.0),
           (174.6, 220.0, 261.6, 329.6), (196.0, 246.9, 293.7, 349.2)]


def _pad_expr():
    parts = []
    for i, ch in enumerate(_CHORDS):
        tone = "+".join(f"sin(2*PI*{f}*t)" for f in ch)
        parts.append(f"between(mod(t,16),{i*4},{i*4+4})*({tone})")
    return f"0.12*({'+'.join(parts)})*(0.8+0.2*sin(2*PI*0.5*t))"


def _make(name, expr, dur=None):
    out = SFX_DIR / f"{name}.wav"
    if not out.exists():
        src = expr if dur is None else f"aevalsrc='{expr}':d={dur}:s=48000"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", src,
                        "-ac", "2", "-ar", "48000", str(out)], check=True)
    return out


def sfx_files():
    SFX_DIR.mkdir(parents=True, exist_ok=True)
    files = {n: _make(n, e) for n, e in SFX.items()}
    pad = SFX_DIR / "pad.wav"
    if not pad.exists():
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
                        "-i", f"aevalsrc='{_pad_expr()}':d=16:s=48000",
                        "-af", "lowpass=f=1800,aecho=0.8:0.7:120|240:0.35|0.2,afade=t=in:d=0.5",
                        "-ac", "2", "-ar", "48000", str(pad)], check=True)
    files["pad"] = pad
    return files


def pick_music(allow_pad=True, name=None):
    MUSIC_DIR.mkdir(parents=True, exist_ok=True)
    if name and (MUSIC_DIR / name).exists():
        return MUSIC_DIR / name
    tracks = [p for p in MUSIC_DIR.iterdir() if p.suffix.lower() in (".mp3", ".wav", ".m4a", ".aac", ".ogg")]
    if tracks:
        return random.choice(tracks)
    return sfx_files()["pad"] if allow_pad else None


def sfx_events(hook_at, callout_times, cut_times, zoom_times, end_card_at):
    """List of (sound name, time, volume)."""
    ev = [("riser", max(0.0, hook_at), 0.6), ("pop", hook_at + 0.05, 0.9)]
    ev += [("pop", t, 0.8) for t in callout_times]
    taken = [t for _, t, _ in ev]
    for t in sorted(set(round(x, 2) for x in cut_times + zoom_times)):
        if all(abs(t - u) > 0.8 for u in taken):
            ev.append(("whoosh", max(0.0, t - 0.2), 0.45))
            taken.append(t)
    ev.append(("ding", end_card_at, 0.7))
    return ev


def music_credit(track):
    """Credit line for a track: read from assets/music/credits.txt lines 'filename | credit'."""
    f = MUSIC_DIR / "credits.txt"
    if track and f.exists():
        for line in f.read_text(encoding="utf-8").splitlines():
            if "|" in line and line.split("|")[0].strip().lower() == Path(track).name.lower():
                return line.split("|", 1)[1].strip()
    return ""
