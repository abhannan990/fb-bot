"""UniRig auto-rig test through a public ZeroGPU Space (UniRig = MIT, VAST-AI-Research).
python tools/probe/unirig.py OUT <space> <model.glb>  -> OUT/<name>-rigged.glb + api dump + bone report"""
import os, sys, json
sys.path.insert(0, os.path.dirname(__file__))
from common import client, api_dump, save, timed, handle_file
out, space, glb = sys.argv[1], sys.argv[2], sys.argv[3]
name = os.path.splitext(os.path.basename(glb))[0]; tag = space.replace('/', '_')
c = client(space); api_dump(c, out, tag)
r = timed(c.predict, handle_file(glb), api_name='/rig_model')
print('result', str(r)[:500])
if r and r[0]:
    dst = save(r[0], os.path.join(out, f'{name}-{tag}-rigged.glb'))
    try:   # quick report: does it have a skin and how many joints
        import struct
        b = open(dst, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; js = json.loads(b[20:20 + n])
        sk = js.get('skins', []); print('skins', len(sk), 'joints', [len(s.get('joints', [])) for s in sk])
        print('bones', [js['nodes'][j].get('name') for j in (sk[0]['joints'] if sk else [])][:80])
    except Exception as e: print('report fail', e)
