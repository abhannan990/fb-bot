"""WITNESS BA9 pilot v2 (1 min, characters only, no narrator): cold open in the cockpit panic.
Reuses the ba9t sets; timeline witness/ba9p/shots.json, voices witness/ba9p/script.json."""
import bpy, math
from mathutils import Vector
from story4 import kit as K
from story4.scenes import ba9t as B

# engine flame-outs relative to the start of p_engines (voice: four at 2.2 s, two 9.6, one 12.0, three 13.75; shot starts 8.6)
P_ENG_START = 8.6
DIE = {4: 2.2 - P_ENG_START, 2: 9.6 - P_ENG_START, 1: 12.0 - P_ENG_START, 3: 13.75 - P_ENG_START}


def _cockpit_set(dur, fire_keys, engines='glow'):
    B.night(moon_dir=(0.3, 1.0, 0.25), moon=0.3); B.cloud_sea(dur=dur); r = B.plane(windows=2.0); B.engines(r, engines, dur)
    B.cockpit_light()
    B.windscreen_fire(dur, fire_keys)
    B.ash((0, -6.0, 2.9), (0, 1, -0.02), n=220, dur=dur, spread=(14, 6), depth=160, speed=240, size=0.03, stop=2.3)
    return r


def p_open(dur):     # 0.0 black -> blue fire flares on the windscreen; "Engine failure! Number four!" "Shut it down. Fire drill."
    _cockpit_set(dur, [(0, 0), (0.5, 0), (0.62, 0.5), (0.85, 0.15), (1.2, 0.8), (dur, 1.0)])
    B.cockpit_cam(dur); B.cockpit_crew(dur)


def p_engines(dur):  # 8.6 behind the jet: engines two, one, three flame out (four is already dark)
    B.night(moon_dir=(-0.4, -0.8, 0.35), moon=0.35); B.cloud_sea(dur=dur); r = B.plane(windows=3.0); B.bob(r, dur, amp=0.1)
    B.engines(r, 'glow', dur, die=DIE)
    c = B.cam(28)
    K.path_cam(c, lambda u: ((0.0, -96 + 6 * u, 13 - 1.5 * u), (0.0, -30, -3.2)), dur)


def p_gauges(dur):   # 15.0 the engineer's panel: every needle falls, every FAIL lamp lights
    B.s7(dur)


def p_mayday(dur):   # 17.6 the first officer on the radio: "Mayday, mayday, mayday..."
    _cockpit_set(dur, [(0, 1.0), (dur, 0.85)], engines='dead')
    B.cockpit_cam(dur); B.cockpit_crew(dur)
    c = bpy.context.scene.camera        # re-aim: over the captain's shoulder onto the first officer
    c.animation_data_clear()
    K.path_cam(c, lambda u: ((-0.2 + 0.05 * u, -7.0 + 0.12 * u, 3.42), (0.75, -5.3, 3.0)), dur, shake=0.002)


def p_wide(dur):     # 24.6 tiny dark jet high over the clouds; Jakarta: "you have lost number four engine?"
    B.night(moon_dir=(0.2, 1.0, 0.18)); B.cloud_sea(dur=dur); r = B.plane(windows=2.0); B.bob(r, dur); B.engines(r, 'dead', dur)
    c = B.cam(50)
    K.path_cam(c, lambda u: ((-330 + 40 * u, -260 + 30 * u, 90 - 10 * u), (0, -30 + 10 * u, -20)), dur)


def p_negative(dur): # 28.8 back in the cockpit: "Negative! All four engines!"
    _cockpit_set(dur, [(0, 0.9), (dur, 0.8)], engines='dead')
    B.cockpit_cam(dur, lens=24); B.cockpit_crew(dur)


SHOTS = [p_open, p_engines, p_gauges, p_mayday, p_wide, p_negative, B.s4, B.s_pa, B.s8, B.s10]
