"""props inside skin: mask, strap, hair, hood, cloak, stick, lantern against head, neck and hands, every 6th frame.  python clipscan.py K [simdir] -> /tmp/clip_K.json"""
import sys,os;D0=os.path.dirname(os.path.abspath(__file__))+'/';K=sys.argv[1];SDX=D0
src=open(D0+'render.py').read();a_=src.index('# ---------------- render\n');sys.argv=['x','toon',K,sys.argv[3] if len(sys.argv)>3 else 'every:6','.1','1','/tmp/none',SDX]
exec(compile(src[:a_].replace('__file__',repr(D0+'render.py')),'render','exec'))
from mathutils.bvhtree import BVHTree
import json
out=[]
def scan(i):
    frame(i)
    bpy.context.view_layer.update();b=OB['body'];V=[v.co.copy() for v in b.data.vertices];hz=P0[BI['neck_01']];hd=[p for p in b.data.polygons]
    hand=np.array([p.material_index==1 for p in hd]);T=BVHTree.FromPolygons(V,[tuple(p.vertices) for p in hd])
    ec={};[ec.__setitem__(e,ec.get(e,0)+1) for p in hd for e in p.edge_keys];bv={v for e,c_ in ec.items() if c_==1 for v in e};rim=np.array([any(v in bv for v in p.vertices) for p in hd])   # open edge under the clothes
    hv_=ANI['body'][1]
    P=[o for o in bpy.data.objects if o.type=='MESH' and not o.hide_render and (G(o.name) in('mask','strap','hood','cloak') or o.name=='stick' or o in E['lamp'])]
    for o in P:
        nm=G(o.name) or('stick' if o.name=='stick' else 'lantern');M=o.matrix_world;w=0;at_=None
        for v in o.data.vertices:
            p=M@v.co;l,n,ix,ds=T.find_nearest(p,.06)
            if l is None or rim[ix] or (hand[ix] and nm in('stick','lantern')):continue   # he holds these
            if (p-l).dot(n)<0:
                if ds>w:w=ds;at_=b.data.vertices[b.data.polygons[ix].vertices[0]].index
        if w>.004:out.append(dict(f=i,prop=nm,mm=round(w*1000,1),rest=[round(float(q),3) for q in (REST['body'][hv_[at_]] if at_ is not None else (0,0,0))]))
for i_ in FL:scan(i_)
json.dump(out,open('/tmp/clip_'+sys.argv[2]+'.json','w'));m={}
for x in out:m.setdefault(x['prop'],[]).append(x['mm'])
print('Z',sys.argv[2],len(FL),'frames',{k:(len(v),max(v)) for k,v in m.items()})
