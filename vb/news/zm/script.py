"""Tank-crew story 2: Zimmerit. One story. Parts -> vb/audio/zm/zm_<part>.json (Chatterbox Lewis).
Sources: Wikipedia Zimmerit + Hafthohlladung; The Tank Museum "Zimmerit and Why" (2020)."""
import json, os
P = {}
P["a"] = [
"Summer, nineteen forty-three. The Eastern Front.",
"A Soviet tank rolls past a trench. Inside, the crew is looking for guns. Not for men.",
"A German soldier jumps out of the trench and runs straight at it.",
"In his hand, something that looks like a cooking pot with three legs.",
"He pushes it against the side of the tank. Clack. It sticks.",
"He pulls a knob, and he runs.",
"Seven seconds later, it blows a hole through thirteen centimetres of steel.",
"No gun. No rocket. Just a magnet.",
]
P["b"] = [
"The Germans call it the Hafthohlladung. The sticky hollow charge.",
"Three and a half kilos. Three magnets at the bottom, each strong enough to grab steel and hold on.",
"Germany makes more than half a million of them.",
"And the men who use it get a special badge. A silver stripe for every tank they kill by hand.",
"It works so well... that it scares the people who built it.",
"Because German tank crews start asking one question.",
"What if the enemy makes one too?",
]
P["c"] = [
"Think about it from inside a Tiger.",
"Fifty-seven tonnes. Armour ten centimetres thick at the front. Almost nothing on the battlefield can stop it from far away.",
"But up close, every Tiger is a giant steel fridge door.",
"One enemy soldier, one magnet, seven seconds. And all that armour means nothing.",
"So Germany looks for a way to make its own tanks... un-sticky.",
]
P["d"] = [
"The answer comes from a chemical company in Berlin. Chemische Werke Zimmer.",
"They make a paste. They call it Zimmerit.",
"The recipe sounds like a joke.",
"Forty percent barium sulfate. A quarter of it is glue, the same kind of glue children use at school.",
"Then ochre, for colour. Zinc sulfide. And ten percent sawdust.",
"It goes on like cold porridge.",
"And from the end of nineteen forty-three, most new German tanks and assault guns get covered in it.",
]
P["e"] = [
"Putting it on is slow, hot, dangerous work.",
"Workers spread the first layer with a trowel. Two millimetres. Then they wait four hours.",
"Then they take a blowtorch... to a tank covered in glue mixed with benzene.",
"Then a second layer. Four millimetres more. They drag a comb through it to make ridges, like a ploughed field.",
"And the blowtorch again.",
"One Tiger needs about two hundred kilos of paste. The weight of three grown men.",
"Without the blowtorch, it would take up to eight days to dry. So the factories take the fire risk.",
]
P["f"] = [
"So why does a bit of paste stop a magnet?",
"Because a magnet is strong only when it touches. Move it away a few millimetres, and its grip falls off a cliff.",
"Six millimetres of paste is enough.",
"And the ridges make it worse. The magnet sits on the tops, with air underneath.",
"Press the mine on, and it slides. Clack... and then it drops into the mud.",
"On paper, the problem is solved.",
]
P["g"] = [
"Except for one thing.",
"The Americans don't use magnetic mines. Neither do the British.",
"No Allied army uses them in any real number.",
"The Americans have the bazooka. The British have the PIAT. They don't need to touch a tank to kill it.",
"Germany has been hiding its tanks from a weapon... only Germany uses.",
"Tonnes of paste. Months of work. Against a danger that never comes.",
]
P["h"] = [
"Then, in the late summer of nineteen forty-four, a rumour spreads.",
"Crews say that when a shell hits the paste, it catches fire.",
"On the ninth of September, the factories stop putting it on. A month later, the field units stop too.",
"Tests later show the rumour is false. Hardened Zimmerit does not burn.",
"But the order is never cancelled.",
"Some say the rumour was not crazy. Paste that has not dried still holds benzene. But by then, it doesn't matter.",
"The tanks need to leave the factory days faster. And Zimmerit is gone.",
]
P["i"] = [
"Today, you can still see it.",
"In museums, on a few Tigers and King Tigers, the ridges are still there. Combed by hand, eighty years ago.",
"People think it's camouflage. Or a pattern for grip.",
"It's neither.",
"It's a year of fear... set in glue and sawdust.",
"Fear of a weapon the enemy never built.",
"And on the Eastern Front, a German soldier still runs at a Soviet tank, with a cooking pot with three legs.",
"Because the only army that used it in real numbers... was the one that built the armour against it.",
]
ORDER = list(P)
if __name__ == "__main__":
    os.makedirs("vb/audio/zm", exist_ok=True); n = 0
    for k, v in P.items():
        json.dump([["o", s] for s in v], open(f"vb/audio/zm/zm_{k}.json", "w"), indent=0); n += sum(len(s.split()) for s in v)
    print("words", n, "min", round(n / 2.75 / 60, 2))
