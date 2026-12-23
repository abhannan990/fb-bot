"""Extra takes of single lines in voice 22, for lines where a word came out wrong or the length did not fit.
usage: caramel_retakes.py CARAMEL_DIR retakes.json STORY -> out/<story>_<line>_<spelling>_<seed>.wav"""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(sys.argv[1]).resolve()))
from caramel import CaramelEngine

story = sys.argv[3]
out = Path("out").resolve()
out.mkdir(exist_ok=True)
engine = CaramelEngine()
for line, spellings in json.loads(Path(sys.argv[2]).read_text())[story].items():
    for n, text in enumerate(spellings):
        for seed in (5, 101):
            _, seconds, _ = engine.generate(text, voice="caramel-2-male", style="serious", seed=seed, best_of=3,
                                            output=out / f"{story}_{line}_{n}_{seed}.wav")
            print(story, line, n, seed, round(seconds, 1), text, flush=True)
