# Voss's mother, 78: white hair bun, round glasses, knitted shawl, long dress, soft wrinkles
b=bpy.data.materials['MAT-rain.body'];tint(b.node_tree,.8,1.0,(.62,.36,.26),.40,.9,wr=.16)
wh=(.66,.64,.62);tint(bpy.data.materials['MAT-rain.hair'].node_tree,0,3.5,wh,.62,.7)
bb=bpy.data.materials['MAT-rain.eyebrows'].node_tree;tint(bb,0,4,(.5,.48,.46),.85)
dress=cloth('RDRESS',(.10,.12,.19),folds=.45,scale=(9,8,3));shawl=cloth('RSHAWL',(.23,.07,.10),weave=150,folds=.5,scale=(8,8,5),sheen=.5);t=shawl.node_tree
gold=mat('RGOLD',(.75,.55,.25),.25,metal=1);slip=mat('RSLIP',(.22,.12,.12),.9,.2,noise=30)
rig.pose.bones['Properties_Character_Rain']['Scarf']=False;rig.update_tag()
hide('GEO-rain-top','GEO-rain-scarf','GEO-rain-hairband','GEO-rain-hair_strand','GEO-rain-jeans','GEO-rain-hair_ponytail')
for s in O['GEO-rain-shoes'].material_slots:s.material=slip
shell('GEO-rain-body','R-dress',lambda p:p.z>.80 and abs(p.x)<.50 and not(p.z>1.262 and math.hypot(p.x,(p.y+.012))<.060),dress,lambda p:.018+.010*max(0,min(1,(abs(p.x)-.3)/.2)) if abs(p.x)>.2 else .022)
shell('GEO-rain-body','R-shawl',lambda p:p.z>1.09 and abs(p.x)<.30 and not(p.z>1.268 and math.hypot(p.x,(p.y+.012))<.062),shawl,lambda p:.036+.012*max(0,min(1,(1.25-p.z)/.15))+.004*math.sin(p.x*70),smooth=9,thick=.010)
def E(rx,ry,cy,z,tilt=0,w=0):return lambda a:((rx+w*math.sin(a*7))*math.sin(a),cy-(ry+w*math.sin(a*7))*math.cos(a),z+tilt*math.cos(a)+w*math.cos(a*5))
rings('R-roll',[E(.050,.054,.000,1.300,-.020,0),E(.062,.068,-.002,1.325,-.026,.001),E(.084,.092,-.006,1.338,-.036,.002),E(.118,.122,-.010,1.318,-.050,.003),E(.142,.138,-.012,1.285,-.060,.004),E(.135,.132,-.014,1.262,-.062,.004),E(.118,.118,-.014,1.245,-.055,.002)],shawl,'DEF-Spine3',thick=.008,sub=2,seg=60)
B=bvh('R-dress')
# skirt: hangs from the waist
def sk(z,g,fl):
    def f(a):
        r=.150+g;return ((r+fl*math.sin(a*9)*.35)*math.sin(a),-.015-(r*.92+fl*math.sin(a*9)*.35)*math.cos(a),z)
    return f
def ws(v):
    z=v[2];d=min(1,max(0,(.86-z)/.30));L=.5+.5*max(-1,min(1,v[0]/.09));lo=min(1,max(0,(.52-z)/.2));q=[('DEF-Hips' if 'DEF-Hips' in D else 'DEF-Spine1',1-d)]
    for s_,w in(('L',L),('R',1-L)):q+=[(TH[s_],d*w*(1-lo)),(KN[s_],d*w*lo)]
    return [x for x in q if x[1]>0]
TH={s:[n for n in D if 'Thigh' in n and n.endswith('.'+s)][-1] for s in 'LR'};KN={s:[n for n in D if ('Knee' in n or 'Shin' in n or 'Calf' in n) and n.endswith('.'+s)][0] for s in 'LR'}
rings('R-skirt',[sk(.95,-.015,0),sk(.90,.008,0),sk(.82,.030,.004),sk(.70,.045,.012),sk(.55,.055,.020),sk(.40,.065,.026),sk(.25,.075,.030),sk(.16,.080,.032)],dress,None,seg=90,sub=1,thick=.006,wt=ws)
# bun
hm=bpy.data.materials['MAT-rain.hair'];bun=mat('RBUN',(.62,.60,.58),.55,.25,noise=14)
P=[]
for i in range(70):
    a=i/69;q=a*math.tau*3.2;r=.040*(1-a*.75);P.append((r*math.cos(q),.105+.030*a,1.585+r*math.sin(q)))
tubem('bun',P,.0135,bun,'DEF-Head',k=10,sub=1)
# glasses
h0=bvh('GEO-rain-head').ray_cast(Vector((0,-1,1.474)),Vector((0,1,0)))[0];GY=h0.y-.008;print('W GY',GY)
eb=O['GEO-rain-eyebrows'].data;zc=[v.co.z for v in eb.vertices]
from collections import defaultdict
for v in eb.vertices:
    near=[w.co.z for w in eb.vertices if abs(w.co.x-v.co.x)<.006];m_=sum(near)/len(near);v.co.z=m_+(v.co.z-m_)*.5+.004
hide('GEO-rain-eyelashes')
# deep smile lines + forehead lines, sunk into the head mesh as fine dark strokes
ln=mat('RLINE',(.30,.14,.09),.8);HB=bvh('GEO-rain-head')
def stroke(P,r):
    Q=[]
    for x,z in P:
        h=HB.ray_cast(Vector((x,-1,z)),Vector((0,1,0)))
        if h[0]:Q.append(h[0]+Vector((0,.0004,0)))
    if len(Q)>2:tubem('line',Q,lambda q:r*math.sin(math.pi*(.08+.84*q)),ln,'DEF-Head',k=6,sub=1)
for s in(-1,1):
    C=Vector((s*.0385,GY,1.470));P=[C+Vector((.034*math.sin(i*math.tau/28),(.012 if math.sin(i*math.tau/28)*s>0 else 0)*abs(math.sin(i*math.tau/28)),.031*math.cos(i*math.tau/28))) for i in range(29)];tubem('rim',P,.0028,gold,'DEF-Head',sub=1)
    tubem('arm',[C+Vector((s*.034,.010,.004)),(s*.088,-.100,1.478),(s*.104,-.03,1.480),(s*.104,.0,1.478)],.0017,gold,'DEF-Head',sub=1)
tubem('bridge',[(-.006,GY,1.474),(0,GY-.004,1.478),(.006,GY,1.474)],.0019,gold,'DEF-Head',sub=1)

for s in(-1,1):
    stroke([(s*x,z) for x,z in((.026,1.437),(.034,1.424),(.040,1.408),(.043,1.390))],.0011)
    stroke([(s*x,z) for x,z in((.022,1.436),(.036,1.430),(.052,1.436))],.0008)
    stroke([(s*x,z) for x,z in((.076,1.476),(.082,1.482),(.088,1.490))],.0008);stroke([(s*x,z) for x,z in((.076,1.466),(.083,1.464),(.089,1.462))],.0008)
for z,w in((1.545,.040),(1.558,.034)):stroke([(x*w,z+.003*math.cos(x*3)) for x in(-1,-.6,-.2,.2,.6,1)],.0008)
