"""Daily military news ep1 (19 Dec 2026) narration. Each part -> vb/audio/news/ep1_<part>.json as [["o", line], ...]"""
import json, os
P = {}
P["s1"] = [  # stamped letter
"An American officer wanted to sell NATO secrets to Russia.",
"So he wrote a letter. Put a stamp on it. And dropped it in the post.",
"No hacking. No secret phone. A paper envelope... addressed to the Russian embassy in London.",
"His name is Lieutenant Colonel Brandon Tyner. He is forty-one.",
"Since 2024, he has worked here. Imjin Barracks, in the west of England.",
"It is the headquarters of a NATO corps, a force that can command tens of thousands of troops in a war.",
"Tyner was a senior personnel officer. He knew who worked where.",
"According to American and British officials, his letter listed what he could reach inside the base... and said he was ready to spy.",
"In the spy world, this is called a walk-in. Someone who offers himself, instead of being recruited.",
"Walk-ins are gold for intelligence services. But they are also the easiest people to catch.",
"Then, someone wrote back.",
"A Russian intelligence officer, he thought.",
"But the man answering him... was British.",
"The letter never reached Moscow. MI5 had it. And now one of its officers was playing the Russian.",
"This trick has a name. A false flag operation. You pretend to be the enemy, and you let the target talk.",
"And the more he talked... the more evidence there was.",
"In November, he was arrested. Officials say no files ever reached Russia.",
"He is now held at RAF Lakenheath, an American air base in England, and he is expected to face a US court martial.",
"He has not been convicted of anything. These are allegations.",
"One British historian had a name for it. Antiques Roadshow espionage.",
"Because in 2026, with satellites and cyber weapons everywhere... he allegedly tried to start a spy career the way people did in the 1950s.",
]
P["s2"] = [  # Germany buys Israeli missiles
"For decades, Germany sold weapons to the world.",
"This week, Germany went shopping.",
"It signed for Israeli rockets and missiles worth almost five billion dollars.",
"Nine hundred and fifty-five million directly with the German army.",
"And three point nine six billion more, through the German company Diehl Defence.",
"The star of the deal is a missile called EXTRA.",
"It is fired from a truck, and it can hit a target a hundred and fifty kilometres away.",
"Put the launcher in Berlin... and the circle covers the whole city and far beyond it.",
"The launcher is called EuroPULS. It can carry different rockets in the same pods.",
"And here is the part that matters for the future.",
"A missile production line will be built inside Germany itself.",
"One contract runs for four years. The other, for ten.",
"This is not Germany's first big Israeli deal. It had already bought Israel's Arrow 3 shield, built to stop ballistic missiles high above the atmosphere.",
"Israel's Elbit Systems calls it one of the biggest export deals in its history.",
"Germany is rebuilding its army fast. And this week showed it will buy from anyone who can deliver.",
]
P["s3"] = [  # US $7.75B
"Now, the United States.",
"On Friday, the government told Congress about thirteen arms sales.",
"Four countries. Seven point seven five billion dollars.",
"And about six billion of it... goes to Israel.",
"Under American law, big arms sales must be reported to Congress. And Congress can try to stop them.",
"Before that, senior lawmakers usually get a private look first. That is where the fight started.",
"Democratic Senator Jeanne Shaheen says the move pushes past holds she had placed on these sales.",
"She called it tens of thousands of pounds of offensive bombs.",
"The State Department disagrees. It says the sales were fully consulted with Congress.",
"Two sides. But one fact everyone agrees on.",
"The sales are moving. Days before Congress leaves for the holidays.",
]
P["s4"] = [  # Pakistan J-35
"This week, Pakistan's Defence Minister, Khawaja Asif, went on ARY News.",
"He said Pakistan will get China's J-35 stealth fighter.",
"Social media exploded. Thumbnails. Countdowns. Forty jets next month.",
"So let's do something simple. Let's sort what is known... from what is not.",
"Known. The minister says the deal will go ahead.",
"Known. In May, a deputy chief of the Pakistan Air Force said an initial agreement had been signed.",
"Known. In 2025, the government said China had offered forty jets.",
"Now, what is not known.",
"There is no delivery date.",
"There is no contract price.",
"There is no confirmed number of jets.",
"And that 2025 post about forty jets? It has since been deleted.",
"The J-35 is China's second stealth fighter, after the bigger J-20.",
"The J-35 itself is real. China has shown it at air shows, and it is built for aircraft carriers and air bases alike.",
"But an aircraft at an air show is not an aircraft in your hangar.",
"So the next time you see a video saying Pakistan gets forty J-35s next month... ask one question.",
"Where is the contract?",
]
P["s5"] = [  # GAO readiness
"Here is a number the Pentagon did not want to see.",
"America's Government Accountability Office checked fifty-three kinds of military aircraft. Ten years of records.",
"Forty-one of them never once met their own readiness goal. Not one year.",
"Nearly two-thirds were less ready in 2025 than they were in 2016.",
"And the money goes the other way.",
"Keeping these aircraft flying now costs three point eight billion dollars more than in 2016.",
"Yet they fly fourteen percent fewer hours.",
"More money. Less flying.",
"And for one bomber, the B-1, some spare parts are simply not made anymore.",
"Mechanics have to take parts from other bombers, just to keep the fleet in the air.",
]
P["s5b"] = [  # China procurement (LTSG report, CBS 4 Dec)
"And while America pays more to keep old aircraft flying... look at what China is doing.",
"A Washington defence consultancy, the Long Term Strategy Group, studied how both countries spend.",
"Its estimate: in 2024, China spent about one hundred and fifty-eight billion dollars on new weapons and equipment.",
"About six billion dollars more than the Pentagon.",
"And this is the third year in a row that China spent more on new equipment.",
"Now, America's total military budget is still far bigger. Nearly three times bigger, by most counts.",
"So how is this possible?",
"Because most American money goes to running and repairing what it already has. Most Chinese money goes to buying new things.",
"Some experts dispute how the report converts Chinese prices into dollars. It is an estimate, not an official figure.",
"But put it next to the aircraft report... and you see two armies going in two different directions.",
]
P["s6"] = [  # quick hits
"Now, three more stories, fast.",
"Iraq. Counter-terror forces raided three warehouses on the edge of Baghdad.",
"Inside: one hundred and eighty-one drones. Plus missiles, warheads, engines and launchers.",
"The government has not said who owned them.",
"One day earlier, the same force seized six jet-powered drones in the south of the country.",
"Romania. The defence ministry says it stopped a string of sabotage attempts in recent months.",
"The targets, it says, were explosives factories, drone factories, a base that hosts NATO troops... and energy sites.",
"Romania says the attempts were coordinated from Russia. Russia has denied similar claims before.",
"And Europe. The European Union has set aside one billion euros for defence research in 2027.",
"On the list: air and missile defence, drone swarms... and two words from science fiction.",
"Railguns. And directed energy weapons. Lasers.",
]
P["s7"] = [  # ending
"So that was the week.",
"Missiles bought. Billions moved. Fighter jets that may or may not exist yet.",
"But the strangest story started with one envelope and one stamp.",
"And somewhere, right now... someone is probably writing another letter.",
]
if __name__ == "__main__":
    os.makedirs("../audio/news", exist_ok=True); n = 0
    for k, v in P.items():
        json.dump([["o", s] for s in v], open(f"../audio/news/ep1_{k}.json", "w"), indent=0); n += sum(len(s.split()) for s in v)
        print(k, len(v), sum(len(s.split()) for s in v))
    print("words", n, "min at 2.7 w/s", n / 2.7 / 60)
