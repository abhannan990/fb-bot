"""Two short narrator lines in Caramel-2 (Apache 2.0) in one delivery style. usage: caramel_take.py CARAMEL_DIR STYLE -> out/<style>_<n>.wav"""
import sys, time
from pathlib import Path

root, style = Path(sys.argv[1]).resolve(), sys.argv[2]
sys.path.insert(0, str(root))
from caramel import CaramelEngine

LINES = ["Every night, German shells fell on the tank crews. So some of them crawled under their tanks to sleep.",
         "Thirty tons of steel made a perfect roof. Then the rain came."]
out = Path("out").resolve()
out.mkdir(exist_ok=True)
engine = CaramelEngine()
for i, line in enumerate(LINES):
    t = time.time()
    _, seconds, _ = engine.generate(line, voice="caramel-2-male", style=style, best_of=4, output=out / f"{style}_{i}.wav")
    print(style, i, f"{seconds:.1f}s audio in {time.time() - t:.0f}s", flush=True)
