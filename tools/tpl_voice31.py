"""Voice 31 for template reels (abdul 24 Dec 2026: "everything move to 31", Qwen3-TTS British narrator).
python3 tools/tpl_voice31.py tpl/<channel>/<reel>.json OUT.json  -> script31.json for witness/voice25.py (VOICE=31)
Same lines as tools/tpl_build.py makes (one line per beat, ids l1..), no "speed" (voice 31 keeps reel pace by itself).
Voice 31 needs numbers as words: every line with digits gets a "say" (1859 -> eighteen fifty-nine, $8 -> eight dollars);
the captions keep "text"."""
import json, re, sys

ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
ORD = {"one": "first", "two": "second", "three": "third", "five": "fifth", "eight": "eighth", "nine": "ninth", "twelve": "twelfth"}


def card(n):
    if n < 20: return ONES[n]
    if n < 100: return TENS[n // 10] + ("" if n % 10 == 0 else " " + ONES[n % 10])
    if n < 1000: return ONES[n // 100] + " hundred" + ("" if n % 100 == 0 else " and " + card(n % 100))
    for v, w in ((10 ** 12, "trillion"), (10 ** 9, "billion"), (10 ** 6, "million"), (1000, "thousand")):
        if n >= v: return card(n // v) + " " + w + ("" if n % v == 0 else (" and " if n % v < 100 else " ") + card(n % v))


def num2words(x, to="cardinal"):
    if isinstance(x, float):
        a, b = str(x).split(".")
        return card(int(a)) + " point " + " ".join(ONES[int(d)] for d in b)
    if to == "year":
        hi, lo = divmod(x, 100)
        if x % 1000 < 10 and x >= 2000: return card(x)
        return card(hi) + (" hundred" if lo == 0 else " oh " + ONES[lo] if lo < 10 else " " + card(lo))
    if to == "ordinal":
        w = card(x).split(" "); last = w[-1]
        w[-1] = ORD.get(last) or (last[:-1] + "ieth" if last.endswith("y") else last + "th")
        return " ".join(w)
    return card(x)


def words(text):
    def money(m):
        n, unit = m.group(1).replace(',', ''), m.group(2) or ''
        return f"{num(n)}{(' ' + unit) if unit else ''} dollars"

    def num(n):
        if re.fullmatch(r'1[1-9]\d\d|20\d\d', n): return num2words(int(n), to='year')
        return num2words(float(n) if '.' in n else int(n))

    t = re.sub(r'\$(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)(?:\s+(million|billion|thousand|trillion))?', money, text)
    t = re.sub(r'£(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)(?:\s+(million|billion|thousand))?', lambda m: f"{num(m.group(1).replace(',', ''))}{(' ' + m.group(2)) if m.group(2) else ''} pounds", t)
    t = re.sub(r'(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)%', lambda m: num(m.group(1).replace(',', '')) + ' percent', t)
    t = re.sub(r'(\d+)(st|nd|rd|th)\b', lambda m: num2words(int(m.group(1)), to='ordinal'), t)
    t = re.sub(r'\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?', lambda m: num(m.group(0).replace(',', '')), t)
    return t.replace('-', ' ')


if __name__ == '__main__':
    S = json.load(open(sys.argv[1])); lines = []
    for i, b in enumerate(S['beats']):
        l = {'id': f'l{i + 1}', 'who': 'narrator', 'text': b['text']}
        say = b.get('say') or (words(b['text']) if re.search(r'\d', b['text']) else None)
        if say: l['say'] = say
        lines.append(l)
    json.dump({'title': S['title'], 'lines': lines}, open(sys.argv[2], 'w'), indent=1)
    print(S['reel'], len(lines), 'lines', *[l.get('say', '') for l in lines if l.get('say')], sep='\n  ')
