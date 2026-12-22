"""story sets: bakery (night/day), room (Rosa's cold room), office (Mr. Crane). Camera looks along +y, floor z=0"""
import bpy,math,random
from mathutils import Vector
import alley
from alley import mat,boxes,lathe,tube,light
R=random.Random(21);TX='/home/user/bl/tex/'
def tmat(n,img,scale=(1,1,1),tint=(1,1,1),rough=.8,bump=.3,dark=1):
    m=mat(n,tint,rough);t=m.node_tree;N=t.nodes.new;b=t.nodes['Principled BSDF'];i=N('ShaderNodeTexImage');i.image=bpy.data.images.load(TX+img,check_existing=True);i.projection='BOX';i.projection_blend=.25
    tc=N('ShaderNodeTexCoord');mp=N('ShaderNodeMapping');mp.inputs['Scale'].default_value=scale;t.links.new(tc.outputs['Object'],mp.inputs[0]);t.links.new(mp.outputs[0],i.inputs[0])
    x=N('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs['Factor'].default_value=1;t.links.new(i.outputs[0],x.inputs['A']);x.inputs['B'].default_value=(*[c*dark for c in tint],1);t.links.new(x.outputs['Result'],b.inputs['Base Color'])
    bp=N('ShaderNodeBump');bp.inputs['Strength'].default_value=bump;bp.inputs['Distance'].default_value=.02;t.links.new(i.outputs[0],bp.inputs['Height']);t.links.new(bp.outputs[0],b.inputs['Normal']);return m
def planks(n,x0,x1,y0,y1,m,w=.16,z=0):
    B=[];x=x0
    while x<x1:
        y=y0-R.random()*1.2
        while y<y1:L=R.uniform(1.2,2.2);B.append((x+w/2,y+L/2,z-.02,w-.006,L-.006,.04,0,R.choice([.6,.75,.85,1,1.1,1.25])));y+=L
        x+=w
    return boxes(n,B,m,.004)
def shell(X,Y0,Y1,H,wm,fm,trim,wains=None,wh=1.0,win=None,skirt=.14):
    planks('floor',-X,X,Y0,Y1,fm);T=.12;boxes('under',[(0,(Y0+Y1)/2,-.09,2*X+.4,Y1-Y0+.4,.06)],mat('und',(.01,.008,.006),1),0)
    # back wall with a window hole (cx,cz,w,h) or solid
    if win:
        cx,cz,w,h=win;boxes('wb',[((-X+cx-w/2)/2,Y1+T/2,H/2,(cx-w/2)+X,T,H),((X+cx+w/2)/2,Y1+T/2,H/2,X-(cx+w/2),T,H),(cx,Y1+T/2,(cz-h/2)/2,w,T,cz-h/2),(cx,Y1+T/2,(H+cz+h/2)/2,w,T,H-cz-h/2)],wm,0)
    else:boxes('wb',[(0,Y1+T/2,H/2,2*X,T,H)],wm,0)
    boxes('ws',[(-X-T/2,(Y0+Y1)/2,H/2,T,Y1-Y0,H),(X+T/2,(Y0+Y1)/2,H/2,T,Y1-Y0,H)],wm,0);boxes('wf',[(0,Y0-T/2,H/2,2*X,T,H)],wm,0);boxes('ceil',[(0,(Y0+Y1)/2,H+.05,2*X,Y1-Y0,.1)],wm,0)
    b=[(0,Y1-.015,skirt/2,2*X,.03,skirt),(-X+.015,(Y0+Y1)/2,skirt/2,.03,Y1-Y0,skirt),(X-.015,(Y0+Y1)/2,skirt/2,.03,Y1-Y0,skirt),(0,Y1-.03,H-.05,2*X,.07,.1),(-X+.03,(Y0+Y1)/2,H-.05,.07,Y1-Y0,.1),(X-.03,(Y0+Y1)/2,H-.05,.07,Y1-Y0,.1)]
    if wains:
        q=[]
        for i in range(int(2*X/.13)+1):q.append((-X+.065+i*.13,Y1-.02,wh/2,.122,.035,wh,0,R.uniform(.85,1.12)))
        for i in range(int((Y1-Y0)/.13)+1):
            for s in(-1,1):q.append((s*(X-.02),Y0+.065+i*.13,wh/2,.035,.122,wh,0,R.uniform(.85,1.12)))
        if fm.name=='fl' and H==2.9 and Y0==-3.0:q+=[(-X+.065+i*.13,Y0+.02,wh/2,.122,.035,wh,0,R.uniform(.85,1.12)) for i in range(int(2*X/.13)+1)];b.append((0,Y0+.035,wh+.02,2*X,.07,.05))
        boxes('wains',q,wains,.008);b+=[(0,Y1-.035,wh+.02,2*X,.07,.05),(-X+.035,(Y0+Y1)/2,wh+.02,.07,Y1-Y0,.05),(X-.035,(Y0+Y1)/2,wh+.02,.07,Y1-Y0,.05)]
    boxes('trim',b,trim,.008)
def window(cx,Y1,cz,w,h,trim,glass,sill=True,panes=(2,3)):
    y=Y1+.03;B=[(cx-w/2-.03,y,cz,.08,.16,h+.12),(cx+w/2+.03,y,cz,.08,.16,h+.12),(cx,y,cz+h/2+.03,w+.14,.16,.08),(cx,y-.03,cz-h/2-.04,w+.24,.24,.06)]
    for i in range(1,panes[0]):B.append((cx-w/2+w*i/panes[0],y+.02,cz,.035,.05,h))
    for i in range(1,panes[1]):B.append((cx,y+.02,cz-h/2+h*i/panes[1],w,.05,.03))
    boxes('win',B,trim,.008);boxes('glass',[(cx,y+.05,cz,w,.006,h)],glass,0)
def outside(Y1,col,e,X=3,day=False):
    """what you see through the window"""
    s=mat('sky',col,1,emit=e);boxes('sky',[(0,Y1+6,2,16,.1,9)],s,0)
    if not day:
        d=mat('far',(.02,.022,.045),.9);l=mat('fl',(1,.6,.25),1,emit=1.6);boxes('fh',[(-3+i*1.6,Y1+4.5,1.2+R.random(),1.5,.4,3.4+R.random()*2) for i in range(5)],d,0);boxes('flw',[(-3.2+i*.8,Y1+4.27,1+R.random()*2.2,.26,.02,.4) for i in range(9) if R.random()<.55],l,0)
    else:
        d=mat('far',(.62,.42,.30),.9);boxes('fh',[(-3+i*1.6,Y1+4.5,.6+R.random(),1.5,.4,2.8+R.random()*1.4) for i in range(5)],d,0)
def loafmesh(name='LOAF',L=.165,W=.072,H=.066,cuts=(-.52,-.02,.48)):
    if name in bpy.data.meshes:return bpy.data.meshes[name]
    n,k=28,40;V=[];F=[];C=[]
    for j in range(k+1):
        for i in range(n):
            th=math.pi*j/k;a=math.tau*i/n;x=math.copysign(abs(math.cos(th))**.85,math.cos(th));s=math.sin(th)**.75;y,z=s*math.cos(a),s*math.sin(a)
            cut=max(0,min(1,2-min(abs(x+.22*y-g) for g in cuts)/.055)) if z>.12 and cuts else 0;q=1-.16*cut+.018*math.sin(9*x+4*y)+.012*math.sin(23*a+11*x);V.append((x*L,y*W*q,(z*(H if z>0 else H*.68))*q))
            c=Vector((.42,.165,.045))*(1.15-.45*max(0,z)*(.6+.4*math.sin(7*x+3*y))+.12*math.sin(19*x+5*z));c=c*(1-cut)+Vector((.90,.62,.30))*cut;C.append((*c,1))
    for j in range(k):
        for i in range(n):F.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    me=bpy.data.meshes.new(name);me.from_pydata(V,[],F);cr=me.color_attributes.new('tone','FLOAT_COLOR','POINT')
    for i,c in enumerate(C):cr.data[i].color=c
    m=bpy.data.materials.get('breadm')
    if not m:
        m=mat('breadm',(.6,.3,.1),.6);t=m.node_tree;at=t.nodes.new('ShaderNodeAttribute');at.attribute_name='tone';b=t.nodes['Principled BSDF'];t.links.new(at.outputs['Color'],b.inputs['Base Color']);nz=t.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=60;bp=t.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.5;bp.inputs['Distance'].default_value=.004;tc=t.nodes.new('ShaderNodeTexCoord');t.links.new(tc.outputs['Object'],nz.inputs['Vector']);t.links.new(nz.outputs['Fac'],bp.inputs['Height']);t.links.new(bp.outputs['Normal'],b.inputs['Normal'])
    me.materials.append(m)
    for p in me.polygons:p.use_smooth=True
    return me
def loaf(loc,rot=(0,0,0),s=1,kind='LOAF',name='loaf'):
    me=loafmesh(kind,*{'LOAF':(.165,.072,.066,(-.52,-.02,.48)),'BAG':(.30,.042,.040,(-.7,-.35,0,.35,.7)),'BUN':(.062,.058,.045,()),'RND':(.115,.11,.075,(-.35,.35))}[kind]);o=bpy.data.objects.new(name,me);o.location=loc;o.rotation_euler=rot;o.scale=(s,)*3;bpy.context.collection.objects.link(o);return o
def sheetcloth(n,cx,cy,z,w,d,drop,m):
    """tablecloth / blanket hanging over a box edge"""
    V=[];F=[];a=30;b=24
    for j in range(b+1):
        for i in range(a+1):
            u=(i/a-.5)*(w+2*drop);v=(j/b-.5)*(d+2*drop);ex=max(0,abs(u)-w/2);ey=max(0,abs(v)-d/2);e=max(ex,ey);x=max(-w/2-.012-ex*.12,min(w/2+.012+ex*.12,u));y=max(-d/2-.012-ey*.12,min(d/2+.012+ey*.12,v));V.append((cx+x+.012*math.sin(v*22)*min(1,ex/.08),cy+y+.012*math.sin(u*22)*min(1,ey/.08),z-e))
    for j in range(b):
        for i in range(a):k=j*(a+1)+i;F.append((k,k+1,k+a+2,k+a+1))
    me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);me.materials.append(m);o=bpy.data.objects.new(n,me);bpy.context.collection.objects.link(o)
    for p in me.polygons:p.use_smooth=True
    s=o.modifiers.new('s','SOLIDIFY');s.thickness=.012;return o
def lampshade(x,y,z,H,col,e,glow=16,r=.17):
    dk=mat('lampm',(.05,.09,.08),.35,metal=.3);tube('cord',[(x,y,H),(x,y,z+.16)],.006,dk);lathe('lsh',[(.025,.16),(.05,.13),(r*.95,.0),(r,-.02)],dk,(x,y,z),inkw=0);lathe('lb',[(0,-.05),(.035,-.035),(.045,.0),(.03,.05),(0,.06)],mat('lbm',col,.5,emit=glow),(x,y,z+.0),inkw=0);return light('POINT',(x,y,z-.10),col,e,.06)
def world(c,s):
    w=bpy.data.worlds.new('W');bpy.context.scene.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=(*c,1);b.inputs[1].default_value=s
def crockery(n,p,m,loc):return lathe(n,p,m,loc,inkw=0)
def bakery(day=False):
    X,Y0,Y1,H=2.5,-3.2,3.0,2.9
    wall=tmat('plw','painted_plaster_wall.jpg',(.5,.5,.5),(1.0,.84,.64) if day else (1.0,.72,.46),.85,.35);fl=mat('fl',(.27,.145,.07),.5,.35,noise=5,rand=1);tr=mat('tr',(.085,.15,.14),.5,.2,noise=6);wn=mat('wn',(.10,.19,.175),.5,.15,noise=6,rand=1);wood=mat('wood',(.36,.19,.085),.55,.35,noise=5,rand=1);dark=mat('dark',(.03,.03,.035),.4,metal=.5);wh=mat('wht',(.75,.70,.62),.4)
    shell(X,Y0,Y1,H,wall,fl,tr,wn,1.0,win=(-1.15,1.62,1.25,1.15));window(-1.15,Y1,1.62,1.25,1.15,tr,mat('gls',(.9,.95,1),.03))
    g=bpy.data.materials['gls'].node_tree.nodes['Principled BSDF'];g.inputs['Transmission Weight'].default_value=1;g.inputs['Alpha'].default_value=.25
    outside(Y1,(.55,.75,1) if day else (.03,.05,.13),2.2 if day else .3,day=day)
    # shelves of bread on the back wall
    B=[]
    for z in(1.22,1.62,2.02):B.append((1.05,Y1-.16,z,2.3,.30,.035))
    B+=[(-.08,Y1-.16,1.62,.04,.30,1.0),(2.18,Y1-.16,1.62,.04,.30,1.0)];boxes('shelf',B,wood,.006)
    for z in(1.22,1.62,2.02):
        x=.10
        while x<2.0:
            k=R.choice(['LOAF','LOAF','RND','BUN']);s=R.uniform(.9,1.05)
            if k=='LOAF':loaf((x+.08,Y1-.18,z+.066),(0,0,math.pi/2+R.uniform(-.15,.15)),s);x+=.19
            elif k=='RND':loaf((x+.12,Y1-.17,z+.07),(0,0,R.random()*3),s,'RND');x+=.27
            else:
                for q in range(3):loaf((x+.06,Y1-.08-.10*q,z+.05),(0,0,R.random()*3),s,'BUN')
                loaf((x+.06,Y1-.13,z+.10),(0,0,1),s,'BUN');x+=.14
    # basket of baguettes
    bk=mat('bask',(.34,.20,.08),.8,.3,noise=40);lathe('basket',[(.14,0),(.17,.03),(.20,.45),(.21,.47),(.19,.46),(.16,.05),(0,.04)],bk,(-.32,Y1-.28,0),inkw=0)
    for i in range(7):a=i*.9;loaf((-.32+.08*math.cos(a),Y1-.28+.08*math.sin(a),.55+R.uniform(-.03,.05)),(R.uniform(-.12,.12),-math.pi/2+R.uniform(-.14,.14),a),1,'BAG')
    # oven on the right wall: brick arch and glowing mouth
    br=mat('obr',(.32,.12,.08),.8,.3,noise=3,rand=1);q=[]
    for r in range(24):
        for i in range(8):q.append((X-.22,.55+i*.2+(r%2)*.1,.045+r*.09,.44,.19,.082,0,R.choice([.6,.8,1,1.15])))
    boxes('oven',[b for b in q if not(.85<b[1]<1.75 and .75<b[2]<1.28)],br,.006);boxes('ovmouth',[(X-.12,1.3,1.02,.2,.9,.52)],mat('fire',(1,.32,.05),1,emit=5),0);boxes('ovsill',[(X-.46,1.3,.74,.10,1.05,.05)],dark,.006);light('AREA',(X-.55,1.3,1.02),(1,.42,.12),26,.5,(0,math.radians(-90),0),'ovl')
    # counter in front
    boxes('ctr',[(.35+i*.2-1.1,.05,.45,.193,.52,.86,0,R.uniform(.85,1.1)) for i in range(12)],wn,.008);boxes('ctop',[(.35,.0,.91,2.62,.72,.05)],wood,.012)
    for x,k,s in((-.62,'LOAF',1),(-.36,'LOAF',1.02),(1.25,'RND',1),(1.42,'RND',.95)):o=loaf((x,.02,.982 if k=='LOAF' else .986),(0,0,1.35),s,k,'CTR%s'%x)
    lathe('stand',[(0,0),(.09,.0),(.10,.012),(.02,.03),(.02,.14),(.16,.155),(.165,.165),(0,.16)],wh,(.98,.08,.935),inkw=0)
    for i in range(6):loaf((.98+.085*math.cos(i*1.05),.08+.085*math.sin(i*1.05),1.145),(0,0,i),.85,'BUN')
    lathe('jar',[(0,0),(.06,0),(.065,.02),(.065,.14),(.05,.16),(.055,.17),(.055,.19),(0,.20)],mat('jarm',(.55,.32,.10),.15),(-1.0,.14,.935),inkw=0)
    # door on the left wall
    boxes('dr',[(-X+.03,-1.3+i*.19,1.05,.05,.183,2.1,0,R.uniform(.8,1.1)) for i in range(5)],mat('drm',(.30,.09,.055),.5,.25,noise=5,rand=1),.006);boxes('drf',[(-X+.02,-1.44,1.08,.09,.09,2.2),(-X+.02,-.42,1.08,.09,.09,2.2),(-X+.02,-.93,2.18,.09,1.12,.09)],tr,.008);lathe('knob',[(0,-.03),(.03,-.02),(.03,.02),(0,.03)],mat('kn',(.8,.55,.2),.25,metal=1),(-X+.09,-.58,1.02),inkw=0)
    # flour sacks
    sk=mat('sack',(.55,.45,.31),.95,.2,noise=8)
    for x,y,s in((-2.1,2.45,1),(-1.72,2.6,.85),(-2.12,1.95,.8)):lathe('sack',[(0,0),(.20*s,.01),(.25*s,.10),(.25*s,.30*s),(.19*s,.46*s),(.09*s,.52*s),(.12*s,.60*s),(0,.58*s)],sk,(x,y,0),inkw=0)
    # street side: shop window and door seen when we look back at the room
    boxes('fsky',[(.75,Y0+.02,1.62,1.7,.012,1.25)],bpy.data.materials['sky'],0);fr=[(.75+k*.88,Y0+.05,1.62,.08,.10,1.40) for k in(-1,1)]+[(.75,Y0+.05,1.62+k*.66,1.84,.10,.08) for k in(-1,1)]+[(.75+k*.29,Y0+.05,1.62,.035,.05,1.25) for k in(-1,1)]+[(.75,Y0+.05,1.72,1.7,.05,.03)]
    if not day:boxes('fbld',[(.75-.7+i*.5,Y0+.03,1.0+.22+.12*(i%2),.42,.01,.62+.3*(i%2)) for i in range(4)],mat('fbd',(.012,.014,.03),1),0);boxes('flit',[(.2+i*.5,Y0+.037,1.32+.12*(i%2),.09,.006,.13) for i in(0,1,2)],mat('flt',(1,.6,.25),1,emit=1.4),0)
    boxes('ffr',fr,tr,.008);boxes('fdoor',[(-1.05+i*.19-.38,Y0+.03,1.05,.183,.05,2.1,0,R.uniform(.8,1.1)) for i in range(5)],bpy.data.materials['drm'],.006);boxes('fdf',[(-1.57,Y0+.03,1.08,.09,.09,2.2),(-.55,Y0+.03,1.08,.09,.09,2.2),(-1.06,Y0+.03,2.18,1.12,.09,.09)],tr,.008);boxes('fw',[(-X+.065+i*.13,Y0+.015,.45,.122,.03,.9,0,R.uniform(.85,1.12)) for i in range(int(2*X/.13)+1) if not -1.62<-X+.065+i*.13<-.5],wn,.008)
    if day:world((.75,.85,1),.55);light('AREA',(-1.15,Y1+.4,1.9),(1,.86,.62),170,1.2,(math.radians(-72),0,math.radians(-14)),'sun');light('AREA',(0,-1.2,2.75),(1,.93,.82),60,2.6,(0,0,0),'fill');lampshade(.4,.6,2.25,H,(1,.75,.42),18)
    else:world((.10,.12,.22),.35);lampshade(-.55,.5,2.2,H,(1,.66,.30),75);lampshade(1.0,.6,2.2,H,(1,.66,.30),75);light('AREA',(-1.15,Y1+.3,1.8),(.4,.55,1),40,1.1,(math.radians(-80),0,0),'moon');light('AREA',(0,-1.6,2.7),(1,.74,.5),22,2.2,(math.radians(15),0,0),'fill')
def room():
    X,Y0,Y1,H=2.2,-3.2,2.5,2.55
    wall=tmat('plw','white_plaster_rough_01.jpg',(.45,.45,.45),(.58,.60,.66),.92,.9);fl=mat('fl',(.16,.11,.085),.7,.4,noise=5,rand=1);tr=mat('tr',(.17,.14,.12),.7,.3,noise=6);wood=mat('wood',(.24,.14,.08),.65,.35,noise=5,rand=1);brick=mat('bk',(.30,.12,.085),.85,.3,noise=3,rand=1)
    shell(X,Y0,Y1,H,wall,fl,tr,win=(.95,1.45,.95,1.05));window(.95,Y1,1.45,.95,1.05,tr,mat('gls',(.9,.95,1),.05),panes=(2,2));g=bpy.data.materials['gls'].node_tree.nodes['Principled BSDF'];g.inputs['Transmission Weight'].default_value=1;g.inputs['Alpha'].default_value=.3;outside(Y1,(.03,.05,.13),.8)
    # plaster fallen off: bricks showing
    q=[]
    for r in range(13):
        for i in range(7):
            x=-1.75+i*.2+(r%2)*.1;z=1.05+r*.075
            if ((x+1.15)/.62)**2+((z-1.5)/.48)**2<1+.25*math.sin(i*3+r*2):q.append((x,Y1-.005,z,.19,.05,.067,0,R.choice([.6,.8,1,1.1])))
    boxes('patch',q,brick,.005)
    # armchair for Rosa, back to the wall
    ch=mat('chair',(.17,.075,.06),.9,.3,noise=5);cx,cy=.10,1.25
    boxes('seat',[(cx,cy,.24,.66,.60,.26)],ch,.05);boxes('cush',[(cx,cy-.03,.42,.52,.52,.13)],ch,.055);boxes('back',[(cx,cy+.30,.72,.66,.16,.86)],ch,.07)
    for s in(-1,1):boxes('arm',[(cx+s*.36,cy-.02,.40,.13,.62,.50)],ch,.055);lathe('leg',[(0,0),(.025,0),(.035,.12),(0,.12)],wood,(cx+s*.30,cy-.25,0),inkw=0)
    # wool blanket over her lap and knees
    V=[];F=[];na,nb=26,40;path=[(1.20,.64),(1.10,.665),(.98,.665),(.86,.655),(.77,.625),(.735,.55),(.728,.42),(.722,.28),(.715,.15)]
    L=[0]
    for p,q in zip(path,path[1:]):L.append(L[-1]+math.hypot(q[0]-p[0],q[1]-p[1]))
    for j in range(nb+1):
        s_=j/nb*L[-1];k=max(i for i in range(len(L)) if L[i]<=s_+1e-9);k=min(k,len(L)-2);u=(s_-L[k])/(L[k+1]-L[k]);y=path[k][0]+(path[k+1][0]-path[k][0])*u;z=path[k][1]+(path[k+1][1]-path[k][1])*u;dn=max(0,min(1,(s_-.42)/.3))
        for i in range(na+1):
            a=i/na*2-1;leg=.022*math.cos(a*math.pi*1.55)-.012;side=max(0,abs(a)-.8)/.2;fold=dn*.014*math.sin(a*13+1.5*math.sin(j*.2));V.append((cx+a*(.265+.03*dn),y-fold-(leg*dn),z+leg*(1-dn)*1.2-.05*side**2*(1-dn)+.004*math.sin(a*9+j*.6)))
    for j in range(nb):
        for i in range(na):k=j*(na+1)+i;F.append((k,k+1,k+na+2,k+na+1))
    me=bpy.data.meshes.new('lapb');me.from_pydata(V,[],F);bm_=mat('lapm',(.22,.075,.055),.95,.3,noise=14);t=bm_.node_tree;b=t.nodes['Principled BSDF'];b.inputs['Sheen Weight'].default_value=.25;tc=t.nodes.new('ShaderNodeTexCoord');w1=t.nodes.new('ShaderNodeTexNoise');w1.inputs['Scale'].default_value=260;bp=t.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.6;bp.inputs['Distance'].default_value=.004;t.links.new(tc.outputs['Object'],w1.inputs['Vector']);t.links.new(w1.outputs['Fac'],bp.inputs['Height']);t.links.new(bp.outputs['Normal'],b.inputs['Normal']);me.materials.append(bm_);o=bpy.data.objects.new('lapb',me);bpy.context.collection.objects.link(o)
    for p in me.polygons:p.use_smooth=True
    s=o.modifiers.new('s','SOLIDIFY');s.thickness=.014;s.offset=1;s=o.modifiers.new('u','SUBSURF');s.levels=1;s.render_levels=2
    # little table with candle, cup
    boxes('tt',[(1.08,1.15,.60,.52,.46,.035)]+[(1.08+a*.21,1.15+b*.18,.29,.045,.045,.58) for a in(-1,1) for b in(-1,1)],wood,.006)
    wax=mat('wax',(.85,.75,.55),.5);b=wax.node_tree.nodes['Principled BSDF'];b.inputs['Subsurface Weight'].default_value=.4
    for x,y,h in((1.0,1.18,.13),(1.10,1.24,.08),(1.20,1.08,.10)):lathe('cand',[(0,0),(.024,0),(.024,h-.004),(.018,h),(0,h-.006)],wax,(x,y,.618),inkw=0);f=lathe('flame',[(0,0),(.007,.008),(.009,.018),(.005,.034),(0,.048)],mat('flm',(1,.55,.14),1,emit=30),(x,y,.622+h),inkw=0);f.visible_shadow=False
    light('POINT',(1.10,1.10,.88),(1,.58,.22),38,.05,name='candle')
    # mattress on the floor with blanket, bucket catching a leak
    boxes('matt',[(-1.35,1.75,.10,1.15,.85,.18)],mat('mt',(.45,.42,.38),.95,.2,noise=6),.05);sheetcloth('blank',-1.25,1.75,.205,.85,.86,.10,mat('bl',(.12,.17,.28),.95,.3,noise=9));boxes('pil',[(-1.78,1.78,.25,.24,.46,.12)],mat('pl',(.55,.52,.48),.95),.055)
    lathe('buck',[(0,.01),(.12,.01),(.16,.26),(.165,.27),(.155,.265),(.115,.03),(0,.03)],mat('bkt',(.25,.28,.32),.4,.3,noise=7,metal=.7),(-.72,.75,0),inkw=0)
    # door on the left wall, towards the camera
    boxes('dr',[(-X+.03,-.75+i*.18,1.0,.05,.173,2.0,0,R.uniform(.7,1.1)) for i in range(5)],wood,.006,);boxes('drf',[(-X+.02,-.88,1.03,.09,.09,2.1),(-X+.02,.06,1.03,.09,.09,2.1),(-X+.02,-.41,2.08,.09,1.04,.09)],tr,.008)
    world((.10,.13,.25),.40);light('AREA',(.95,Y1+.3,1.6),(.45,.6,1),70,.9,(math.radians(-78),0,math.radians(10)),'moon');light('AREA',(-.2,-1.6,2.45),(.62,.70,1),20,2.2,(math.radians(18),0,0),'fill')
def portrait(x,y,z,w,h):
    me=bpy.data.meshes.new('por');me.from_pydata([(x-w/2,y,z-h/2),(x+w/2,y,z-h/2),(x+w/2,y,z+h/2),(x-w/2,y,z+h/2)],[],[(0,1,2,3)]);u=me.uv_layers.new()
    for l,c in zip(u.data,((.12,.30),(.88,.30),(.88,1),(.12,1))):l.uv=c
    m=mat('porm',(1,1,1),.35);t=m.node_tree;i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(TX+'portrait.jpg',check_existing=True);uv=t.nodes.new('ShaderNodeUVMap');t.links.new(uv.outputs[0],i.inputs[0]);t.links.new(i.outputs[0],t.nodes['Principled BSDF'].inputs['Base Color']);me.materials.append(m);o=bpy.data.objects.new('por',me);bpy.context.collection.objects.link(o)
def office():
    X,Y0,Y1,H=2.4,-3.0,2.8,2.9
    wall=tmat('plw','beige_wall_001.jpg',(.6,.6,.6),(.10,.20,.15),.8,.2,dark=1.6);fl=mat('fl',(.15,.065,.035),.25,.35,noise=5,rand=1);tr=mat('tr',(.10,.045,.025),.35,.2,noise=6);wn=mat('wn',(.13,.055,.03),.35,.2,noise=6,rand=1);gold=mat('gold',(.85,.55,.16),.22,metal=1);dark=mat('dark',(.02,.02,.022),.35)
    shell(X,Y0,Y1,H,wall,fl,tr,wn,1.05,win=(-1.35,1.75,.95,1.25));window(-1.35,Y1,1.75,.95,1.25,tr,mat('gls',(.9,.95,1),.03));g=bpy.data.materials['gls'].node_tree.nodes['Principled BSDF'];g.inputs['Transmission Weight'].default_value=1;g.inputs['Alpha'].default_value=.25;outside(Y1,(.03,.05,.13),.8)
    cu=mat('curt',(.20,.02,.035),.85,.2,noise=8)
    for s in(-1,1):
        V=[];F=[];n=40
        for z in(.12,2.55):
            for i in range(n+1):u=i/n;V.append((-1.35+s*(.42+.34*u),Y1-.10+.035*math.sin(u*34),z))
        for i in range(n):F.append((i,i+1,n+2+i,n+1+i))
        me=bpy.data.meshes.new('cu');me.from_pydata(V,[],F);me.materials.append(cu);o=bpy.data.objects.new('cu',me);bpy.context.collection.objects.link(o)
        for p in me.polygons:p.use_smooth=True
    tube('rod',[(-2.25,Y1-.10,2.57),(-.45,Y1-.10,2.57)],.018,gold)
    # bookcase
    wood=mat('wood',(.17,.07,.035),.35,.25,noise=5,rand=1);boxes('bc',[(1.35,Y1-.17,z,1.5,.32,.035) for z in(.10,.55,1.0,1.45,1.90,2.30)]+[(.60,Y1-.17,1.2,.04,.32,2.3),(2.10,Y1-.17,1.2,.04,.32,2.3)],wood,.006);BK=[]
    for z in(.12,.57,1.02,1.47,1.92):
        x=.66
        while x<2.0:
            w=R.uniform(.025,.055);h=R.uniform(.24,.36)
            if R.random()<.88:BK.append((x+w/2,Y1-.17,z+h/2,w-.004,.20,h,0,R.choice([.4,.7,1,1.3,1.8])))
            x+=w
    boxes('books',BK,mat('bkm',(.22,.075,.05),.6,.5,noise=1.2,rand=1),.003)
    # portrait of himself + desk
    boxes('pf',[(-.15,Y1-.03,1.85,.66,.05,.84)],gold,.02);boxes('pi',[(-.15,Y1-.06,1.85,.54,.02,.72)],mat('pim',(.05,.035,.025),.4,.5,noise=4),0);portrait(-.15,Y1-.072,1.85,.52,.70)
    boxes('desk',[(.15,.55,.76,1.9,.85,.06)],wood,.015);boxes('db',[(-.55,.55,.37,.44,.74,.72),(.85,.55,.37,.44,.74,.72),(.15,.88,.42,1.4,.04,.62)],wn,.012)
    for x in(-.55,.85):
        for z in(.20,.44,.65):boxes('dw',[(x,.17,z,.36,.02,.19)],wood,.008);lathe('kn',[(0,-.012),(.013,-.008),(.013,.008),(0,.012)],gold,(x,.15,z),inkw=0)
    # money on the desk
    gm=mat('money',(.22,.38,.20),.75,.2,noise=30,rand=1);bd=mat('band',(.75,.62,.35),.6);M=[];BD=[]
    for x,y,n in((-.52,.42,7),(-.36,.45,5),(-.50,.62,9),(.78,.44,8),(.94,.48,4),(.80,.66,6),(-.20,.68,3)):
        for k in range(n):a=R.uniform(-.12,.12);M.append((x+R.uniform(-.006,.006),y,.802+k*.024,.15,.066,.022,a,R.uniform(.8,1.15)));BD.append((x,y,.802+k*.024,.024,.068,.0232,a))
    boxes('mny',M,gm,.002);boxes('bnd',BD,bd,.001)
    # banker's lamp
    lathe('lb0',[(0,0),(.09,0),(.09,.015),(.015,.03),(.012,.30),(0,.30)],gold,(.50,.72,.79),inkw=0);gr=mat('gshade',(.02,.22,.10),.15,emit=.25)
    V=[];F=[]
    for i in range(13):
        a=math.pi*(i/12);
        for s in(-1,1):V.append((.50+s*.15,.72-.07*math.cos(a),1.09+.06*math.sin(a)))
    for i in range(12):F.append((2*i,2*i+1,2*i+3,2*i+2))
    me=bpy.data.meshes.new('gs');me.from_pydata(V,[],F);me.materials.append(gr);o=bpy.data.objects.new('gs',me);bpy.context.collection.objects.link(o);s=o.modifiers.new('s','SOLIDIFY');s.thickness=.006;light('AREA',(.50,.70,1.07),(1,.74,.40),14,.22,(0,0,0),'dl')
    # safe
    st=mat('safe',(.10,.11,.12),.35,.2,noise=9,metal=.7);boxes('safe',[(-2.0,1.2,.45,.62,.70,.9)],st,.02);boxes('sd',[(-1.68,1.2,.47,.03,.56,.74)],st,.012);lathe('sw',[(0,-.01),(.07,-.01),(.07,.01),(0,.01)],gold,(-1.655,1.2,.55),inkw=0).rotation_euler=(0,math.pi/2,0)
    boxes('rug',[(0,-.6,.006,2.7,1.9,.012)],mat('rugm',(.20,.03,.04),.95,.3,noise=12),0);boxes('rug2',[(0,-.6,.008,2.4,1.6,.012)],mat('rugm2',(.32,.20,.09),.95,.3,noise=14),0);boxes('rug3',[(0,-.6,.010,2.25,1.45,.012)],bpy.data.materials['rugm'],0)
    # door left
    boxes('dr',[(-X+.03,-1.0,1.05,.05,.95,2.1)],wn,.01);boxes('drf',[(-X+.02,-1.52,1.08,.09,.09,2.2),(-X+.02,-.48,1.08,.09,.09,2.2),(-X+.02,-1.0,2.18,.09,1.12,.09)],tr,.008)
    world((.10,.12,.20),.35);lampshade(.1,.1,2.35,H,(1,.70,.36),70,r=.2);light('AREA',(-1.35,Y1+.3,1.9),(.4,.55,1),45,1.0,(math.radians(-80),0,0),'moon');light('AREA',(0,-1.5,2.75),(1,.78,.55),24,2.0,(math.radians(15),0,0),'fill')
def _w(f):
    def g():
        f()
        for o in bpy.data.objects:
            if o.type=='LIGHT':o.visible_camera=o.visible_transmission=False
    return g
SET=dict(bakeryN=_w(lambda:bakery(False)),bakeryD=_w(lambda:bakery(True)),room=_w(room),office=_w(office))
if __name__=='__main__':
    import sys,time
    for n in sys.argv[1:]:
        alley.reset();alley.INK=None;t=time.time();SET[n]();alley.setup(700,900,100,12);alley.cam((0,-3.0,1.45),(0,1.6,1.15),26,8);s=bpy.context.scene;s.cycles.max_bounces=4;s.render.threads_mode='FIXED';s.render.threads=2;alley.shot(f'/home/user/bl/set_{n}.jpg');print('T',n,round(time.time()-t))
