"""Real-footage Military Short sample (23 Dec 2026): Iwo Jima flame tanks. Person chose "real WW2 footage + 3D machine" after calling 3D people "AI slop".
Facts: Seabee-built CB-H1 / "Mark I" flame tanks, main gun removed and replaced, 400 ft range (wikipedia: United States Naval Construction Battalion flame thrower tanks);
Marines "would hold up their assault until a flame tank was available" (same); 11 miles of tunnels + Capt. Frank C. Caldwell (26th Marines):
"it was the flame tank more than any other supporting arm that won this battle" (military.com, marine-corps-flamethrower-tank-won-iwo-jima).
Footage: To the Shores of Iwo Jima (1945, US Navy/USMC/Coast Guard, public domain) + NARA NPC films, via pd-footage.yml -> branch media-pd-footage.
python3 witness/zippo/make.py
SAMPLE ONLY - not queued."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/lucky/src/shots.js
BEATS = [   # one thread: the fire tank -> the caves -> shells fail -> the swap -> the fire -> Marines wait for it -> the verdict
    (0, 2.6, [(0.1, N, 'This Sherman has no cannon. It shoots fire.', E(0.9, 0.35, 11))]),
    (1, 4.4, [(0.0, N, 'Iwo Jima, nineteen forty-five. Japanese soldiers are hiding in eleven miles of tunnels and caves.', E(0.8))]),
    (2, 2.8, [(0.0, N, 'Shells hit the rock, and the men inside just wait.', E(0.8))]),
    (3, 4.0, [(0.0, N, "So Navy Seabees pull out the tank's cannon, and put a flamethrower in its place.", E(0.8))]),
    (4, 3.4, [(0.0, N, 'It throws burning fuel over a hundred yards, deep into the caves.', E(0.9))]),
    (5, 3.6, [(0.0, N, 'Soon, Marines would not attack a cave until a flame tank showed up.', E(0.8))]),
    (6, 4.6, [(0.0, N, 'One Marine captain said this tank, more than any other weapon, won the battle.', E(0.75))]),
]
beats, lines, t, n = [], [], 0.0, 0
first = []
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); first.append(n + 1)
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'zippo', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{first[i]}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 2.1) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'zippo', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': "This Sherman Had No Cannon. It Shot Fire.", 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.05]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
