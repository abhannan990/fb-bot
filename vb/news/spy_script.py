"""One-story video #1: Spy by post. Parts -> vb/audio/news/spy_<part>.json"""
import json, os
P = {}
P["a"] = [
"A senior American officer wants to sell NATO's secrets to Russia.",
"So he does something no spy has done in years.",
"He writes a letter. And he posts it.",
"No hacking. No burner phone. Royal Mail.",
"Addressed to the Russian embassy in London.",
"His name is Lieutenant Colonel Brandon Tyner. Forty-one years old.",
"He works here. Imjin Barracks, near Gloucester.",
"The headquarters of a NATO corps, built to move fast if Russia ever crosses into NATO land.",
"He is a senior personnel officer.",
"Officials say that job could reach mobilisation plans... and the private records of the people around him.",
"According to officials quoted by The Washington Post, his letter described that access. And said he was willing to spy for Moscow.",
]
P["b"] = [
"But the letter never reaches Moscow.",
"British intelligence, MI5, has it.",
"And MI5 makes a choice.",
"They don't knock on his door. They answer him.",
"A British officer contacts him... pretending to be Russian intelligence.",
"In the spy world, this is called a false flag.",
"You become the enemy he is looking for. And you let him talk.",
"Officials say he had already started gathering information he expected to hand over.",
"But nothing, they say, ever reached Russia.",
]
P["c"] = [
"The tenth of November.",
"Counter-terror police arrest him near Gloucester, and search two properties.",
"The suspicion: helping a foreign intelligence service, under Britain's new National Security Act.",
"Then the case is handed to the Americans.",
"He is now in US military custody, reported to be held at RAF Lakenheath, and is expected to face a court martial.",
"The Kremlin says it has nothing to do with it.",
"The FBI director calls it an important arrest.",
"And one British spy historian, Richard Aldrich, gives it a name.",
"Antiques Roadshow spying.",
"Remember, he has not been convicted. These are allegations.",
]
P["d"] = [
"And here is the strange part.",
"This trick has worked before. Again, and again.",
"In 2021, Jonathan Toebbe, a US Navy nuclear engineer, mails a package to a foreign government.",
"Inside: a sample of secrets about submarine reactors... and an offer to sell more.",
"The reply comes from the FBI. Pretending to be that foreign government.",
"He hides a memory card in half a peanut butter sandwich.",
"The next one, inside a packet of chewing gum.",
"The FBI pays him about one hundred thousand dollars, in crypto.",
"Then, at the third drop, in West Virginia... agents are waiting.",
"He gets more than nineteen years. His wife, who helped him, more than twenty-one.",
]
P["e"] = [
"In 2022, Jareh Dalke works at America's NSA for about one month.",
"Then he contacts someone he believes is a Russian agent, and asks for eighty-five thousand dollars.",
"He sits at Union Station in Denver, with a laptop, and sends the files.",
"The last one is a letter. It starts with two words in Russian.",
"My friends.",
"His Russian friend... was the FBI.",
"He is arrested moments later, and sentenced to almost twenty-two years.",
"The judge calls it as close to treason as you can get.",
]
P["f"] = [
"Three men. A package. An email. A letter.",
"Each one thought he had found a foreign spy service.",
"Each one found someone pretending.",
"So the next time someone drops a secret in the post...",
"the first person to read it may not be the one he wrote to.",
]
if __name__ == "__main__":
    os.makedirs("../audio/news", exist_ok=True); n = 0
    for k, v in P.items():
        json.dump([["o", s] for s in v], open(f"../audio/news/spy_{k}.json", "w"), indent=0); n += sum(len(s.split()) for s in v)
    print("words", n, "min", n / 2.75 / 60)
