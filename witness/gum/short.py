"""witness/gum/short.json for witness/shorts/vert.py: caption lines from the voice timeline + yellow labels on key words.
python3 witness/gum/short.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
tl = json.load(open(os.path.join(H, '..', '..', 'previews', 'witness', 'gum', 'timeline.json')))
WT = {}
for l in tl['lines']:
    for w in l.get('words', []): WT.setdefault(w['w'].strip('.,?!').lower(), w['s'])
Y = [255, 214, 0]
def lab(word, dur, text, size=74):
    t = WT.get(word)
    return [round(t, 2), round(t + dur, 2), text, size, Y, -620] if t is not None else None
texts = [x for x in (lab('seven', 1.6, '7 YEARS?!'), lab('acid', 2.2, 'STOMACH ACID'), lab('rubber', 1.8, 'GUM BASE = RUBBER'),
                     lab('eight', 2.0, '8 METRES OF GUT', 70), lab('three', 1.6, '~3 DAYS'), lab('giant', 2.0, 'GUM BALL'))
         if x]
S = {'lines': tl['lines'], 'plain': True, 'foot': None, 'pic': [0, 0, 1080, 1920], 'py': 0, 'shade': True,
     'cap_y': 1330, 'cap_size': 72, 'cap_words': 3, 'texts': texts}
json.dump(S, open(os.path.join(H, 'short.json'), 'w'), indent=1)
print('short.json', len(texts), 'labels')
