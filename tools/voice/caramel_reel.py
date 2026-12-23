"""A whole reel script in Caramel-2 (Apache 2.0), line by line. usage: caramel_reel.py CARAMEL_DIR script.json STYLE -> out/<style>_<line>.wav"""
import json, sys, time
from pathlib import Path

root, style = Path(sys.argv[1]).resolve(), sys.argv[3]
sys.path.insert(0, str(root))
from caramel import CaramelEngine

lines = json.loads(Path(sys.argv[2]).read_text())["lines"]
out = Path("out").resolve()
out.mkdir(exist_ok=True)
engine = CaramelEngine()
for line in lines:
    t = time.time()
    _, seconds, _ = engine.generate(line["text"], voice="caramel-2-male", style=style, best_of=4, output=out / f"{style}_{line['id']}.wav")
    print(style, line["id"], f"{seconds:.1f}s audio in {time.time() - t:.0f}s", flush=True)
