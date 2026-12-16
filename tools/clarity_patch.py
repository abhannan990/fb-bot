#!/usr/bin/env python3
"""Fix the two root causes of unclear reels in a reels3/<reel> engine copy (16 Dec audit).

usage: python3 tools/clarity_patch.py reels3/<reel> [--dry]

1. SHARPNESS: every engine rendered the 3D canvas at 720x1280 (renderer.setPixelRatio(1)) and
   final.sh upscaled it to 1080x1920, so every posted reel is soft on a phone. Patch:
   - src/main.js: pixel ratio follows the page's devicePixelRatio, composer resized to match.
   - tools/final.sh: `export DPR=1.5` (render.mjs passes it to Chromium -> real 1080x1920 frames),
     AI clips scaled to 1080 wide instead of 720, and a light unsharp on the 352x640 AI clips.
2. CAPTIONS: #cap sat at top 968 px of 1280 (75.6 %) in 44 px white text with a soft shadow. On a
   phone the Shorts title, channel name and description cover the bottom ~23 %, so captions sat
   under YouTube's own text, and thin white text vanished on light backgrounds. Patch:
   - index.html #cap: top 840 px (66 %, above the Shorts title zone that starts ~74 %), 56 px heavy font, 5 px black outline (readable on any colour).
Idempotent: running twice changes nothing. Prints what it changed.
"""
import re, sys, pathlib

d = pathlib.Path(sys.argv[1]); dry = "--dry" in sys.argv
changed = []


def edit(p, fn):
    if not p.exists():
        return
    s = p.read_text(); t = fn(s)
    if t != s:
        changed.append(str(p))
        if not dry:
            p.write_text(t)


def main_js(s):
    if "const PR = " in s:
        return s
    s = s.replace("renderer.setPixelRatio(1);",
                  "const PR = Math.max(1, window.devicePixelRatio || 1); // clarity_patch: DPR=1.5 -> real 1080x1920\nrenderer.setPixelRatio(PR);", 1)
    s = re.sub(r"(const composer = new EffectComposer\(renderer, rt\);)", r"\1\ncomposer.setPixelRatio(PR); composer.setSize(W, H);", s, count=1)
    return s


def clip_hooks(s):
    # expose the live scene/camera for tools/clipscan.mjs (props inside skin)
    if "window.__scene" in s or "composer.addPass(renderPass);" not in s:
        return s
    return s.replace("composer.addPass(renderPass);", "composer.addPass(renderPass);\nwindow.__scene = () => renderPass.scene; window.__cam = () => renderPass.camera; // clipscan hooks", 1)


def final_sh(s):
    if "export DPR=1.5" not in s:
        s = re.sub(r"^(set -e\n)", r"\1export DPR=${DPR:-1.5}   # clarity_patch: real 1080x1920 render, no upscale\n", s, count=1, flags=re.M)
    s = s.replace("scale=740:1280:flags=lanczos,crop=720:1280", "scale=1110:1920:flags=lanczos,crop=1080:1920,unsharp=5:5:0.6")
    return s


def index_html(s):
    m = re.search(r"#cap\s*\{[^}]*\}", s)
    if not m or "clarity_patch" in m.group(0):
        return s
    b = m.group(0)
    top = re.search(r"top:\s*(\d+)px", b)
    if top and int(top.group(1)) > 800:
        b = b.replace(top.group(0), "top: 840px")
    b = re.sub(r"left:\s*0;\s*right:\s*0;", "left: 36px; right: 36px;", b)
    b = re.sub(r"font:\s*(\d+)\s+(\d+)px", lambda k: f"font: {k.group(1)} {max(56, int(k.group(2)))}px", b)
    b = b.rstrip("}").rstrip() + "\n    -webkit-text-stroke: 5px #000; paint-order: stroke fill; /* clarity_patch */\n  }"
    return s[:m.start()] + b + s[m.end():]


edit(d / "src" / "main.js", main_js)
edit(d / "src" / "main.js", clip_hooks)
edit(d / "tools" / "final.sh", final_sh)
edit(d / "index.html", index_html)
print(("would change: " if dry else "changed: ") + (", ".join(changed) or "nothing (already patched)"))
