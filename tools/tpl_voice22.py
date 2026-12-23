"""Voice 22 for template reels (abdul 23 Dec 2026: Caramel-2 serious narrator on every channel).
python3 tools/tpl_voice22.py tpl/<channel>/<reel>.json OUT.json  -> script22.json for witness/voice22.py
Same lines as tools/tpl_build.py makes for Kokoro (one line per beat, ids l1.., 0.08 s gap), so beats, captions and the
2 s end hold work unchanged; tpl-build22.yml then runs tpl_build.py --skip-voice on the voice 22 files."""
import json, sys

S = json.load(open(sys.argv[1]))
lines = [{'id': f'l{i + 1}', 'who': 'narrator', 'text': b['text'], 'post': 0.08, **({'say': b['say']} if b.get('say') else {})}
         for i, b in enumerate(S['beats'])]
json.dump({'title': S['title'], 'speed': 1.08, 'lines': lines}, open(sys.argv[2], 'w'), indent=1)
print(S['reel'], len(lines), 'lines')
