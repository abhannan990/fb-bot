"""the island prison, two looks: toon (scanned textures, soft light) and low (flat facets). Used by render.py"""
import bpy,math,random,os,numpy as np
from mathutils import Vector,Matrix
D=os.path.dirname(os.path.abspath(__file__))+'/../'
def build(STY):
    s=bpy.context.scene;rn=random.Random(3);LOW=STY=='low';E={}
    MC={}
    def flat(name,col,rough=.8,var=.25):
        if name in MC:return MC[name]
        m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=rough;b.inputs['Specular IOR Level'].default_value=.25
        g=t.nodes.new('ShaderNodeNewGeometry');v=t.nodes.new('ShaderNodeVectorMath');v.operation='DOT_PRODUCT';v.inputs[1].default_value=(12.9898,78.233,37.719);t.links.new(g.outputs['True Normal'],v.inputs[0]);sn=t.nodes.new('ShaderNodeMath');sn.operation='SINE';t.links.new(v.outputs['Value'],sn.inputs[0]);mr=t.nodes.new('ShaderNodeMapRange');mr.inputs[1].default_value=-1;mr.inputs[3].default_value=1-var;mr.inputs[4].default_value=1+var;t.links.new(sn.outputs[0],mr.inputs[0])
        x=t.nodes.new('ShaderNodeVectorMath');x.operation='SCALE';x.inputs[0].default_value=col;t.links.new(mr.outputs[0],x.inputs['Scale']);t.links.new(x.outputs[0],b.inputs['Base Color']);MC[name]=m;return m
    LC=dict(stone=(.22,.24,.36),trim=(.34,.34,.46),wood=(.30,.17,.13),pole=(.20,.11,.10),rock=(.13,.15,.27),iron=(.05,.05,.08))
    def tone(m,tint,sat,val,rough=None):
        """scan -> painted look: less noise, more colour"""
        if not m.use_nodes or m.get('tn'):return
        m['tn']=1;t=m.node_tree;b=[n for n in t.nodes if n.type=='BSDF_PRINCIPLED']
        if not b:return
        b=b[0];i=b.inputs['Base Color']
        if i.links:
            src=i.links[0].from_socket;h=t.nodes.new('ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=sat;h.inputs['Value'].default_value=val;t.links.new(src,h.inputs['Color']);x=t.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs['Factor'].default_value=1;x.inputs['B'].default_value=(*tint,1);t.links.new(h.outputs[0],x.inputs['A']);t.links.new(x.outputs['Result'],i)
        if rough:
            for l in list(b.inputs['Roughness'].links):t.links.remove(l)
            b.inputs['Roughness'].default_value=rough
        for l in list(b.inputs['Metallic'].links):t.links.remove(l)
        b.inputs['Metallic'].default_value=0
    def imp(n,dec_t=1.,dec_l=.1,kind='rock',only=None):
        b=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=f'{D}a/{n}/{n}.gltf');bpy.context.view_layer.update();O=[o for o in bpy.data.objects if o not in b and o.type=='MESH'];r={}
        for o in [q for q in bpy.data.objects if q not in b and q.type!='MESH']:pass
        for o in O:
            nm=o.name.replace(n,'').strip('_') or 'x'
            if only and not any(q in nm for q in only):bpy.data.objects.remove(o);continue
            M=o.matrix_world.copy();o.parent=None;o.data=o.data.copy();o.data.transform(M);o.matrix_world=Matrix();f=dec_l if LOW else dec_t
            if f<1:
                q=o.modifiers.new('d','DECIMATE');q.ratio=f;bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));o.modifiers.clear();o.data=me
            if LOW:
                ms=[]
                for m in o.data.materials:
                    k=kind
                    if kind=='fort':k='trim' if 'trim' in m.name else 'stone'
                    if kind=='pier':k='pole' if 'pole' in m.name else 'wood'
                    ms.append(flat('L'+k,LC[k]))
                o.data.materials.clear();[o.data.materials.append(m) for m in ms]
                for p in o.data.polygons:p.use_smooth=False
            r[nm]=o;s.collection.objects.unlink(o)
        return r
    def bb(o):P=np.array([v.co for v in o.data.vertices]);return P.min(0),P.max(0)
    def put(o,x,y,z,rot=0,sc=1,ctr=True):
        lo,hi=bb(o);q=bpy.data.objects.new(o.name+'_i',o.data);s.collection.objects.link(q);sc=sc if hasattr(sc,'__len__') else (sc,)*3
        q.matrix_world=Matrix.Translation((x,y,z))@Matrix.Rotation(rot,4,'Z')@Matrix.Diagonal((*sc,1))@Matrix.Translation((-(lo[0]+hi[0])/2,-(lo[1]+hi[1])/2,-lo[2]) if ctr else (0,0,0));return q
    # pier: sections 3.2 m long, deck at z=0
    P=imp('modular_wooden_pier',.5,.05,'pier',('section_01','section_02','section_03'));secs=[P[k] for k in sorted(P)]
    y=-8.
    k=0
    while y<43.5:
        o=secs[[1,2,0][k%3]];lo,hi=bb(o);q=bpy.data.objects.new('pier',o.data);s.collection.objects.link(q);q.matrix_world=Matrix.Translation((0,y-lo[1],-2.655-.014*(k%2)));y+=2.86;k+=1
    # fort front: gate at y=46
    F=imp('modular_fort_01',1.,.35,'fort',('wall_thin_gate_01','wall_thin_straight_01','wall_thin_straight_02','tower_round','wall_thick_straight_02'))
    f={k.split('modular_fort_01_')[-1]:v for k,v in F.items()};GY=46.
    gate=[v for k,v in f.items() if 'gate' in k][0];tow=[v for k,v in f.items() if 'tower' in k][0];st=[v for k,v in f.items() if 'thin_straight_01' in k][0];s2=[v for k,v in f.items() if 'thin_straight_02' in k][0]
    R90=math.pi/2
    E['gate']=put(gate,0,GY,-.15,-R90);
    put(st,-11.1,GY,-.2,-R90);put(s2,11.1,GY,-.2,-R90);put(tow,-24,GY+4,-1.,.4,1.05);put(tow,24.5,GY+3,-1.,2.,1.05);put(tow,9,GY+30,3.,1.,(1.35,1.35,2.35));put(tow,-13,GY+26,2.,2.6,(1.1,1.1,1.6))
    put(s2,-10,GY+22,3.,-R90,1.5);put(st,14,GY+24,3.,-R90,1.5)
    # inside: a dark yard, walls left and right
    for x in(-6.5,6.5):put(st,x,GY+9.5,-.2,0 if x<0 else math.pi)
    me=bpy.data.meshes.new('yard');me.from_pydata([(-26,GY-2.6,-.03),(26,GY-2.6,-.03),(26,GY+45,-.03),(-26,GY+45,-.03)],[],[(0,1,2,3)]);o=bpy.data.objects.new('yard',me);s.collection.objects.link(o);me.materials.append(flat('Yard',(.12,.12,.18) if LOW else (.10,.105,.14),.7,0))
    put(st,0,GY+19,-.2,-R90)
    DR=imp('large_castle_door',.6,.10,'wood',('left','right'));E['doors']=[]
    # rocks
    C2=imp('coastal_cliff_02',.02,.0022)['LOD0'];C4=imp('coastal_cliff_04',.02,.0016)['x'];R1=imp('coast_land_rocks_02',.02,.0009)['x'];R5=imp('coast_rocks_05',.02,.0013)['x']
    put(C2,-24,GY-3.5,-3.6,.05,(1.,1.,.62));put(C2,24.5,GY-4,-3.6,.10,(1.,1.,.62));put(C4,-62,GY+22,-3,.1,1.);put(C4,66,GY+24,-3,-.1,1.)
    for i,(x,y,z,r_,q) in enumerate([(-4.6,42.6,-2.2,.4,.75),(4.8,42.2,-2.2,1.9,.8),(-9,38,-2.2,3.,.8),(9.5,36.5,-2.2,.9,.9),(-14,41,-2.0,2.2,1.2),(15,41,-2.,2.8,1.2)]):put(R1,x,y,z,r_,q)
    for x,y,z,r_,q in[(3.4,6.5,-2.,.4,.8),(-3.8,11.5,-2.1,2.0,1.0),(4.6,18,-2.1,1.2,1.0),(-4.2,24,-2.2,4,.9),(-6.5,31,-2.2,1,1.3),(7,29,-2.2,2,1.2)]:put(R5,x,y,z,r_,q)
    if not LOW:
        for m in bpy.data.materials:
            n=m.name
            if 'pier' in n:tone(m,(1.15,.86,.70),1.25,.85,.62)
            elif 'fort' in n:tone(m,(.78,.86,1.12),.75,.95,.8)
            elif any(q in n for q in('cliff','coast')):tone(m,(.62,.74,1.05),.7,.72,.6)
            elif 'castle_door' in n:tone(m,(1.2,.8,.6),1.3,1.,.6)
    # the gate door: two leaves on hinges
    for nm,sx in(('left',-1),('right',1)):
        o=[v for k,v in DR.items() if nm in k][0];lo,hi=bb(o);W_=1.72;H_=5.25;sc=(W_/(hi[0]-lo[0]),2.,H_/(hi[2]-lo[2]));hx=lo[0] if sx<0 else hi[0]
        q=bpy.data.objects.new('door'+nm,o.data);s.collection.objects.link(q);E['doors'].append((q,sx,sc,(-hx,-(lo[1]+hi[1])/2,-lo[2])))
    def doors(a):
        for q,sx,sc,off in E['doors']:q.matrix_world=Matrix.Translation((sx*1.72,GY+.9,0))@Matrix.Rotation(-sx*a if sx<0 else -a*1,4,'Z')@Matrix.Diagonal((*sc,1))@Matrix.Translation(off)
    E['set_doors']=doors;doors(0)
    # sea
    bpy.ops.mesh.primitive_plane_add();sea=bpy.context.object;sea.name='sea';oc=sea.modifiers.new('o','OCEAN');oc.geometry_mode='GENERATE';oc.repeat_x=oc.repeat_y=5;oc.spatial_size=50;oc.resolution=oc.viewport_resolution=5 if LOW else 11;oc.wave_scale=.75;oc.choppiness=.9;oc.wind_velocity=7;oc.wave_scale_min=.3 if LOW else .04;oc.random_seed=4;sea.location=(-125,-85,-1.55);E['sea']=oc;E['sea_o']=sea
    sm=bpy.data.materials.new('SEA');sm.use_nodes=True;t=sm.node_tree;b=t.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.35 if LOW else .16;b.inputs['IOR'].default_value=1.33
    tc=t.nodes.new('ShaderNodeNewGeometry');sp=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(tc.outputs['Position'],sp.inputs[0]);rp=t.nodes.new('ShaderNodeValToRGB');mr=t.nodes.new('ShaderNodeMapRange');mr.inputs[1].default_value=-2.1;mr.inputs[2].default_value=-1.0;t.links.new(sp.outputs[2],mr.inputs[0]);t.links.new(mr.outputs[0],rp.inputs[0]);e=rp.color_ramp.elements
    e[0].color=(.010,.040,.110,1) if LOW else (.006,.030,.060,1);e[1].color=(.09,.30,.46,1) if LOW else (.045,.17,.24,1);t.links.new(rp.outputs[0],b.inputs['Base Color']);t.links.new(rp.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=.16
    if LOW:sea.modifiers.new('es','EDGE_SPLIT').split_angle=0
    sea.data.materials.append(sm)
    # sky: gradient + big moon + soft clouds
    w=bpy.data.worlds.new('W');s.world=w;w.use_nodes=True;t=w.node_tree;bg=t.nodes['Background'];tc=t.nodes.new('ShaderNodeTexCoord');sp=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(tc.outputs['Generated'],sp.inputs[0]);rp=t.nodes.new('ShaderNodeValToRGB');t.links.new(sp.outputs[2],rp.inputs[0]);e=rp.color_ramp.elements
    if LOW:cs=[(0,(.62,.20,.30)),(.10,(.36,.12,.34)),(.32,(.095,.055,.22)),(.8,(.025,.025,.10))]
    else:cs=[(0,(.20,.40,.52)),(.12,(.095,.21,.36)),(.38,(.028,.075,.18)),(.85,(.010,.026,.080))]
    e[0].position=cs[0][0];e[0].color=(*cs[0][1],1);e[1].position=cs[-1][0];e[1].color=(*cs[-1][1],1)
    for p_,c_ in cs[1:-1]:z=e.new(p_);z.color=(*c_,1)
    src=rp.outputs[0]
    if not LOW:
        dv=t.nodes.new('ShaderNodeVectorMath');dv.operation='DIVIDE';ad=t.nodes.new('ShaderNodeMath');ad.inputs[1].default_value=.12;t.links.new(sp.outputs[2],ad.inputs[0]);cb=t.nodes.new('ShaderNodeCombineXYZ')
        for i in range(3):t.links.new(ad.outputs[0],cb.inputs[i])
        t.links.new(tc.outputs['Generated'],dv.inputs[0]);t.links.new(cb.outputs[0],dv.inputs[1]);nz=t.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=1.1;nz.inputs['Detail'].default_value=7;nz.inputs['Roughness'].default_value=.55;t.links.new(dv.outputs[0],nz.inputs['Vector']);mr=t.nodes.new('ShaderNodeMapRange');mr.interpolation_type='SMOOTHSTEP';mr.inputs[1].default_value=.46;mr.inputs[2].default_value=.70;mr.inputs[4].default_value=.75;t.links.new(nz.outputs[0],mr.inputs[0]);x=t.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.inputs['B'].default_value=(.17,.28,.42,1);t.links.new(mr.outputs[0],x.inputs['Factor']);t.links.new(src,x.inputs['A']);src=x.outputs['Result']
    t.links.new(src,bg.inputs[0]);yr=t.nodes.new('ShaderNodeMapRange');yr.inputs[1].default_value=-.9;yr.inputs[2].default_value=.9;yr.inputs[3].default_value=.26;yr.inputs[4].default_value=.80;t.links.new(sp.outputs[1],yr.inputs[0]);t.links.new(yr.outputs[0],bg.inputs[1]);E['world']=bg
    md=Vector((-.36,1,.40)).normalized();bpy.ops.mesh.primitive_uv_sphere_add(radius=17 if not LOW else 24,location=md*330,segments=64 if not LOW else 14,ring_count=32 if not LOW else 9);mo=bpy.context.object;mo.name='moon';m=bpy.data.materials.new('MOON');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(0,0,0,1);b.inputs['Emission Color'].default_value=(1,.93,.76,1) if not LOW else (1,.80,.62,1);b.inputs['Emission Strength'].default_value=1.7;mo.data.materials.append(m);mo.visible_diffuse=mo.visible_shadow=False
    if not LOW:
        for p in mo.data.polygons:p.use_smooth=True
    # rowing boat: lofted hull, seat boards
    def boat():
        V=[];Fc=[];NS_,M_=15,9;L_=3.1
        def ring(u,off):
            y_=(u-.5)*L_;w_=.62*(1-abs(2*u-1)**2.6)**.75*(1-.12*u)+.02-off;h0=-.02+.20*abs(2*u-1)**2.4;top_=.50+.17*abs(2*u-1)**2;return [(w_*math.sin(a)*(1 if True else 1),y_*(1-off*.6),h0+off+(top_-h0-off)*(1-math.cos(a))**.8 if abs(a)<=R90 else 0) for a in np.linspace(-R90,R90,M_)]
        for off in(0,.045):
            b0=len(V)
            for i in range(NS_):V+=ring(i/(NS_-1),off)
            for i in range(NS_-1):
                for j in range(M_-1):a=b0+i*M_+j;q=(a,a+1,a+M_+1,a+M_);Fc.append(q if off==0 else q[::-1])
        n0=NS_*M_
        for i in range(NS_-1):
            for j in(0,M_-1):a=i*M_+j;Fc.append((a,a+M_,a+M_+n0,a+n0))
        def box(x0,x1,y0,y1,z0,z1):
            b0=len(V);V.extend([(x,y,z) for z in(z0,z1) for y in(y0,y1) for x in(x0,x1)]);Fc.extend([tuple(b0+k for k in q) for q in((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3))])
        for y_ in(-.75,.05,.8):box(-.52,.52,y_-.12,y_+.12,.33,.37)
        me=bpy.data.meshes.new('boat');me.from_pydata(V,[],Fc);o=bpy.data.objects.new('boat',me);s.collection.objects.link(o);me.materials.append(flat('Boat',(.34,.15,.09) if not LOW else (.42,.17,.12),.6,.22));return o
    E['boat']=boat()
    # lantern, real scan in both looks
    L=[];b=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=f'{D}a/Lantern_01/Lantern_01.gltf');bpy.context.view_layer.update()
    for o in [q for q in bpy.data.objects if q not in b and q.type=='MESH']:
        if 'glass' in o.name:
            g=bpy.data.materials.new('GLOWGLASS');g.use_nodes=True;q=g.node_tree.nodes['Principled BSDF'];q.inputs['Emission Color'].default_value=(1,.50,.14,1);q.inputs['Emission Strength'].default_value=9;o.data.materials.clear();o.data.materials.append(g)
        elif LOW:
            z=o.modifiers.new('d','DECIMATE');z.ratio=.03;o.data.materials.clear();o.data.materials.append(flat('Liron',(.10,.08,.09),.5));[setattr(p,'use_smooth',False) for p in o.data.polygons]
        o.visible_shadow=False;L.append(o)
    E['lamp']=L;l=bpy.data.lights.new('lamp','POINT');l.color=(1,.50,.17);l.energy=26;l.shadow_soft_size=.05;lo_=bpy.data.objects.new('lampL',l);s.collection.objects.link(lo_);E['lampL']=lo_
    # searchlight on the tall tower: lamp, spot, visible cone
    E['SL']=Vector((8,GY+20.6,36.2))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.9,location=E['SL']);o=bpy.context.object;o.name='slamp';m=bpy.data.materials.new('SLAMP');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Emission Color'].default_value=(.90,.97,1,1);b.inputs['Emission Strength'].default_value=14;o.data.materials.append(m);o.visible_shadow=False
    l=bpy.data.lights.new('spot','SPOT');l.color=(.88,.95,1);l.energy=170000;l.spot_blend=.55;l.shadow_soft_size=.25;so=bpy.data.objects.new('spot',l);s.collection.objects.link(so);E['spot']=so
    bpy.ops.mesh.primitive_cone_add(vertices=64 if not LOW else 14,radius1=1,radius2=0,depth=1,end_fill_type='NOTHING');cn=bpy.context.object;cn.name='beam';cn.data.transform(Matrix.Translation((0,0,-.5)))
    for p in cn.data.polygons:p.use_smooth=True
    m=bpy.data.materials.new('BEAM');m.use_nodes=True;t=m.node_tree;t.nodes.clear();ou=t.nodes.new('ShaderNodeOutputMaterial');ad=t.nodes.new('ShaderNodeAddShader');tr=t.nodes.new('ShaderNodeBsdfTransparent');em=t.nodes.new('ShaderNodeEmission');em.inputs[0].default_value=(.75,.90,1,1);t.links.new(tr.outputs[0],ad.inputs[0]);t.links.new(em.outputs[0],ad.inputs[1]);t.links.new(ad.outputs[0],ou.inputs[0]);lw=t.nodes.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.5;i=t.nodes.new('ShaderNodeMath');i.operation='SUBTRACT';i.inputs[0].default_value=1;t.links.new(lw.outputs['Facing'],i.inputs[1]);p=t.nodes.new('ShaderNodeMath');p.operation='POWER';p.inputs[1].default_value=2.8;t.links.new(i.outputs[0],p.inputs[0]);q=t.nodes.new('ShaderNodeMath');q.operation='MULTIPLY';q.inputs[1].default_value=.10;cd=t.nodes.new('ShaderNodeCameraData');fa=t.nodes.new('ShaderNodeMapRange');fa.interpolation_type='SMOOTHSTEP';fa.inputs[1].default_value=2.;fa.inputs[2].default_value=22.;t.links.new(cd.outputs['View Distance'],fa.inputs[0]);pf=t.nodes.new('ShaderNodeMath');pf.operation='MULTIPLY';t.links.new(p.outputs[0],pf.inputs[0]);t.links.new(fa.outputs[0],pf.inputs[1]);t.links.new(pf.outputs[0],q.inputs[0]);t.links.new(q.outputs[0],em.inputs[1]);cn.data.materials.append(m);cn.visible_shadow=cn.visible_diffuse=cn.visible_glossy=False;E['beam']=cn;E['beamS']=q
    def aim(to,rad,vis=1.,power=1.):
        a=E['SL'];d=Vector(to)-a;L_=d.length*1.02;ang=2*math.atan(rad/d.length);so.location=a;so.rotation_euler=d.to_track_quat('-Z','Y').to_euler();so.data.spot_size=ang*1.05;so.data.energy=170000*power
        # cone tip at the lamp (its local 0), base along -Z
        cn.matrix_world=Matrix.Translation(a)@d.to_track_quat('-Z','Y').to_matrix().to_4x4()@Matrix.Diagonal((rad*1.02,rad*1.02,L_*2,1))@Matrix.Translation((0,0,0));cn.hide_render=vis<=0;q.inputs[1].default_value=.10*vis
    E['aim']=aim;E['beamF']=fa
    # torches at the gate + windows
    for x in(-2.75,2.75):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.11,location=(x,GY-1.75,2.9),segments=16 if not LOW else 6,ring_count=8 if not LOW else 4);o=bpy.context.object;o.scale=(1,1,1.7);m=bpy.data.materials.new('FIRE');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Emission Color'].default_value=(1,.42,.10,1);b.inputs['Emission Strength'].default_value=16;o.data.materials.append(m);o.visible_shadow=False
        l=bpy.data.lights.new('torch','POINT');l.color=(1,.48,.16);l.energy=110;l.shadow_soft_size=.12;o=bpy.data.objects.new('torch',l);o.location=(x,GY-2.0,3.);s.collection.objects.link(o);E.setdefault('torch',[]).append(o)
    l=bpy.data.lights.new('moonL','SUN');l.color=(.60,.76,1);l.energy=1.7;l.angle=.03;o=bpy.data.objects.new('moonL',l);o.rotation_euler=(-Vector((-.62,.55,.75))).to_track_quat('-Z','Y').to_euler();s.collection.objects.link(o);E['moonL']=o
    return E
