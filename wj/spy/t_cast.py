"""cast sheet"""
from toon import *; start(); S = w.S
S.world = bpy.data.worlds.new('w'); S.world.use_nodes = True; S.world.node_tree.nodes['Background'].inputs[0].default_value = (.3, .36, .45, 1); S.world.node_tree.nodes['Background'].inputs[1].default_value = .25
box((0, 2, -.05), (20, 20, .1), flat((.18, .18, .2), .6)); box((0, 3, 2), (20, .1, 6), flat((.2, .24, .28), .8))
toon('mom', (-.75, 0, 0), 12, at=5, face=dict(brow=.6, mouth='sad'), head=(-9, 0, 0)); toon('teen', (0, -.2, 0), -8, at=20, face=dict(brow=-.4, look=(-3, 0)), head=(-10, 4, 0), hood=True); toon('dad', (.8, .1, 0), -20, at=40, face=dict(brow=-.1), head=(-8, 0, 0))
def light(loc, at, e, size, c):
    l = bpy.data.lights.new('a', 'AREA'); l.energy = e; l.size = size; l.color = c; o = bpy.data.objects.new('a', l); S.collection.objects.link(o); o.location = loc; o.rotation_euler = (V(at) - V(loc)).to_track_quat('-Z', 'Y').to_euler()
light((-2.6, -2.2, 2.9), (0, 0, 1.3), 110, .7, (1, .86, .7)); light((2.6, 1.8, 2.6), (0, 0, 1.2), 90, .6, (.5, .7, 1))
passes(); cam((.1, -3.6, 1.45), (0, 0, 1.2) if len(sys.argv) < 3 else (0, 0, 1.5), 42 if len(sys.argv) < 3 else 62); render('/tmp/cast.exr', int(sys.argv[1]) if len(sys.argv) > 1 else 50, 12)
