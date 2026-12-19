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
"Berlin, 2020. David Smith is a security guard at the British embassy. A former RAF man.",
"For years, from his little security kiosk, he quietly collects documents.",
"Then he writes to the Russian embassy across the city.",
"One letter names a British diplomat. Another goes to Russia's military attaché.",
"That second letter is traced back to him.",
"So the British send in two actors.",
"First, a man called Dmitry. A Russian defector, walking into the embassy with secrets.",
"He isn't real. He is a role player.",
"Smith is told to escort him in. Instead, he copies Dmitry's document... and secretly films him on the CCTV screens, with a tiny camera.",
"Days later, a woman called Irina finds him at a tram stop. She says she is Russian intelligence.",
"She isn't either.",
"Smith pleads guilty, and gets thirteen years and two months.",
"The judge says he was paid by the Russians for his treachery.",
]
P["g"] = [
"In America, the FBI plays the same game.",
"April 2020. Jonathan Toebbe, a US Navy nuclear engineer, mails a package to a foreign government.",
"Inside: secret papers about submarine reactors, a memory card, and a note.",
"One line says: this is not a hoax.",
"That package ends up with the FBI.",
"Agents write back, pretending to be that foreign government.",
"He doesn't trust them. So they give him the signal he asked for, in Washington, over Memorial Day.",
"Then the drops begin.",
"A memory card hidden inside half a peanut butter sandwich.",
"Another in a Band-Aid wrapper. Another in a packet of chewing gum.",
"His wife, Diana, keeps watch.",
"The FBI pays him one hundred thousand dollars, in crypto.",
"Then he asks for more. One hundred thousand for every package... five million dollars in all.",
"At the next drop, in West Virginia, agents are waiting.",
"He gets more than nineteen years. Diana, more than twenty-one.",
]
P["e"] = [
"In 2022, Jareh Dalke, an Army veteran, works at America's NSA for about one month.",
"Court papers say he owes two hundred and thirty-seven thousand dollars.",
"He contacts someone he believes is a Russian official. He even says his family ties back to their country.",
"He sends small pieces of secret files as proof. He is paid about sixteen thousand dollars, in crypto.",
"For the rest, he wants eighty-five thousand.",
"On the twenty-eighth of September, he is told to go to the train station in downtown Denver. He has a four-hour window.",
"He sits down, opens his laptop... and sends the files.",
"One of them is a letter, in Russian. It begins with two words.",
"My friends.",
"His Russian friend... was the FBI.",
"Agents arrest him moments later. He gets almost twenty-two years.",
"The judge calls it as close to treasonous as you can get.",
]
P["f"] = [
"Four men. Letters. A package. A laptop.",
"Each one thought he had found a foreign spy service.",
"Each one found someone pretending.",
"Brandon Tyner has not been convicted. His case has not been heard in court.",
"But if the story is true, it began the oldest way there is.",
"With a stamp.",
"So the next time someone drops a secret in the post...",
"the first person to read it may not be the one he wrote to.",
]
ORDER = ["a", "b", "c", "d", "g", "e", "f"]
if __name__ == "__main__":
    os.makedirs("../audio/news", exist_ok=True); n = 0
    for k, v in P.items():
        json.dump([["o", s] for s in v], open(f"../audio/news/spy_{k}.json", "w"), indent=0); n += sum(len(s.split()) for s in v)
    print("words", n, "min", n / 2.75 / 60)
