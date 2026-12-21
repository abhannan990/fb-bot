# Template mode (from 16 Dec)

Markets, Football, Cooking (AH Cricket) and Factory Inside 3D (How It's Made) reels are built by GitHub with no Claude in the loop.
Once a day the script writer adds spec files here; .github/workflows/tpl-build.yml voices, renders (reels3/tpl), runs clipscan +
reelcheck and queues every reel that passes. Military and What If are NOT template channels.

## Daily batch (writer)
- Write 6 specs per channel per day: tpl/markets/, tpl/football/, tpl/cooking/, tpl/factory/ (one JSON per reel), then push.
- Read tpl/used.txt first; never repeat a topic; append each new topic as "channel | reel | title".
- Facts must be true and checkable (one web search per topic when unsure). Plain words a 12-year-old knows.
- Football: history, rules, science of the ball/boots/pitch. No real player likenesses or club logos.
- Cooking: kitchen science and food facts (why bread goes stale, why onions sting). Markets: money stories. Factory: how everyday objects work.
- 19 Dec data: object-fact reels are sliding (750-1,000 views); Markets card/banknote-design facts died (74-480). Markets = ONE named real person and their money (kid + police over a $2 bill 1,944; termites ate savings 1,183; £100M note 1,216), never card/ATM/note-design trivia. Every channel: at least 4 of 6 specs = a named real person or what something does to your body.
- ONE story or ONE topic per reel (person 21 Dec): one object, one person or one event from the first line to the last. No second fact, no "bonus", no list of tips.
- Every reel: question -> 2-3 answer steps -> payoff -> closing line. 50-80 words, 6-9 lines (the build adds a 2 s end hold while the music fades, so never end mid-sentence).
- Line 1 asks the strange question; beat 1 gets a 3-5 word yellow "label" (the hook).
- Title under 50 characters, specific odd object or number, no template from the last 3 titles of that channel.
- Description: 2-4 plain sentences of the facts + a comment question + "Animated explainer (3D animation and AI voice, simplified)." Markets add "Not financial advice."

## What wins (growth check 18 Dec, views after 1-2 days)
- Top reels: inside the human body (calf cramp 4,031; knuckle-cracking doctor 2,900) and one real person in trouble ($2 bill kid sent to police 1,893). Plain object facts sit at ~1,100-1,300.
- So at least 3 of each channel's 6 daily specs should be about what an object/food/sport DOES TO YOUR BODY, or one real, named, checkable person story. Title says "your" body part or the person ("Why Spicy Food Makes Your Nose Run", "The Fan Who ...").
- Topic lock: every spec stays inside its channel's one niche (money / football / kitchen science / how objects work). No off-niche "fun" topics: mixed niches keep a channel in the 5-10 views jail.
- Outliers first: prefer a topic that already beat its channel's average 5-10x on a small channel (research/shorts/scan.json, lab/scan/out/scan.json), told from a better angle; never copy the title.

## Spec format
```json
{ "reel": "tpl-f-ball-panels", "channel": "football", "title": "Why Footballs Have 32 Panels",
  "description": "...", "tags": ["football", "..."],
  "look": "pitch", "music": {"root": 220, "mode": "minor", "bpm": 112},
  "story": "Why 32 panels? -> stitched flat patches -> roundest ball you can sew -> 1970 Telstar look",
  "beats": [
    {"text": "Why did footballs have exactly thirty-two panels?", "scene": "hero", "a": "football", "label": "WHY 32 PANELS?"},
    {"text": "...", "scene": "count", "a": "emoji:⬡", "n": 32, "tag": "32", "word": "thirty-two"} ] }
```
- reel: "tpl-<m|f|c|h>-<topic>" lowercase with dashes, unique. channel: markets | football | cooking | factory.
- look (vary every reel): sunny mint candy ocean night ember grape lime steel pitch. music: root 165-262 Hz, mode major|minor, bpm 96-124.
- scene per line:
  - hero: one object "a", camera moves around it; optional "tag" (yellow price/number plate) that pops on "word".
  - pair: "a" vs "b" side by side; "op" plate (VS, =, OR, >, ->).
  - stamp: object "a" + a big "stamp" word (FAKE, BANNED, 2X, NO) slammed on "word"; "color" hex optional.
  - count: "n" copies of "a" pop in (2-36) + "tag" number on "word".
  - swap: "a" turns into "b" on "word" (flash).
  - zoom: slow macro push into "a"; optional "tag".
- Change the scene every line; never the same object 3 lines in a row. "word" = one word from that line (as spoken).
- Objects: a kit name, or "emoji:🍕" (any emoji, a 3D sticker), or "box:SALT" (a product box with that word, max 12 chars).
  Kit names: banknote, cash stack, flying bills, $100 bill, $20 bill, $10 bill, $2 bill, £50 note, £50 bundle, giant note, trillion note, worn bill, burnt bill, cash bundle, green note, coin, coin pile, penny, pound coin, piggy bank, money bag, wallet, purse, bank card, card reader, vault door, bank window, passbook, cash register, price tag, shopping bag, shop shelf, sales chart, dress, clothes rack, shredder, shredded money, gold seal, pyramid, treasure chest, glass case, gold frame, magnifier, law book, jail bars, police hat, penny press, coin press, metal coil, hard hat, scale, balance scale, phone, uv lamp, house, car, keys, candle, scissors, wanted poster, clock, lighter, envelope, old camera, sponge, light bulb, cement mixer truck, sun hat, shovel, cardboard box, tape roll, frying pan, pan lid, glass of water, fire, kitchen timer, stove knob, pressure gauge, loaf of bread, cherry, chocolate cherry, chocolate egg, half chocolate egg, toy capsule, toy robot, snack cake, cake box, oven, candy box, potato chip, chip bag, delivery truck, soda can, gas tank, tyre, gum pack, gum piece, plate, sink, freezer, glow stick, battery, calendar, molecule, water molecule, heart, glove, pencil, colour pencils, school desk, graphite, pen, pen cap, wall clock, rule book, toothpaste tube, toothbrush, yellow arrow, green tick, brick, brick wall, kitchen scale, match, matchbox, bubble wrap, wooden crate, old computer, microscope, burr, washing machine, jeans, towel, laundry basket, cotton plant, robot arm, red x, microscope view, stopwatch, football, goal, water bottle, brain, energy bar, muscle fibres

## Results
- story4/post/check/<reel>.txt / .jpg = gate result + contact sheet. Failing reels are never queued; fix the spec (shorter label, other
  object) and push again with a new reel id.
