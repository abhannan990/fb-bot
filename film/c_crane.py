# rich care-home owner: pale, black suit and tie, homburg hat, round gold glasses, thin moustache
for g in bpy.data.node_groups:
    if g.name=='snow.skin':tint(g,.8,.9,(.52,.25,.20),.55,1.0)
tint(bpy.data.materials['snow.skin'].node_tree,.75,2.2,(.68,.42,.31),.74,.8,wr=.10)
tint(bpy.data.materials['snow.hair'].node_tree,.2,.5,(.05,.03,.025),.5)
suit=cloth('CSUIT',(.020,.021,.030),rough=.72,folds=.38,sheen=.08);vest=cloth('CVEST',(.15,.018,.04),rough=.5,folds=.12);wh=cloth('CSHIRT',(.68,.68,.70),folds=.12);shoe=mat('CSHOE',(.008,.007,.007),.12);gold=mat('CGOLD',(.85,.55,.16),.2,metal=1);blk=mat('CBLK',(.012,.011,.014),.5,.1,noise=40);band=mat('CBAND',(.10,.012,.03),.35)
def swap(ob,m):
    o=O[ob]
    if not o.material_slots:o.data.materials.append(m)
    for s in o.material_slots:s.material=m
swap('GEO-snow-pants',suit)
for n in('GEO-snow-shoes_base','GEO-snow-shoes_parts','GEO-snow-shoes_bottom'):swap(n,shoe)
def ss(a,b,x):x=max(0,min(1,(x-a)/(b-a)));return x*x*(3-2*x)
shell('GEO-snow-shirt','C-jacket',lambda p:abs(p.x)<.325,suit,lambda p:(.018+.012*max(0,min(1,(1.0-p.z)/.13)))*(1-ss(.245,.30,abs(p.x)))-.004*ss(.245,.30,abs(p.x)))
shell('GEO-snow-body','C-sleeve',lambda p:.215<abs(p.x)<.66 and p.z<1.5,suit,lambda p:.004+.030*ss(.235,.285,abs(p.x))-.010*ss(.33,.45,abs(p.x))+.006*ss(.5,.65,abs(p.x))+.003*math.sin(abs(p.x)*85)*math.sin(p.y*60+1)*ss(.3,.4,abs(p.x)),smooth=3)
shell('GEO-snow-body','C-cuff',lambda p:.62<abs(p.x)<.685 and p.z<1.5,wh,lambda p:.010,smooth=2)
hide('GEO-snow-shirt')
B=bvh('C-jacket','GEO-snow-pants');BN=bvh('C-jacket','GEO-snow-head','GEO-snow-body');satin=mat('CSATIN',(.022,.022,.030),.28)
def fr(x,z,d):
    h=BN.ray_cast(Vector((x,-1,z)),Vector((0,1,0)));y=h[0].y if h[0] else -.05
    if z>1.36:y=min(y,-.062-.03*(1.47-z)/.11)
    return y-d
def sheet(n,rows,m,bone,thick=.005,sub=1,k=8):
    V=[];F=[]
    for z,x0,x1,d in rows:
        for i in range(k+1):x=x0+(x1-x0)*i/k;V.append((x,fr(x,z,d),z))
    for r in range(len(rows)-1):
        for i in range(k):a=r*(k+1)+i;F.append((a,a+1,a+k+2,a+k+1))
    return mesh(n,V,F,m,bone,thick=thick,sub=sub)
Z=[1.455-.022*i for i in range(14)];vw=lambda z:.062*max(.02,(z-1.155)/.30)**.8
sheet('vee',[(z,-vw(z)-.012,vw(z)+.012,.013) for z in Z if z>1.17],wh,'DEF-Chest')
sheet('vst',[(z,-vw(z)*1.2-.004,vw(z)*1.2+.004,.016) for z in Z if 1.165<z<1.27],vest,'DEF-Chest')
for s in(-1,1):   # lapels with a notch
    sheet('lapel',[(z,s*vw(z),s*(vw(z)+(.050 if z>1.36 else .050*max(.05,(z-1.16)/.2))*(1 if not 1.335<z<1.36 else .55)),.021) for z in Z],satin,'DEF-Chest',thick=.007)
tz=[1.445,1.43,1.412,1.400,1.34,1.26,1.18];tw=[.012,.017,.013,.010,.015,.020,.022]
sheet('tie',[(z,-w,w,.026) for z,w in zip(tz,tw)],band,'DEF-Chest',thick=.006,k=2)
hd=bvh('GEO-snow-head')
def rr(z,cy,g,dz=0):
    def f(a):
        d=Vector((math.sin(a),-math.cos(a),0));h=hd.ray_cast(Vector((0,cy,z))+d*.4,-d);p=(h[0]-Vector((0,cy,z))).length if h[0] else .06;p=min(p,.085);return (d.x*(p+g),cy+d.y*(p+g),z-dz*math.cos(a))
    return f
rings('coll',[rr(1.425,.005,.003,.016),rr(1.478,.005,.004,.016),rr(1.476,.005,.010,.018),rr(1.432,.005,.020,.026)],wh,'DEF-Neck',thick=.004,sub=1,seg=44)
# jacket skirt over the hips
def bel(z,g):
    return lambda a:((.168+g)*math.sin(a),-.012-(.122+g)*math.cos(a),z)
rings('skirt',[bel(.955,-.012),bel(.92,.004),bel(.86,.012),bel(.80,.016),bel(.745,.018)],suit,'DEF-Hips',thick=.007,sub=1,seg=48)
for z in(1.13,1.06,.99):
    c=(0.012,fr(0.012,z,.016),z);V=[(c[0],c[1]-.004,z)]+[(c[0]+.010*math.sin(i*math.tau/16),c[1],z+.010*math.cos(i*math.tau/16)) for i in range(16)];mesh('btn',V,[(0,1+i,1+(i+1)%16) for i in range(16)],blk,'DEF-Chest' if z>1.1 else 'DEF-Spine',sub=1)
sheet('pocketsq',[(1.300,.095,.135,.017),(1.318,.097,.140,.018)],band,'DEF-Chest',k=4)
# hat
hb=bvh('GEO-snow-head','GEO-snow-hair_base');z0=1.695
def hr(a):
    d=Vector((math.sin(a),-math.cos(a),0));h=hb.ray_cast(Vector((0,.0,z0))+d*.5,-d);return ((h[0]-Vector((0,0,z0))).length if h[0] else .1)+.007
def H(k,z,g=0,t=.014,up=0,pinch=0):return lambda a:((hr(a)*k+g)*math.sin(a),-(hr(a)*k+g)*math.cos(a),z+t*math.cos(a)+up*math.sin(a)**2-pinch*math.exp(-(math.sin(a)/.35)**2))
rings('brim',[H(1,z0-.004),H(1,z0,.022,up=.003),H(1,z0+.001,.045,up=.014),H(1,z0+.008,.056,up=.026),H(1,z0+.012,.054,up=.028),H(1,z0+.006,.044,up=.016),H(1,z0+.006,.02,up=.004),H(1.0,z0+.008)],blk,'DEF-Head',seg=60,sub=1)
rings('crown',[H(1.0,z0),H(1.01,z0+.05),H(.99,z0+.10),H(.93,z0+.128),H(.80,z0+.140),H(.60,z0+.134),H(.35,z0+.112),H(.05,z0+.102)],blk,'DEF-Head',close=True,seg=60,sub=1)
rings('hband',[H(1.0,z0+.006,.001),H(1.0,z0+.006,.004),H(1.01,z0+.036,.004),H(1.01,z0+.036,.001)],band,'DEF-Head',seg=60,sub=1)
# round glasses
h0=bvh('GEO-snow-head','GEO-snow-eyes').ray_cast(Vector((0,-1,1.627)),Vector((0,1,0)))[0];GY=h0.y-.007;print('W GY',GY)
for s in(-1,1):
    C=Vector((s*.0405,GY,1.624));P=[C+Vector((.031*math.sin(i*math.tau/28)*(1),abs(.031*math.sin(i*math.tau/28)*s+.0)*.18 if math.sin(i*math.tau/28)*s>0 else 0,.030*math.cos(i*math.tau/28))) for i in range(29)];tubem('rim',P,.0026,gold,'DEF-Head',sub=1)
    tubem('arm',[C+Vector((s*.031,.006,.006)),(s*.090,-.105,1.632),(s*.108,-.04,1.634),(s*.108,.0,1.632)],.0017,gold,'DEF-Head',sub=1)
tubem('bridge',[(-.011,GY,1.627),(0,GY-.004,1.632),(.011,GY,1.627)],.0018,gold,'DEF-Head',sub=1)
hm=mat('CMOUS',(.03,.02,.018),.5,.3,noise=60);R=random.Random(4)
for s in(-1,1):
    for i in range(60):
        u=R.random();x0=s*(.003+.032*u);z=1.572-.006*u+R.uniform(-.0022,.0022);h=hd.ray_cast(Vector((x0,-1,z)),Vector((0,1,0)))
        if h[0]:tubem('mous',[(x0+s*.014*q,h[0].y-.0035-.002*math.sin(math.pi*q)+.006*q*u,z-.003*q) for q in(0,.35,.7,1)],lambda q:.0018*(1-q*.8),hm,'DEF-Head',k=5,sub=0)
