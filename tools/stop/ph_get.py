import json,sys,os,subprocess,concurrent.futures as cf,urllib.request
def J(u):return json.loads(subprocess.run(['curl','-s',u],capture_output=True).stdout)
def one(a):
    try:return one_(a)
    except Exception as e:print('skip',a);return []
def one_(a):
    n,_,r=a.partition(':');r=r or '2k';d=J(f'https://api.polyhaven.com/files/{n}');o=[]
    if 'gltf' in d:
        g=d['gltf'][r]['gltf'];o=[(g['url'],f'a/{n}/{n}.gltf')]+[(v['url'],f'a/{n}/{k}') for k,v in g['include'].items()]
    elif 'hdri' in d:o=[(d['hdri'][r]['hdr']['url'],f'a/{n}.hdr')]
    else:
        for k in('Diffuse','nor_gl','arm','Displacement'):
            if k in d:o.append((d[k][r]['jpg']['url'],f'a/{n}/{k}.jpg'))
    return o
with cf.ThreadPoolExecutor(6) as p:
    L=[x for l in p.map(one,sys.argv[1:]) for x in l]
    def dl(x):
        os.makedirs(os.path.dirname(x[1]),exist_ok=True)
        if not os.path.exists(x[1]):subprocess.run(['curl','-sf','-o',x[1],x[0]])
        return os.path.exists(x[1])
    r=list(p.map(dl,L));print(len(r),sum(r))
