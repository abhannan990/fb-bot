import os, shutil, json, time, traceback
from gradio_client import Client, handle_file
print('HF_TOKEN set:', bool(os.environ.get('HF_TOKEN')), flush=True)
def client(space):
    c = Client(space, verbose=False, token=(None if os.environ.get('HF_ANON') else os.environ.get('HF_TOKEN')) or None)
    return c
def api_dump(c, out, tag):
    try:
        info = c.view_api(return_format='dict', print_info=False)
        json.dump(info, open(os.path.join(out, f'api-{tag}.json'), 'w'), indent=1, default=str)
    except Exception as e: print('view_api failed', e)
def save(src, dst):
    if isinstance(src, dict): src = src.get('video') or src.get('image') or src.get('path') or src.get('value')
    if isinstance(src, dict): src = src.get('path')
    shutil.copy(src, dst); print('saved', dst, os.path.getsize(dst)); return dst
def timed(f, *a, **k):
    t = time.time()
    try: r = f(*a, **k); print('ok', round(time.time() - t, 1), 's'); return r
    except Exception as e: print('FAIL', round(time.time() - t, 1), 's', repr(e)[:600]); traceback.print_exc(limit=2); return None
