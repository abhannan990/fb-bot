import bpy,math
from mathutils import Vector,Matrix,Euler
class _O:
    def __getitem__(s,k):return bpy.data.objects[k]
    def __iter__(s):return iter(bpy.data.objects)
    def new(s,*a):return bpy.data.objects.new(*a)
O=_O()
def upd():bpy.context.view_layer.update()
def B3(f,n,side):
    f=Vector(f).normalized();n=Vector(n);n=(n-f*n.dot(f)).normalized();a=n.cross(f)*(1 if side=='L' else -1);return Matrix((f,a,n)).transposed()
class Rig:
    def __init__(s,name,names,master=None):
        s.r=O[name];s.n=names;s.m=master
    def b(s,n):return s.r.pose.bones[n]
    def place(s,x,y,yaw,scale=1):
        if s.m:
            p=s.b(s.m);m=p.bone.matrix_local;p.matrix=Matrix.Translation((x,y,0))@Matrix.Rotation(yaw,4,'Z')@Matrix.Scale(scale,4)@m;upd();return
        s.r.location=(x,y,0);s.r.rotation_mode='XYZ';s.r.rotation_euler=(0,0,yaw);s.r.scale=(scale,)*3;upd()
    def loc(s,n,x,y,z):
        """offset in rig space (x right of rig +X, -y forward, z up), metres"""
        p=s.b(n);p.location=p.bone.matrix_local.to_3x3().inverted()@Vector((x,y,z))
    def rot(s,n,pitch=0,yaw=0,roll=0):
        """rig space rotation: pitch + = lean forward, yaw + = turn to rig's left, roll + = tilt to rig's left"""
        p=s.b(n);m=p.bone.matrix_local.to_3x3();R=Matrix.Rotation(yaw,3,'Z')@Matrix.Rotation(pitch,3,'X')@Matrix.Rotation(roll,3,'Y')
        q=(m.inverted()@R@m);p.rotation_mode='QUATERNION';p.rotation_quaternion=q.to_quaternion()
    def curl(s,n,a,axis='X'):
        p=s.b(n);p.rotation_mode='XYZ';e=[0,0,0];e['XYZ'.index(axis)]=a;p.rotation_euler=e
    def hand(s,side,pos,f,n,space='rig'):
        """wrist at pos (rig space, metres before scale), fingers along f, palm facing n"""
        bn,f0,n0=s.n[side];p=s.b(bn);M0=p.bone.matrix_local.to_3x3()
        R=B3(f,n,side)@B3(f0,n0,side).inverted();M=(R@M0).to_4x4();M.translation=Vector(pos)
        if s.m:q=s.b(s.m);M=q.matrix@q.bone.matrix_local.inverted()@M
        p.matrix=M;upd()

def cast():
    D=Rig('RIG-rain',{'L':('IK-Hand.L',(1,0,0),(0,0,-1)),'R':('IK-Hand.R',(-1,0,0),(0,0,-1))})
    S=Rig('RIG-Spring',{'L':('hand_ik_ctrl_L',(.8,0,-.55),(-.55,0,-.8)),'R':('hand_ik_ctrl_R',(-.8,0,-.55),(.55,0,-.8))},'master')
    S.r.animation_data.action=None;D.r.pose.bones['Properties_Character_Rain']['Scarf']=False;D.r.update_tag()
    for o in O:
        if o.name.startswith('GEO') and o.animation_data and o.animation_data.action:o.animation_data.action=None
    upd();return D,S
