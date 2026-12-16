#!/usr/bin/env python3
"""Pre-post quality gate for Shorts. Checks EVERY frame of a reel and blocks it if it fails.

usage: python3 tools/reelcheck.py REEL.mp4 [--sheet out.jpg] [--json out.json] [--strict]
exit 0 = PASS, 1 = FAIL (reasons printed), 2 = could not read.

What it measures (per frame, full 1080x1920 decode):
  res      - log10 of spectral energy in the top band (72-95% of Nyquist) vs the middle band. A frame
             rendered at 720p (or a 352x640 AI clip) and upscaled to 1080p has almost nothing up there
             (about -1.2 to -1.8); a real 1080x1920 render sits about -0.6 to -0.9 even after x264 crf 18.
  sharp    - Laplacian variance at phone size (360x640): edges a viewer can actually see.
  luma     - mean brightness; p95 brightness (dark shots where nothing is lit).
  noise    - grain/fireflies in flat areas (render noise, heavy film grain).
  motion   - mean change vs previous frame (still shots, freezes, first-second hook).
  cut      - shot changes (histogram jump) -> average shot length.
  flicker  - brightness jumps without a cut.
  ui_text  - bright/dark text-like edges inside the zones the Shorts player covers
             (bottom 17% = title/channel/music bar, right 13% from 45%-90% = like/comment buttons).
Audio: integrated loudness (target -14 LUFS) and silence in the first 0.5 s.
"""
import argparse, json, math, os, shutil, subprocess, sys
import numpy as np
import cv2

# thresholds (tuned on the 16 Dec audit of 24 posted reels; see research/reelcheck.md)
T = dict(
    res_min=-1.05,       # median spectral top-band ratio; below = upscaled/soft (see res above)
    soft_frac=0.35,      # FAIL if more than this share of sampled frames is upscaled-soft
    dark_luma=48, dark_p95=125, dark_frac=0.20,
    black_luma=10, black_run_s=0.12,
    noise_max=4.0, noisy_frac=0.25,
    still_motion=0.35, still_run_s=1.6,   # no motion for this long = frozen/still shot
    first_motion=2.0,    # first 1.0 s must move/cut (hook)
    shot_max_s=3.0,      # WARN: average shot length (histogram cuts only; same-set angle cuts are missed)
    flicker=18.0,
    ui_text_frac=0.15,   # bottom zone starts at 77% height (Shorts title/channel/description), right 13% buttons
    lufs_lo=-17.0, lufs_hi=-11.0,
    dur_min=0.0, dur_max=35.0,   # 16 Dec: explainers 18-35 s (complete story first); story profile 55-90 s
)


REQUIRE_REVIEW = True   # --no-review to skip (local checks while building)

# lab physics/race sims: one continuous shot on a dark background is the format, so relax those rules
PROFILES = dict(sim=dict(clip=False, dark_frac=1.01, still_run_s=4.0, first_motion=0.6, shot_max_s=999, dur_max=60.0),
                story=dict(dur_min=55.0, dur_max=90.0, shot_max_s=3.5),
                # wide 16:9 long videos (Military, 16 Dec): no Shorts UI zones, 5-15 min, slower edit allowed
                long=dict(dur_min=300.0, dur_max=900.0, shot_max_s=8.0, first_motion=0.0, ui_text_frac=1.01, wide=True))


def frames(path):
    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    while True:
        ok, f = cap.read()
        if not ok:
            break
        yield fps, f
    cap.release()


def text_lines(g):
    """find lines of text in a 360x640 grey frame: >= 5 letter-sized blobs side by side on one baseline.
    Long strokes (panel borders, horizons, table edges) are ignored. Returns [(x0, x1, y_center)]."""
    k = np.ones((9, 9), np.uint8); lines = []
    for op in (cv2.MORPH_TOPHAT, cv2.MORPH_BLACKHAT):     # light text and dark text, separately (outlines would merge them)
        lines += _lines((cv2.morphologyEx(g, op, k) > 60).astype(np.uint8))
    # crowds, brick walls and grids make stacks of fake "lines" a few px apart: drop any line with 2+ others within 15 px
    uniq = []
    for l in sorted(lines, key=lambda l: l[0] - l[1]):          # longest first; drop near-duplicates (light + dark pass)
        if not any(abs(u[2] - l[2]) < 5 and l[0] < u[1] and u[0] < l[1] for u in uniq):
            uniq.append(l)
    return [l for l in uniq if sum(abs(o[2] - l[2]) < 15 and o is not l for o in uniq) < 3]


def _lines(m):
    n, _, st, cen = cv2.connectedComponentsWithStats(m, connectivity=8)
    ch = [(x, y, w, h) for x, y, w, h, a in st[1:] if 4 <= h <= 30 and w <= 30 and a >= 8]
    ch.sort(key=lambda c: c[1] + c[3] / 2)
    lines, used = [], [False] * len(ch)
    for i, (x, y, w, h) in enumerate(ch):
        if used[i]:
            continue
        cy = y + h / 2
        grp = [j for j in range(i, len(ch)) if not used[j] and abs(ch[j][1] + ch[j][3] / 2 - cy) < 5 and abs(ch[j][3] - h) < 8]
        xs = sorted((ch[j][0], ch[j][0] + ch[j][2]) for j in grp)
        # letters of one line sit close together (gaps < 22 px at phone size)
        runs, cur = [], [xs[0]]
        for a, b in zip(xs, xs[1:]):
            if b[0] - a[0] < 22:
                cur.append(b)
            else:
                runs.append(cur); cur = [b]
        runs.append(cur)
        for r in runs:
            if len(r) >= 5:
                lines.append((r[0][0], max(e for _, e in r), cy))
        for j in grp:
            used[j] = True
    return lines


def edge_cut(g):
    """True if a line of text runs off the left or right edge of the frame (cut-off words/banners)."""
    H, W = g.shape
    return any(x0 <= 1 or x1 >= W - 1 for x0, x1, cy in text_lines(g))


def ui_hit(g):
    """True if a text line sits where the Shorts player draws its own UI: bottom zone from 77 % height
    (title, channel, description, music), or the right button column (x > 87 %, 45-90 % height)."""
    H, W = g.shape
    for x0, x1, cy in text_lines(g):
        if cy > H * 0.77 and cy < H * 0.97:
            return True
        if x1 > W * 0.87 and H * 0.45 < cy < H * 0.90:
            return True
    return False


def hf_ratio(g):
    h, w = g.shape
    n = min(1024, h, w)
    c = g[(h - n) // 2:(h + n) // 2, (w - n) // 2:(w + n) // 2].astype(np.float32)
    c -= c.mean(); c *= np.outer(np.hanning(n), np.hanning(n))
    F = np.abs(np.fft.rfft2(c)) ** 2
    fy = np.fft.fftfreq(n)[:, None] * 2; fx = np.fft.rfftfreq(n)[None, :] * 2
    r = np.hypot(fy, fx)
    hi = F[(r > 0.72) & (r < 0.95)].mean(); mid = F[(r > 0.35) & (r < 0.6)].mean()
    return float(np.log10(hi / (mid + 1e-9) + 1e-12))


def ffmpeg():
    """system ffmpeg, else the one bundled with imageio-ffmpeg (GitHub runners no longer ship ffmpeg)"""
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def audio(path):
    r = subprocess.run([ffmpeg(), "-nostdin", "-hide_banner", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True)
    lufs = None
    for line in r.stderr.splitlines()[::-1]:
        if line.strip().startswith("I:") and "LUFS" in line:
            lufs = float(line.split()[1]); break
    r2 = subprocess.run([ffmpeg(), "-nostdin", "-hide_banner", "-t", "0.6", "-i", path, "-af", "volumedetect", "-f", "null", "-"],
                        capture_output=True, text=True)
    mean = None
    for line in r2.stderr.splitlines():
        if "mean_volume" in line:
            mean = float(line.split(":")[1].split()[0])
    return lufs, mean


def check(path, sheet=None, strict=False):
    rows, prev, prevhist, prevl = [], None, None, None
    fps = 30
    thumbs = []
    for i, (fps, f) in enumerate(frames(path)):
        h, w = f.shape[:2]
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        small = cv2.resize(g, (w // 2, h // 2), interpolation=cv2.INTER_AREA)
        g1080 = g if min(w, h) >= 1080 else cv2.resize(g, (1920, 1080) if w > h else (1080, 1920), interpolation=cv2.INTER_LANCZOS4)
        res = hf_ratio(g1080) if i % 6 == 0 else None
        phone = cv2.resize(g, (640, 360) if w > h else (360, 640), interpolation=cv2.INTER_AREA)
        luma = float(g.mean()); p95 = float(np.percentile(phone, 95))
        # noise: high-pass std in flat areas of the half-res frame
        blur = cv2.GaussianBlur(small, (0, 0), 1.5)
        hp = small.astype(np.float32) - blur
        grad = cv2.Sobel(blur, cv2.CV_32F, 1, 0) ** 2 + cv2.Sobel(blur, cv2.CV_32F, 0, 1) ** 2
        flat = grad < 25
        noise = float(hp[flat].std()) if flat.mean() > 0.05 else 0.0
        motion = float(np.abs(phone.astype(np.int16) - prev).mean()) if prev is not None else 0.0
        hist = cv2.calcHist([cv2.resize(f, (90, 160))], [0, 1, 2], None, [8, 8, 8], [0, 256] * 3).flatten()
        hist /= hist.sum() + 1e-9
        cut = bool(prevhist is not None and 0.5 * np.abs(hist - prevhist).sum() > 0.45)
        flick = abs(luma - prevl) if (prevl is not None and not cut) else 0.0
        ui = float(ui_hit(phone)) if (i % 3 == 0 and not T.get("wide")) else (0.0 if i % 3 == 0 else None)
        cutx = float(edge_cut(phone)) if i % 3 == 0 else None
        rows.append(dict(t=i / fps, res=res, luma=luma, p95=p95, noise=noise, motion=motion,
                         cut=cut, flicker=flick, ui=ui, cutx=cutx))
        prev, prevhist, prevl = phone, hist, luma
        if sheet and (i % max(1, int(round(fps * (3 if T.get("wide") else 0.5)))) == 0):
            thumbs.append((i / fps, cv2.resize(f, (384, 216) if w > h else (216, 384), interpolation=cv2.INTER_AREA)))
    if not rows:
        return None
    n = len(rows); dur = n / fps
    A = lambda k: np.array([r[k] for r in rows])
    luma, p95, noise, motion = map(A, ["luma", "p95", "noise", "motion"])
    ui = np.array([r["ui"] for r in rows if r["ui"] is not None])
    cutx = np.array([r["cutx"] for r in rows if r["cutx"] is not None])
    res = np.array([r["res"] for r in rows if r["res"] is not None])
    cuts = sum(r["cut"] for r in rows)

    def longest(mask):
        best = cur = 0
        for m in mask:
            cur = cur + 1 if m else 0; best = max(best, cur)
        return best / fps

    soft = res < T["res_min"]
    dark = (luma < T["dark_luma"]) & (p95 < T["dark_p95"])
    lufs, start_db = audio(path)
    first = motion[1:int(fps)]
    m = dict(file=os.path.basename(path), dur=round(dur, 2), fps=fps, frames=n,
             res_med=round(float(np.median(res)), 2), soft_frac=round(float(soft.mean()), 3),
             luma_med=round(float(np.median(luma)), 1), dark_frac=round(float(dark.mean()), 3),
             black_run_s=round(longest(luma < T["black_luma"]), 2),
             noise_med=round(float(np.median(noise)), 2), noisy_frac=round(float((noise > T["noise_max"]).mean()), 3),
             still_run_s=round(longest(motion < T["still_motion"]), 2),
             first_s_motion=round(float(first.mean()) if len(first) else 0, 2), first_s_cut=any(r["cut"] for r in rows[1:int(fps)]),
             shots=cuts + 1, avg_shot_s=round(dur / (cuts + 1), 2),
             flicker_max=round(float(max(r["flicker"] for r in rows)), 1),
             ui_text_frac=round(float(ui.mean()), 3), text_cut_frac=round(float(cutx.mean()), 3),
             lufs=lufs, start_db=start_db)
    fails = []
    warns = []
    if m["soft_frac"] > T["soft_frac"] or m["res_med"] < T["res_min"]: fails.append(f"SOFT/BLURRY: {m['soft_frac']:.0%} of frames have no 1080p detail (rendered small and upscaled; render at 1080x1920, DPR=1.5)")
    if m["dark_frac"] > T["dark_frac"]: fails.append(f"DARK: {m['dark_frac']:.0%} of frames too dark to read on a phone")
    if m["black_run_s"] > T["black_run_s"]: fails.append(f"BLACK FRAMES: {m['black_run_s']} s")
    if m["noisy_frac"] > T["noisy_frac"]: warns.append(f"NOISY: {m['noisy_frac']:.0%} of frames grainy/fireflies")
    if m["still_run_s"] > T["still_run_s"]: fails.append(f"FROZEN/STILL: {m['still_run_s']} s with no motion")
    if m["first_s_motion"] < T["first_motion"] and not m["first_s_cut"]: fails.append("WEAK HOOK: first second barely moves")
    if m["avg_shot_s"] > T["shot_max_s"]: warns.append(f"SLOW EDIT: average shot {m['avg_shot_s']} s")
    if m["flicker_max"] > T["flicker"]: warns.append(f"FLICKER: brightness jump {m['flicker_max']} without a cut")
    if m["ui_text_frac"] > T["ui_text_frac"]: fails.append(f"TEXT UNDER SHORTS BUTTONS: {m['ui_text_frac']:.0%} of frames")
    if m["text_cut_frac"] > 0.05: fails.append(f"TEXT CUT OFF at the frame edge in {m['text_cut_frac']:.0%} of frames (words/banners run off screen)")
    # blunder review (16 Dec): a human-style review of every shot must be logged before a reel can post
    rv = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "story4", "post", "check", os.path.splitext(m["file"])[0] + ".review.md")
    if REQUIRE_REVIEW and not os.path.exists(rv):
        fails.append(f"NO BLUNDER REVIEW: write story4/post/check/{os.path.splitext(m['file'])[0]}.review.md (see growth-rules)")
    if REQUIRE_REVIEW and T.get("clip", True):
        cj = rv[:-len(".review.md")] + ".clip.json"
        if not os.path.exists(cj):
            fails.append(f"NO CLIP SCAN: run tools/clipscan.mjs with CLIP_OUT=story4/post/check/{os.path.splitext(m['file'])[0]}.clip.json (props/straps inside skin)")
        else:
            mom = json.load(open(cj)).get("moments", [])
            if mom:
                fails.append("CLIPPING: props inside skin at " + ", ".join(f"{x['t']}s" for x in mom[:8]) + (" ..." if len(mom) > 8 else ""))
    if not os.path.exists(rv):
        pass
    elif REQUIRE_REVIEW and "story complete" not in open(rv).read().lower():
        fails.append("STORY NOT CONFIRMED: review.md needs a line 'Story complete: <question> -> <answer> -> <payoff>' (person 16 Dec: 21 s reels felt cut off)")
    if lufs is None or not (T["lufs_lo"] <= lufs <= T["lufs_hi"]): fails.append(f"LOUDNESS {lufs} LUFS (want -14)")
    if not (T["dur_min"] <= m["dur"] <= T["dur_max"]): fails.append(f"LENGTH {m['dur']} s: explainers 18-35 s, story reels 55-90 s (--profile story); 36-54 s is the dead zone")
    m["fails"] = fails; m["warns"] = warns; m["pass"] = not fails
    # per-second worst spots for the human/Claude review
    worst = []
    for s in range(int(dur) + 1):
        seg = [r for r in rows if s <= r["t"] < s + 1]
        if not seg: continue
        why = []
        rs = [r["res"] for r in seg if r["res"] is not None]
        if rs and np.mean([x < T["res_min"] for x in rs]) > .5: why.append("soft")
        if np.mean([r["luma"] < T["dark_luma"] and r["p95"] < T["dark_p95"] for r in seg]) > .5: why.append("dark")
        if np.mean([r["noise"] > T["noise_max"] for r in seg]) > .5: why.append("noisy")
        if all(r["motion"] < T["still_motion"] for r in seg[1:]): why.append("still")
        if why: worst.append([s, why])
    m["bad_seconds"] = worst
    if sheet and thumbs:
        th0, tw0 = thumbs[0][1].shape[:2]
        cols = 10 if tw0 < th0 else 6
        rows_n = math.ceil(len(thumbs) / cols)
        H, W = th0 + 22, tw0
        img = np.full((rows_n * H, cols * W, 3), 24, np.uint8)
        bad = {s: w for s, w in worst}
        for k, (t, th) in enumerate(thumbs):
            r, c = divmod(k, cols)
            img[r * H:r * H + th0, c * W:c * W + tw0] = th
            tag = f"{t:4.1f}s " + ",".join(bad.get(int(t), []))
            col = (60, 60, 255) if int(t) in bad else (200, 200, 200)
            cv2.putText(img, tag, (c * W + 4, r * H + th0 + 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, col, 1, cv2.LINE_AA)
        cv2.imwrite(sheet, img, [cv2.IMWRITE_JPEG_QUALITY, 80])
    return m


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("reel"); ap.add_argument("--profile", choices=sorted(PROFILES) + ["default"]); ap.add_argument("--sheet"); ap.add_argument("--no-review", action="store_true"); ap.add_argument("--json"); ap.add_argument("--strict", action="store_true")
    a = ap.parse_args()
    if a.profile in PROFILES: T.update(PROFILES[a.profile])
    if a.no_review: REQUIRE_REVIEW = False
    m = check(a.reel, a.sheet, a.strict)
    if m is None:
        print("could not read", a.reel); sys.exit(2)
    if a.json:
        json.dump(m, open(a.json, "w"), indent=1)
    print(json.dumps({k: v for k, v in m.items() if k not in ("fails", "warns", "bad_seconds")}))
    print(("PASS " if m["pass"] else "FAIL ") + m["file"])
    for f in m["fails"]:
        print("  - FAIL", f)
    for f in m["warns"]:
        print("  - warn", f)
    sys.exit(0 if m["pass"] else 1)
