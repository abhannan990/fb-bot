import sys;sys.path.insert(0,'/home/user/bl')
from faces import *
import alley,film
w=sys.argv[-1]
if w in('dana','lily'):bpy.ops.wm.open_mainfile(filepath='/home/user/bl/scene2.blend',use_scripts=False,load_ui=False);D,S=cast();film.CAST=(D,S)
else:bpy.ops.wm.open_mainfile(filepath=f'/home/user/bl/chr_{w}.blend',use_scripts=False,load_ui=False)
s=bpy.context.scene
if w in('dana','lily'):
    drop='spring' if w=='dana' else 'rain'
    for o in O:
        c=' '.join(c.name for c in o.users_collection).lower()
        if drop in c or drop in o.name.lower() or not('spring' in c or 'rain' in c):o.hide_render=True
        if drop in o.name.lower() and o.type=='MESH':o.scale=(0,0,0)
wd=bpy.data.worlds.new('w2');s.world=wd;wd.use_nodes=True;wd.node_tree.nodes['Background'].inputs[0].default_value=(.10,.11,.17,1);wd.node_tree.nodes['Background'].inputs[1].default_value=.7
m=alley.mat('bg',{'voss':(.30,.13,.06),'rosa':(.22,.12,.13),'crane':(.05,.10,.09),'mia':(.08,.14,.17),'lily':(.10,.09,.18),'dana':(.05,.08,.16)}[w],.9,.25,noise=1.3);alley.boxes('bg',[(0,2.2,1.5,9,.1,6)],m,0)
hz={'voss':1.60,'crane':1.60,'rosa':1.44,'dana':1.46,'mia':1.10,'lily':1.10}[w]
if w=='lily':
    S.place(0,0,.12);film.faceS(S,(.75,.7),.25,.2,0,(-.03,.03));S.rot('head_fk',.05,-.10,.08);S.hand('L',(-.015,-.250,.822),(-.93,-.18,.22),(.10,1,.12));S.hand('R',(.035,-.238,.747),(.93,-.20,.20),(-.10,1,.35));S.b('hand_close_L').scale=S.b('hand_close_R').scale=(1,.72,1)
elif w=='dana':
    D.place(0,0,.25);film.faceD(D,.5,.25,0,0,0,(-.06,0));D.rot('FK-Head',.03,-.12,.03)
    for x,g in(('L',1),('R',-1)):D.hand(x,(g*.215,-.04,.775),(0,-.15,-1),(-g,0,0));film.fingers(D,x,.4)
else:
    R=rigof(w)
    if w=='mia':
        S=R;S.place(0,0,-.15);film.faceS(S,(-.55,.55),.30,1,0,(.03,.03));S.rot('head_fk',-.02,.10,-.10)
        for x,g in(('L',1),('R',-1)):S.hand(x,(g*.05,-.17,.84),(-g*.45,-.15,.85),(0,1,.1));S.b('hand_close_'+x).scale=(1,.75,1)
    else:
        R.place(0,0,{'voss':.18,'rosa':-.2,'crane':-.22}[w])
        if w=='voss':
            face(R,w,brow=-.9,up=0,smile=-.3,jaw=.75,wide=.7,look=(-.1,0));R.rot('FK-Head',.06,-.12,0)
            R.hand('R',(-.20,-.40,1.34),(-.15,-.35,.95),(.3,-.8,-.2));fing(R,w,'R',1.25);R.hand('L',(.27,-.04,.90),(0,-.2,-1),(-1,0,0));fing(R,w,'L',1.1)
        if w=='rosa':
            face(R,w,brow=.7,up=.3,smile=.8,lid=.12,low=.8,look=(.08,0));R.rot('FK-Head',.04,.10,-.12)
            for x,g in(('L',1),('R',-1)):R.hand(x,(g*.035,-.235,1.06+.02*g),(-g*.9,-.15,.35),(0,1,0));fing(R,w,x,.5)
        if w=='crane':
            face(R,w,brow=-.45,up=.35,smile=.75,lid=.28,low=.7,look=(.12,0));R.rot('FK-Head',-.06,.16,.07)
            for x,g in(('L',1),('R',-1)):R.hand(x,(g*.045,-.26,1.10+.012*g),(-g*.93,-.22,.10-.25*g),(0,1,.15));fing(R,w,x,.55)
upd()
alley.light('AREA',(1.3,-2.0,hz+.75),(1,.80,.60),95,.8,name='A');alley.light('AREA',(-1.7,-1.0,hz+.2),(.55,.68,1),28,1.6,name='B');alley.light('AREA',(-.9,1.4,hz+.9),(.75,.85,1),95,.7,name='C');alley.light('POINT',(0,1.5,hz),(1,.7,.45),40,.5)
for n in'ABC':
    o=O[n];o.rotation_euler=(Vector((0,0,hz-.1))-o.location).to_track_quat('-Z','Y').to_euler()
k={'mia':.80,'lily':.80,'rosa':.84,'dana':.86,'crane':.94,'voss':1.0}[w]
alley.cam((0,-2.35*k,hz-.02),(0,0,hz-(.15 if k<.95 else .12)*k),64,2.8);s.camera.data.dof.focus_distance=2.35*k-.12
s.render.engine='CYCLES';alley.setup(700,900,100,20);s.render.use_simplify=True;s.render.simplify_subdivision_render=2;s.cycles.max_bounces=4;s.view_settings.exposure=.3;s.render.threads_mode='FIXED';s.render.threads=2
if hasattr(s.render.image_settings,'media_type'):s.render.image_settings.media_type='IMAGE'
alley.shot(f'/home/user/bl/card_{w}.jpg')
