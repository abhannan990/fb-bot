# baker: flour-white shirt, apron, tall hat, grey moustache, greying hair, fuller belly
grey=(.42,.40,.38)
for g in bpy.data.node_groups:
    if g.name=='snow.skin':tint(g,.95,.92,(.42,.16,.11),.35,1.05)
tint(bpy.data.materials['snow.skin'].node_tree,1.0,1.25,(.50,.25,.15),.30,.86,wr=.2)
tint(bpy.data.materials['snow.hair'].node_tree,0,3.2,grey,.5,.8)
white=cloth('BWHITE',(.62,.58,.52),folds=.45);apr=cloth('BAPRON',(.42,.09,.05),folds=.5,scale=(7,6,3));trou=cloth('BTROU',(.05,.06,.09),folds=.5);leather=mat('BSHOE',(.05,.022,.012),.4,.2,noise=30)
def belly(p):
    a=math.hypot(p.x*1.15,(p.z-1.0)*1.25);return .014+(.062*math.exp(-(a/.17)**2) if p.y<0 else .012*math.exp(-(a/.17)**2))
j=shell('GEO-snow-shirt','V-shirt',lambda p:True,white,lambda p:belly(p) if abs(p.x)<.19 else .005);hide('GEO-snow-shirt')
def swap(ob,m):
    o=O[ob]
    if not o.material_slots:o.data.materials.append(m)
    for s in o.material_slots:s.material=m
swap('GEO-snow-pants',trou)
for n in('GEO-snow-shoes_base','GEO-snow-shoes_parts','GEO-snow-shoes_bottom'):swap(n,leather)
def body(p):
    bm=bvh('V-shirt','GEO-snow-pants');return bm
B=body(0)
def fr(x,z,d):
    h=B.ray_cast(Vector((x,-1,z)),Vector((0,1,0)));return h[0].y-d if h[0] else None
# apron: bib + wrapped skirt, one sheet with gentle hanging folds
nx,nz=26,34;V=[];F=[];yp={}
for k in range(nz+1):
    z=1.335-(1.335-.52)*k/nz;w=.105+.02*sm if False else (.105+.075*min(1,max(0,(1.335-z)/.24))**1.5 if z>1.07 else .185+.02*(1.07-z))
    for i in range(nx+1):
        u=i/nx*2-1;x=u*w;y=fr(x*.96,z,.012);c=yp.get(i)
        if y is None or (c is not None and z<.93):y=min(y if y is not None else 9,c+.0045*(1 if abs(u)<.8 else 2))
        yp[i]=y;V.append((x,y-(.010*math.sin(u*11+1)*min(1,max(0,(.95-z)/.25))),z))
for k in range(nz):
    for i in range(nx):a=k*(nx+1)+i;F.append((a,a+1,a+nx+2,a+nx+1))
def wa(v):
    z=v[2];up=min(1,max(0,(z-1.0)/.18));dn=min(1,max(0,(.86-z)/.3));L=.5+.5*max(-1,min(1,v[0]/.10));q=[('DEF-Chest',up),('DEF-Spine',(1-up)*(1-dn)),('DEF-Hips',(1-up)*dn*.45),('DEF-Thigh_2.L',(1-up)*dn*.55*L),('DEF-Thigh_2.R',(1-up)*dn*.55*(1-L))];return [x for x in q if x[1]>0]
mesh('apron',V,F,apr,None,thick=.006,sub=1,wt=wa)
def belt(z,g):
    def f(a):
        d=Vector((math.sin(a),-math.cos(a),0));h=B.ray_cast(Vector((0,-.01,z))+d*.6,-d);return tuple(h[0]+d*g)
    return f
rings('aprbelt',[belt(1.045,.014),belt(1.045,.021),belt(1.075,.021),belt(1.075,.014)],apr,'DEF-Spine',seg=48,sub=1)
for s in(-1,1):
    P=[(s*.098,fr(s*.098,1.32,.012),1.32)]
    for q in range(9):
        a=q/8;x=s*(.095-.02*a);y=-.075+.15*a;h=B.ray_cast(Vector((x,y,1.7)),Vector((0,0,-1)))
        if h[0] and h[0].z>1.33:P.append((x,h[0].y,h[0].z+.006))
    tubem('strap',P,.009,apr,'DEF-Chest',sub=1)
# hat
cx,cy=0,.0
hb=bvh('GEO-snow-head','GEO-snow-hair_base')
def hr(a,z):
    d=Vector((math.sin(a),-math.cos(a),0));h=hb.ray_cast(Vector((0,.0,z))+d*.5,-d);return (h[0]-Vector((0,0,z))).length if h[0] else .1
hide('GEO-snow-hair_bun')
z0=1.700;R0=lambda a:hr(a,z0)+.006
def H(k,z,pl=0,t=.012):return lambda a:((R0(a)*k+pl*math.sin(a*11))*math.sin(a),-(R0(a)*k+pl*math.sin(a*11))*math.cos(a)+.012*(z-z0)/.1,z+t*math.cos(a))
rings('hat',[H(1.0,z0),H(1.03,z0+.002),H(1.03,z0+.062),H(1.01,z0+.066),H(1.16,z0+.105,.004),H(1.30,z0+.150,.006),H(1.30,z0+.185,.006),H(1.10,z0+.212,.004),H(.6,z0+.222,.002),H(.08,z0+.220)],white,'DEF-Head',close=True,seg=88,sub=1)
# moustache: hair strands
hm=mat('BMOUS',(.33,.31,.29),.6,.3,noise=60);R=random.Random(4);hd=bvh('GEO-snow-head')
for s in(-1,1):
    for i in range(120):
        u=R.random();x0=s*(-.002+.034*u);z=1.577-.002*u+R.uniform(-.0075,.0065);h=hd.ray_cast(Vector((x0,-1,z)),Vector((0,1,0)))
        if not h[0]:continue
        y=h[0].y;L=.024+.014*u;P=[]
        for q in(0,.35,.7,1):P.append((x0+s*L*q*.95,y-.006-.007*math.sin(math.pi*min(1,q+.25))+.016*q*u*q,z-.010*q-.018*q*q*(.4+u)+.003*R.random()))
        tubem('mous',P,lambda q:.0036*(1-q*.75),hm,'DEF-Head',k=5,sub=1)
