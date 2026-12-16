"""LONG-FORM Military video (16 Dec 2026, 16:9, ~8 min): "4 Strange War Tricks That Kept Soldiers Alive".
Chapters reuse reel worlds: c1 helmet strap (reels3/strap), c2 jeep wire cutter (reels3/jeep), c3 silk scarf (reels3/scarf, WWI),
c4 crack and thump (reels3/crack). Facts + sources: see witness/{strap,jeep,scarf,crack}/make.py docstrings.
Extra facts: M1 helmet adopted 1941, ~22 million made, steel shell + liner ~1.3 kg; T-1 pressure-release buckle from 1944;
paratroopers wore a buckled chin cup for jumps. Willys MB / Ford GPW ~640,000 built. Rotary engines were lubricated with castor oil
that was thrown out of the engine. Crack-thump: ~1 s gap -> beyond ~600 m (maxvelocitytactical.com/crack-thump).
Each line = one beat; beat dur re-timed from the real voice. python3 witness/ww2long/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.75, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# chapter, text   (chapter 0 = intro, 9 = outro)
L = [
 (0, "A helmet strap left hanging open. A steel pole sticking out of a jeep. A silk scarf on a fighter pilot."),
 (0, "And soldiers who counted seconds after a bullet had already missed them."),
 (0, "They all look strange. Some look careless. But every one of them kept men alive."),
 (0, "Here are four strange war tricks, and the deadly problem behind each one."),
 (1, "Number one. The helmet strap that could break your neck."),
 (1, "This is the American M1 helmet. Over twenty million were made during World War Two."),
 (1, "A shell of hard steel, with a liner inside, and a chin strap to hold it on."),
 (1, "In training, every soldier is told the same thing. Buckle the strap."),
 (1, "But look at photos from the front lines, and you will see something odd."),
 (1, "The straps are hanging loose. Or hooked up over the back of the helmet."),
 (1, "France, nineteen forty-four. Night. Shells are landing closer and closer."),
 (1, "When a big shell lands nearby, it throws out a wall of air, faster than any wind."),
 (1, "That blast hits the wide steel brim, and the helmet acts like a sail."),
 (1, "It yanks the helmet back, hard. With the strap locked under the chin, the head goes with it."),
 (1, "Soldiers believed it could snap a neck. Nobody wanted to find out."),
 (1, "So veterans left the strap open. If a blast took the helmet, it took only the helmet."),
 (1, "The army listened. In nineteen forty-four it brought in a new buckle, called the T one."),
 (1, "It holds the strap shut, but pops open under a hard pull."),
 (1, "Not everyone left the strap open. Paratroopers had to buckle up, or lose the helmet when they jumped."),
 (1, "How often a strap really hurt anyone is still argued about. But the fear was real, and so was the fix."),
 (2, "Number two. The steel pole on the front of the jeep."),
 (2, "The jeep was everywhere in this war. Around six hundred and forty thousand were built."),
 (2, "Light, fast, and open. No roof, no doors."),
 (2, "Summer, nineteen forty-four. Two American soldiers race down a French country road."),
 (2, "Their windshield is folded flat on the hood. Why?"),
 (2, "Glass flashes in the sun, and a flash can be seen from far away. It gives you away."),
 (2, "So the crew drives with nothing in front of their faces at all."),
 (2, "And the enemy noticed."),
 (2, "They stretched thin steel wire across the roads, tied tight between trees or posts."),
 (2, "Right at the height of a seated man's neck."),
 (2, "In the shade of the hedges, a wire is almost impossible to see."),
 (2, "At full speed, a jeep hitting that wire could kill the men in the front seats."),
 (2, "There was no time to wait for a factory fix. So the mechanics in the field made their own."),
 (2, "They welded a tall piece of angle iron to the front bumper, taller than the men sitting behind it."),
 (2, "At the top, a notch or a hook."),
 (2, "Now the post hits the wire first. The wire slides up into the hook, and snaps."),
 (2, "The crew passes underneath, safe."),
 (2, "It worked so well that the army made kits for it, and jeeps carried wire cutters for years after the war."),
 (3, "Number three. The silk scarf."),
 (3, "This one starts a war earlier, in the skies over France, around nineteen sixteen."),
 (3, "Fighter planes are made of wood and cloth. The pilot sits in an open cockpit, in the wind and the cold."),
 (3, "Up here, the enemy you never see is the one that kills you."),
 (3, "Most pilots who were shot down never saw the plane that got them."),
 (3, "So a good pilot never stops looking. Left. Right. Behind. Up. Again and again, for hours."),
 (3, "His heavy coat has a stiff wool collar. Every turn of the head rubs it against his neck."),
 (3, "After a few flights, the skin is rubbed raw. Some pilots bled."),
 (3, "Silk is smooth. It slides over the skin instead of scraping it."),
 (3, "And there was a second problem, right in front of his face."),
 (3, "Many of these engines spin as a whole, and they are oiled with castor oil."),
 (3, "The oil is thrown out of the engine, straight back at the pilot. On his face, and on his goggles."),
 (3, "One wipe with the end of the scarf, and he can see again."),
 (3, "Just in time to spot the plane behind him."),
 (3, "So the scarf was not for style. It was for the neck, and for the eyes."),
 (4, "Number four. You hear the bullet before you hear the gun."),
 (4, "This one is not a piece of gear. It is a skill, and it starts with a strange sound."),
 (4, "Sound moves through air at about three hundred and forty metres a second."),
 (4, "But a rifle bullet flies more than twice as fast."),
 (4, "So the bullet outruns its own bang."),
 (4, "As it rips through the air, it drags a cone of shock wave behind it, like the wake behind a fast boat."),
 (4, "When that cone sweeps over you, you hear a sharp crack."),
 (4, "The real bang from the muzzle, the thump, is still on its way."),
 (4, "And the crack lies. It seems to come from the side, not from the gun."),
 (4, "Turn toward the crack, and you may be looking the wrong way."),
 (4, "So soldiers are taught to wait for the thump, and count the gap."),
 (4, "One second between crack and thump? The shooter is about six hundred metres away, or more."),
 (4, "A short gap? Somewhere in the middle distance."),
 (4, "No gap at all? Then the shooter is close."),
 (4, "And the thump tells you the real direction. The crack never will."),
 (9, "A loose strap. A steel pole. A silk scarf. A count of seconds."),
 (9, "None of them look like much. But each one was paid for by men who learned the hard way."),
 (9, "Which one do you think saved the most lives? Tell me in the comments."),
 (9, "And subscribe, because there are a lot more strange war stories to tell."),
]
beats, lines, t = [], [], 0.0
for i, (ch, text) in enumerate(L):
    dur = max(2.5, len(text.split()) * 0.4 + 0.6)
    beats.append({'shot': i, 'chapter': ch, 'start': round(t, 3), 'dur': round(dur, 3)})
    lines.append({'id': f'l{i + 1}', 'who': N, 'text': text, 'at': round(t + 0.1, 3), 'post': 0.05, **E(0.85 if ch in (0, 9) else 0.78, 0.35, 7 + i % 5)})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'ww2long', 'timeline.json')
if os.path.exists(TL):
    tl = {l['id']: l for l in json.load(open(TL))['lines']}; n = len(L)
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, n)]
    end = round(round((tl[f'l{n}']['end'] + 1.5) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < n else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'ww2long', 'res': [1280, 720], 'canvas': [1920, 1080], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': '4 Strange War Tricks That Kept Soldiers Alive', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['b', 'bm_daniel', 1.0]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('long', round(t, 1), 's', len(beats), 'beats', sum(len(x[1].split()) for x in L), 'words')
