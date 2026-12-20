# Blender script: generate varied realistic people with MPFB2 (MakeHuman, CC0 output + CC0 asset packs),
# pose them, light them like a film studio and render with Cycles.
# args after --: MPFB_ZIP PACK_DIR OUT_DIR W H SPP GPU|CPU
import bpy, sys, os, glob, json, random, importlib, math, time
from mathutils import Vector
A = sys.argv[sys.argv.index('--') + 1:]
MPFB_ZIP, PACKS, OUT, W, H, SPP, DEV = A[0], A[1], A[2], int(A[3]), int(A[4]), int(A[5]), A[6]
os.makedirs(OUT, exist_ok=True)
report = {}
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.extensions.package_install_files(filepath=MPFB_ZIP, repo='user_default', enable_on_install=True)
def di(p, k):
    for a in list(sys.modules):
        if a.endswith(p): return getattr(importlib.import_module(a), k)
    raise ValueError(p)
HS = di('mpfb.services.humanservice', 'HumanService'); AS = di('mpfb.services.assetservice', 'AssetService')
LS = di('mpfb.services.locationservice', 'LocationService'); TS = di('mpfb.services.targetservice', 'TargetService')
UD = LS.get_user_data()
for z in sorted(glob.glob(os.path.join(PACKS, '*.zip'))):
    ok = AS.install_asset_pack_zip(z, UD, 'FIX'); report.setdefault('packs', {})[os.path.basename(z)] = str(ok)
AS.update_all_asset_lists()
lists = {}
for sub in ['skins', 'eyes', 'eyebrows', 'eyelashes', 'teeth', 'tongue', 'hair', 'clothes']:
    fn = AS.list_mhmat_assets if sub == 'skins' else AS.list_mhclo_assets
    try: lists[sub] = sorted(str(p) for p in fn(sub))
    except Exception as e: lists[sub] = []; report.setdefault('list_err', {})[sub] = str(e)
report['counts'] = {k: len(v) for k, v in lists.items()}
report['names'] = {k: [os.path.basename(p).rsplit('.', 1)[0] for p in v] for k, v in lists.items()}
HES = di('mpfb.services.haireditorservices', 'HairEditorService')
HB = HES.get_hair_blend_path(); report['hair_blend'] = HB
CURVE_HAIRS = []
if HB:
    with bpy.data.libraries.load(HB) as (df, dt): CURVE_HAIRS = [n for n in df.objects if not n.endswith('_brace')]
report['curve_hairs'] = CURVE_HAIRS
def node_dump(mat):
    out = {}
    if not mat or not mat.node_tree: return out
    for n in mat.node_tree.nodes:
        if n.type in ('GROUP', 'BSDF_HAIR_PRINCIPLED', 'BSDF_PRINCIPLED'):
            out[n.name] = [(i.name, str(tuple(i.default_value)) if hasattr(i, 'default_value') and hasattr(i.default_value, '__len__') else str(getattr(i, 'default_value', ''))) for i in n.inputs][:40]
    return out
def set_inputs(mat, pred, value):
    hit = []
    if not mat or not mat.node_tree: return hit
    for n in mat.node_tree.nodes:
        for i in n.inputs:
            if pred(i.name.lower()) and hasattr(i, 'default_value') and not i.is_linked:
                try: i.default_value = value; hit.append(f'{n.name}.{i.name}')
                except Exception: pass
    return hit
OS = di('mpfb.services.objectservice', 'ObjectService')
def apply_curve_hair(h, names, col1, col2, info, density=None):
    cand = [n for n in names if n in CURVE_HAIRS]
    if not cand: return False
    name = random.choice(cand)
    before = set(o.name for o in bpy.data.objects)
    try:
        for o in bpy.context.view_layer.objects: o.select_set(False)
        bpy.context.view_layer.objects.active = h; h.select_set(True)
        r = bpy.ops.mpfb.apply_hair_operator(hair_asset=name)
    except Exception as e:
        info.setdefault('curve_hair_err', []).append(f'{name}: {e}'); return False
    new = [bpy.data.objects[n] for n in set(o.name for o in bpy.data.objects) - before]
    hair = [o for o in new if o.type == 'CURVES' and o.name.split('.')[0] != 'Curves' and not o.name.endswith('_brace')]
    info.setdefault('curve_hair', []).append(f'{name} -> {r}')
    for o in hair:
        info.setdefault('mods', {})[o.name] = [(md.name, md.type, getattr(getattr(md, 'node_group', None), 'name', None)) for md in o.modifiers]
        for md in o.modifiers:
            ng = getattr(md, 'node_group', None)
            if density is not None and md.type == 'NODES' and ng and 'profile' in (md.name + ng.name).lower():   # strand thickness
                try:
                    MS = di('mpfb.services.modifierservice', 'ModifierService')
                    info.setdefault('density_before', []).append(MS.get_node_group_input(md, 'Socket_0')); MS.set_node_group_input(md, 'Socket_0', density)
                except Exception as e: info.setdefault('density_err', []).append(f'{md.name}: {e}')
        m = o.active_material
        info.setdefault('hair_set', []).extend(set_inputs(m, lambda n: n == 'color 1', (*col1, 1.0)))
        set_inputs(m, lambda n: n == 'color 2', (*col2, 1.0))
    return bool(hair)
json.dump(lists, open(os.path.join(OUT, 'assets.json'), 'w'), indent=1)
def pick(sub, *words, avoid=()):
    c = [p for p in lists.get(sub, []) if all(w in os.path.basename(p).lower() for w in words) and not any(a in p.lower() for a in avoid)]
    return random.choice(c) if c else None

# cast: varied gender / age / build / ethnicity, curated asset allow-lists (only normal skins, everyday clothes)
import re
def base(p): return os.path.basename(p).rsplit('.', 1)[0]
def find(sub, name):
    for p in lists.get(sub, []):
        if base(p) == name: return p
    return None
def first(sub, names):
    names = list(names); random.shuffle(names)
    for n in names:
        p = find(sub, n)
        if p: return p
    return None
CAST = [
    dict(name='man_south_asian', hthick=0.7, gender=1.0, age=0.5, muscle=0.6, weight=0.5, height=0.55, race=(0.45, 0.35, 0.20),
         skin=['toigo_light_skin_male_bronze', 'middleage_asian_male'], hair=['short02', 'short04'], brows='eyebrow001', chair=['basic_short_hair'], hc1=(0.035, 0.025, 0.02), hc2=(0.006, 0.004, 0.003), iris=(0.12, 0.06, 0.03), beard=['wild_thick_beard'],
         wear=[['male_casualsuit01', 'male_casualsuit03', 'male_casualsuit04'], ['shoes01', 'shoes02', 'toigo_ankle_boots_male']], wear2=[['male_elegantsuit01'], ['shoes04', 'shoes02']]),
    dict(name='woman_young', gender=0.0, age=0.45, muscle=0.45, weight=0.45, height=0.5, race=(0.10, 0.85, 0.05),
         skin=['young_caucasian_female', 'young_caucasian_female2', 'toigo_light_skin_female_freckles'], hair=['ponytail01', 'long01', 'bob02'], brows='eyebrow010', chair=['hair_to_shoulder'], hc1=(0.16, 0.09, 0.04), hc2=(0.05, 0.025, 0.01), iris=(0.15, 0.32, 0.2),
         wear=[['female_casualsuit01', 'female_casualsuit02', 'female_sportsuit01'], ['toigo_flats', 'toigo_ankle_boots_female', 'shoes05']], wear2=[['toigo_dress_with_tiered_skirt', 'toigo_shift_dress'], ['toigo_ballet_flats', 'toigo_flats']]),
    dict(name='old_man', hthick=0.7, gender=1.0, age=0.9, muscle=0.4, weight=0.6, height=0.45, race=(0.05, 0.9, 0.05),
         skin=['old_caucasian_male', 'onlytheghosts_old_eurasian_male'], hair=['short01', 'short03'], brows='eyebrow004', chair=['basic_short_hair'], hc1=(0.55, 0.53, 0.5), hc2=(0.25, 0.24, 0.23), iris=(0.25, 0.35, 0.45), beard=['wild_beard', 'wild_moustache'],
         wear=[['toigo_fisherman_sweater'], ['toigo_wool_pants'], ['shoes03', 'shoes06']]),
    dict(name='woman_african', gender=0.0, age=0.55, muscle=0.5, weight=0.55, height=0.55, race=(0.03, 0.04, 0.93),
         skin=['young_african_female', 'middleage_african_female'], hair=['afro01', 'braid01', 'bob01'], brows='eyebrow011', chair=['short_ponnytail'], hc1=(0.02, 0.015, 0.012), hc2=(0.004, 0.003, 0.002), iris=(0.08, 0.04, 0.02),
         wear=[['female_casualsuit02', 'female_elegantsuit01', 'toigo_female_suit'], ['toigo_flats', 'toigo_ankle_boots_female']]),
    # door v2 cast (Tier 2): varied faces, bodies, ages, hair; strand hair = MakeHuman hair editor pack (CC0)
    dict(name='man_runner', hthick=0.7, gender=1.0, age=0.42, muscle=0.6, weight=0.45, height=0.6, race=(0.05, 0.9, 0.05),
         skin=['young_caucasian_male', 'middleage_caucasian_male'], hair=['short02', 'short01'], brows='eyebrow001', chair=['basic_short_hair'], hc1=(0.22, 0.12, 0.05), hc2=(0.08, 0.04, 0.02), iris=(0.2, 0.3, 0.45),
         wear=[['male_casualsuit02', 'male_casualsuit01', 'male_casualsuit06'], ['shoes02', 'shoes01']]),
    dict(name='man_african', gender=1.0, age=0.4, muscle=0.7, weight=0.5, height=0.65, race=(0.03, 0.04, 0.93),
         skin=['young_african_male', 'middleage_african_male'], hair=['short04', 'short02'], brows='eyebrow001', chair=['short_hedgehog', 'basic_short_hair'], hc1=(0.015, 0.012, 0.01), hc2=(0.004, 0.003, 0.002), iris=(0.07, 0.04, 0.02),
         wear=[['male_casualsuit05', 'male_casualsuit03', 'male_casualsuit01'], ['shoes01', 'shoes06']]),
    dict(name='man_heavy', gender=1.0, age=0.62, muscle=0.35, weight=0.95, height=0.4, race=(0.2, 0.7, 0.1),
         skin=['middleage_caucasian_male', 'old_caucasian_male'], hair=[], brows='eyebrow004', chair=[], hc1=(0.3, 0.25, 0.2), hc2=(0.1, 0.08, 0.06), iris=(0.15, 0.1, 0.05), beard=['wild_moustache'],
         wear=[['male_casualsuit04', 'male_casualsuit06', 'male_casualsuit02'], ['shoes03', 'shoes02']]),
    dict(name='woman_asian', gender=0.0, age=0.4, muscle=0.45, weight=0.4, height=0.45, race=(0.9, 0.08, 0.02),
         skin=['young_asian_female', 'middleage_asian_female'], hair=['long01', 'bob02'], brows='eyebrow010', chair=['straight_hair_to_shoulder'], hc1=(0.02, 0.015, 0.012), hc2=(0.005, 0.004, 0.003), iris=(0.06, 0.035, 0.02),
         wear=[['female_sportsuit01', 'female_casualsuit01'], ['shoes05', 'toigo_flats']]),
    # WITNESS flight crew, 1982 airline (fictional faces; navy suit + white shirt + tie as uniform)
    dict(name='crew_captain', hthick=0.8, gender=1.0, age=0.66, muscle=0.5, weight=0.55, height=0.55, race=(0.03, 0.94, 0.03),
         skin=['middleage_caucasian_male'], hair=['short02'], brows='eyebrow001', chair=['basic_short_hair'], hc1=(0.09, 0.07, 0.055), hc2=(0.03, 0.022, 0.018), iris=(0.2, 0.28, 0.35),
         wear=[['toigo_male_suit_tie_and_jacket'], ['shoes04', 'shoes02']]),
    dict(name='crew_fo', hthick=0.8, gender=1.0, age=0.56, muscle=0.55, weight=0.45, height=0.6, race=(0.03, 0.94, 0.03),
         skin=['young_caucasian_male2', 'young_caucasian_male'], hair=['short01'], brows='eyebrow001', chair=['short_crown', 'basic_short_hair'], hc1=(0.2, 0.13, 0.07), hc2=(0.07, 0.045, 0.025), iris=(0.12, 0.08, 0.05),
         wear=[['toigo_male_suit_tie_and_jacket'], ['shoes04', 'shoes02']]),
    dict(name='crew_engineer', hthick=0.7, gender=1.0, age=0.7, muscle=0.45, weight=0.62, height=0.5, race=(0.03, 0.94, 0.03),
         skin=['middleage_caucasian_male', 'old_caucasian_male'], hair=['short03'], brows='eyebrow004', chair=['basic_short_hair'], hc1=(0.32, 0.3, 0.28), hc2=(0.12, 0.11, 0.1), iris=(0.25, 0.35, 0.45), beard=['wild_moustache'],
         wear=[['toigo_male_suit_tie_and_jacket'], ['shoes04', 'shoes02']]),
    dict(name='crew_attendant', gender=0.0, age=0.53, muscle=0.45, weight=0.45, height=0.5, race=(0.04, 0.93, 0.03),
         skin=['young_caucasian_female2', 'young_caucasian_female'], hair=['ponytail01'], brows='eyebrow010', chair=['hair_to_shoulder'], hc1=(0.1, 0.06, 0.03), hc2=(0.03, 0.018, 0.01), iris=(0.15, 0.25, 0.3),
         wear=[['toigo_female_suit', 'toigo_female_suit_2'], ['toigo_flats']]),
    # WITNESS crew of a 1985 Taiwanese airline (China Airlines 006 story): fictional East Asian faces, same uniform
    dict(name='crew_captain_tw', hthick=0.8, gender=1.0, age=0.68, muscle=0.5, weight=0.55, height=0.5, race=(0.94, 0.04, 0.02),
         skin=['middleage_asian_male'], hair=['short02'], brows='eyebrow001', chair=['basic_short_hair'], hc1=(0.03, 0.026, 0.024), hc2=(0.008, 0.007, 0.006), iris=(0.06, 0.035, 0.02),
         wear=[['toigo_male_suit_tie_and_jacket'], ['shoes04', 'shoes02']]),
    dict(name='crew_fo_tw', hthick=0.8, gender=1.0, age=0.5, muscle=0.55, weight=0.45, height=0.55, race=(0.94, 0.04, 0.02),
         skin=['middleage_asian_male'], hair=['short01'], brows='eyebrow001', chair=['short_crown', 'basic_short_hair'], hc1=(0.018, 0.015, 0.013), hc2=(0.004, 0.0035, 0.003), iris=(0.05, 0.03, 0.02),
         wear=[['toigo_male_suit_tie_and_jacket'], ['shoes04', 'shoes02']]),
    dict(name='crew_engineer_tw', hthick=0.7, gender=1.0, age=0.6, muscle=0.45, weight=0.6, height=0.48, race=(0.94, 0.04, 0.02),
         skin=['middleage_asian_male'], hair=['short03'], brows='eyebrow004', chair=['basic_short_hair'], hc1=(0.05, 0.045, 0.04), hc2=(0.015, 0.013, 0.012), iris=(0.06, 0.035, 0.02),
         wear=[['toigo_male_suit_tie_and_jacket'], ['shoes04', 'shoes02']]),
    # Zack-style "you" reels: everyday family cast (fictional faces), one new cast per story
    dict(name='kid_boy', hthick=0.6, gender=1.0, age=0.19, muscle=0.45, weight=0.5, height=0.5, race=(0.15, 0.75, 0.10),
         skin=['young_caucasian_male', 'young_caucasian_male2'], hair=['short02'], brows='eyebrow001', chair=[], hc1=(0.12, 0.06, 0.025), hc2=(0.04, 0.02, 0.008), iris=(0.12, 0.07, 0.03),
         wear=[['male_casualsuit01', 'male_casualsuit02'], ['shoes01', 'shoes02']]),
    dict(name='mom_gum', gender=0.0, age=0.62, muscle=0.45, weight=0.5, height=0.5, race=(0.15, 0.75, 0.10),
         skin=['young_caucasian_female', 'young_caucasian_female2'], hair=['bob02', 'long01'], brows='eyebrow010', chair=['hair_to_shoulder'], hc1=(0.1, 0.05, 0.02), hc2=(0.035, 0.018, 0.007), iris=(0.12, 0.07, 0.03),
         wear=[['female_casualsuit01', 'female_casualsuit02'], ['toigo_flats', 'shoes05']]),
    # REAL cast library (15 Dec): card hair only (chair=[]; strand hair cannot export to glb -> bald), face units on, reused across reels
    dict(name='real_girl', gender=0.0, age=0.16, muscle=0.4, weight=0.45, height=0.5, race=(0.2, 0.7, 0.1),
         skin=['young_caucasian_female', 'young_caucasian_female2'], hair=['ponytail01', 'bob02'], brows='eyebrow010', chair=[], hc1=(0.1, 0.06, 0.03), hc2=(0.03, 0.018, 0.01), iris=(0.1, 0.06, 0.03),
         wear=[['female_casualsuit01', 'female_sportsuit01'], ['shoes05', 'toigo_flats']]),
    dict(name='real_teen', gender=1.0, age=0.32, muscle=0.5, weight=0.45, height=0.6, race=(0.5, 0.3, 0.2),
         skin=['toigo_light_skin_male_bronze', 'young_caucasian_male2'], hair=['short04', 'short01'], brows='eyebrow001', chair=[], hc1=(0.03, 0.022, 0.018), hc2=(0.008, 0.006, 0.005), iris=(0.08, 0.05, 0.03),
         wear=[['male_casualsuit03', 'male_casualsuit05'], ['shoes01', 'shoes02']]),
    dict(name='real_dad', gender=1.0, age=0.52, muscle=0.55, weight=0.6, height=0.55, race=(0.55, 0.3, 0.15),
         skin=['middleage_asian_male', 'toigo_light_skin_male_bronze'], hair=['short02', 'short03'], brows='eyebrow001', chair=[], hc1=(0.03, 0.025, 0.02), hc2=(0.008, 0.006, 0.005), iris=(0.07, 0.04, 0.02),
         wear=[['male_casualsuit04', 'male_casualsuit01'], ['shoes02', 'shoes06']]),
    dict(name='real_mom', gender=0.0, age=0.62, muscle=0.45, weight=0.58, height=0.5, race=(0.55, 0.3, 0.15),
         skin=['middleage_asian_female', 'middleage_caucasian_female'], hair=['braid01', 'ponytail01'], brows='eyebrow010', chair=[], hc1=(0.05, 0.03, 0.02), hc2=(0.015, 0.01, 0.006), iris=(0.09, 0.05, 0.03),
         wear=[['female_casualsuit02', 'female_casualsuit01'], ['toigo_flats', 'shoes05']]),
    dict(name='real_grandpa', gender=1.0, age=0.9, muscle=0.4, weight=0.55, height=0.48, race=(0.1, 0.85, 0.05),
         skin=['old_caucasian_male', 'onlytheghosts_old_eurasian_male'], hair=['short02', 'short01'], brows='eyebrow004', chair=[], hc1=(0.55, 0.53, 0.5), hc2=(0.25, 0.24, 0.23), iris=(0.25, 0.35, 0.45),
         wear=[['toigo_fisherman_sweater'], ['toigo_wool_pants'], ['shoes03', 'shoes06']]),
    dict(name='real_grandma', gender=0.0, age=0.9, muscle=0.35, weight=0.6, height=0.45, race=(0.1, 0.85, 0.05),
         skin=['old_caucasian_female', 'middleage_caucasian_female', 'young_caucasian_female'], hair=['ponytail01', 'braid01'], brows='eyebrow010', chair=[], hc1=(0.6, 0.58, 0.55), hc2=(0.3, 0.29, 0.28), iris=(0.2, 0.25, 0.3),
         wear=[['female_casualsuit02', 'female_elegantsuit01'], ['toigo_flats', 'shoes05']]),
]
BVH = os.environ.get('BVH', '')
if BVH: CAST = CAST[:1]
if os.environ.get('CAST_ONLY'): CAST = [c for c in CAST if c['name'] == os.environ['CAST_ONLY']]
if os.environ.get('CAST_LIST'): CAST = [c for n in os.environ['CAST_LIST'].split(',') for c in CAST if c['name'] == n.strip()]
RIG = os.environ.get('RIG') or ('cmu_mb' if BVH else 'default')
random.seed(int(os.environ.get('CAST_SEED', '11')))
def armature_of_any(h): return h.parent
people = []
for i, c in enumerate(CAST):
    t0 = time.time()
    m = TS.get_default_macro_info_dict()
    for k in ['gender', 'age', 'muscle', 'weight', 'height']: m[k] = c[k]
    m['race'] = {'asian': c['race'][0], 'caucasian': c['race'][1], 'african': c['race'][2]}
    h = HS.create_human(macro_detail_dict=m); h.name = c['name']
    info = {'macro': m}
    skin = first('skins', c['skin'])
    try: HS.set_character_skin(skin, h, skin_type='ENHANCED_SSS'); info['skin'] = base(skin) if skin else None
    except Exception as e: info['skin_err'] = str(e)
    parts = [('eyes', 'high-poly', 'Eyes', 'PROCEDURAL_EYES'), ('eyebrows', c['brows'], 'Eyebrows', 'MAKESKIN'), ('eyelashes', 'eyelashes01', 'Eyelashes', 'MAKESKIN'),
             ('teeth', 'teeth_base', 'Teeth', 'MAKESKIN'), ('tongue', 'tongue01', 'Tongue', 'MAKESKIN')]
    for sub, nm, atype, mt in parts:
        p = find(sub, nm) or (lists[sub][0] if lists.get(sub) else None)
        if not p: continue
        try: HS.add_mhclo_asset(p, h, asset_type=atype, material_type=mt); info[atype] = base(p)
        except Exception as e:
            info[atype + '_err'] = str(e)
            if mt != 'MAKESKIN':
                try: HS.add_mhclo_asset(p, h, asset_type=atype, material_type='MAKESKIN'); info[atype] = base(p) + ' (makeskin)'
                except Exception as e2: info[atype + '_err2'] = str(e2)
    try: HS.add_builtin_rig(h, RIG); info['rig'] = RIG
    except Exception as e: info['rig_err'] = str(e)
    try: eyes = OS.find_object_of_type_amongst_nearest_relatives(h, 'Eyes')
    except Exception as e: eyes = None; info['eyes_find_err'] = str(e)
    if eyes:
        em = eyes.active_material; info['eye_mat'] = node_dump(em)
        info['eye_set'] = set_inputs(em, lambda n: 'iris' in n and ('color' in n or 'colour' in n), (*c['iris'], 1.0))
    curve_ok = apply_curve_hair(h, c['chair'], c['hc1'], c['hc2'], info, density=c.get('hthick'))
    if c.get('beard'): apply_curve_hair(h, c['beard'], c['hc1'], c['hc2'], info)
    wear = c.get('wear2') if (os.environ.get('CAST_LIST') and c.get('wear2')) else c['wear']      # door v2 cast: no shared blue tees
    wanted = ([] if curve_ok else [(first('hair', c['hair']), 'Hair')]) + [(first('clothes', g), 'Clothes') for g in wear]
    for p, atype in wanted:
        if not p: info.setdefault('missing', []).append(atype); continue
        try: HS.add_mhclo_asset(p, h, asset_type=atype, material_type='MAKESKIN'); info.setdefault('worn', []).append(base(p))
        except Exception as e: info.setdefault('worn_err', []).append(f'{base(p)}: {e}')
    if os.environ.get('FACE_KEYS'):   # face expression units bundled with MPFB (MakeHuman CC0 targets) as zero-weight shape keys,
        # named with ARKit names so FaceService.interpolate_targets copies them onto eyebrows/eyelashes/teeth
        try:
            import numpy as np
            mp = os.path.dirname(sys.modules[[m for m in sys.modules if m.endswith('mpfb') or m.endswith('.mpfb')][0]].__file__)
            ud = os.path.join(mp, 'data', 'targets', 'expression', 'units', 'caucasian')
            MAP = {'eye-left-closure': 'eyeBlinkLeft', 'eye-right-closure': 'eyeBlinkRight', 'eye-left-opened-up': 'eyeWideLeft', 'eye-right-opened-up': 'eyeWideRight',
                   'eye-left-slit': 'eyeSquintLeft', 'eye-right-slit': 'eyeSquintRight', 'eyebrows-left-down': 'browDownLeft', 'eyebrows-right-down': 'browDownRight',
                   'eyebrows-left-extern-up': 'browOuterUpLeft', 'eyebrows-right-extern-up': 'browOuterUpRight', 'mouth-open': 'jawOpen',
                   'mouth-corner-puller': 'mouthSmileLeft', 'mouth-compression': 'mouthPressLeft', 'mouth-pursing': 'mouthPucker', 'mouth-depression': 'mouthFrownLeft',
                   'mouth-elevation': 'mouthShrugUpper', 'mouth-retraction': 'mouthStretchLeft', 'mouth-protusion': 'mouthFunnel', 'mouth-eversion': 'mouthRollLower',
                   'nose-left-elevation': 'noseSneerLeft', 'nose-right-elevation': 'noseSneerRight', 'eyebrows-left-inner-up': '_biL', 'eyebrows-right-inner-up': '_biR'}
            for f, n in MAP.items():
                fp = os.path.join(ud, f + '.target.gz')
                if os.path.exists(fp): TS.load_target(h, fp, weight=0.0, name=n)
                else: info.setdefault('face_missing', []).append(f)
            kb = h.data.shape_keys.key_blocks
            if '_biL' in kb and '_biR' in kb:   # one browInnerUp from both inner-brow units
                nv = len(h.data.vertices); b0 = np.empty(nv * 3); kb[0].data.foreach_get('co', b0)
                l = np.empty(nv * 3); r = np.empty(nv * 3); kb['_biL'].data.foreach_get('co', l); kb['_biR'].data.foreach_get('co', r)
                k = h.shape_key_add(name='browInnerUp', from_mix=False); k.data.foreach_set('co', b0 + (l - b0) + (r - b0)); k.value = 0.0
                h.shape_key_remove(kb['_biL']); h.shape_key_remove(h.data.shape_keys.key_blocks['_biR'])
            info['face_keys'] = [k.name for k in h.data.shape_keys.key_blocks if k.name in MAP.values() or k.name == 'browInnerUp']
            FS = di('mpfb.services.faceservice', 'FaceService'); FS.interpolate_targets(h); info['face_interp'] = True
        except Exception as e: info['face_err'] = str(e)[:300]
    sub = h.modifiers.new('subd', 'SUBSURF'); sub.levels = 1; sub.render_levels = 2
    info['secs'] = round(time.time() - t0, 1)
    report[c['name']] = info
    people.append(h)
    print('made', c['name'], info, flush=True)

SAVE = os.environ.get('SAVE_BLEND')
if SAVE:
    bpy.context.view_layer.update()   # reusable person asset (rest pose, default rig) for story4 scenes; textures packed in
    # bake the body shape: MPFB drives its shape keys from add-on properties; in a scene without MPFB those drivers fail,
    # the face falls back to the base mesh and the fitted eyes/teeth poke out of it
    for o in list(bpy.data.objects):
        if o.type != 'MESH' or not o.data.shape_keys: continue
        try:
            sk = o.data.shape_keys.key_blocks
            vals = {k.name: k.value for k in sk}            # driver-evaluated values (read BEFORE the drivers go)
            try:                                             # the evaluated copy holds what the drivers computed
                ek = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.shape_keys
                if ek: vals.update({k.name: k.value for k in ek.key_blocks if k.name in vals})
            except Exception as e: report.setdefault('bake_err', []).append(f'{o.name} eval: {e}')
            report.setdefault('baked_sum', {})[o.name] = round(sum(vals.values()), 3)
            o.data.shape_keys.animation_data_clear()
            # freeze the values but KEEP the keys: applying the mix moved the mesh rest positions and the strand
            # hair/beard (deform-on-surface) slid off the head
            for k in sk: k.value = vals[k.name]
            report.setdefault('baked_shapes', []).append(o.name)
        except Exception as e: report.setdefault('bake_err', []).append(f'{o.name}: {e}')
    try: bpy.ops.file.pack_all()
    except Exception as e: report['pack_err'] = str(e)
    bpy.ops.wm.save_as_mainfile(filepath=SAVE, compress=True, copy=True); report['saved'] = SAVE
    report['save_objects'] = [(o.name, o.type, o.parent.name if o.parent else None) for o in bpy.data.objects]

# arms down from the A/T pose: aim upper/lower arm bones in world space
def armature_of(h):
    return next((o for o in bpy.data.objects if o.type == 'ARMATURE' and (h.parent == o or o in [m.object for m in h.modifiers if m.type == 'ARMATURE'])), None)
def aim(arm, pb, d_world):
    bpy.context.view_layer.update()
    cur = (arm.matrix_world.to_3x3() @ (pb.tail - pb.head)).normalized()
    q = cur.rotation_difference(Vector(d_world).normalized())
    mw = arm.matrix_world.to_3x3(); local = mw.inverted() @ q.to_matrix() @ mw
    m = pb.matrix.copy(); r = local @ m.to_3x3(); new = r.to_4x4(); new.translation = m.translation
    pb.matrix = new
for idx, h in enumerate([] if BVH else people):
    arm = armature_of(h)
    report.setdefault('bones', {})[h.name] = [b.name for b in arm.pose.bones][:60] if arm else None
    if not arm: continue
    for side, sx in [('l', 1), ('r', -1)]:
        ua = next((b for b in arm.pose.bones if b.name.lower().replace('.', '_') in (f'upperarm01_{side}', f'upperarm_{side}', f'upper_arm_{side}')), None)
        la = next((b for b in arm.pose.bones if b.name.lower().replace('.', '_') in (f'lowerarm01_{side}', f'lowerarm_{side}', f'forearm_{side}')), None)
        if ua: aim(arm, ua, (sx * 0.2, 0.02, -1))
        if la: aim(arm, la, (sx * 0.08, -0.3, -1))
bpy.context.view_layer.update()
# lineup
xs = [(i - (len(people) - 1) / 2) * 0.7 for i in range(len(people))]
for x, h in zip(xs, people):
    root = armature_of(h) or h; root.location.x = x
for o in bpy.data.objects:
    if o.type == 'MESH' and 'helper' not in o.name.lower():
        if not any(m.type == 'SUBSURF' for m in o.modifiers): pass
bpy.context.view_layer.update()

sc = bpy.context.scene
sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.samples = SPP; cy.use_denoising = True
if DEV == 'GPU':
    pr = bpy.context.preferences.addons['cycles'].preferences
    for kind in ('OPTIX', 'CUDA'):
        try:
            pr.compute_device_type = kind; pr.get_devices()
            if any(d.type == kind for d in pr.devices): break
        except Exception: pass
    for d in pr.devices: d.use = d.type != 'CPU'
    cy.device = 'GPU'
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Base Contrast'
except Exception as e: print('look', e)
bpy.ops.mesh.primitive_plane_add(size=40); fl = bpy.context.object
fm = bpy.data.materials.new('floor'); fm.use_nodes = True; fm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.62, 0.55, 0.48, 1); fl.data.materials.append(fm)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.75, 0.82, 0.95, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.25
def area(name, loc, energy, size, color=(1, 1, 1)):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.size = size; l.color = color
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = loc
    d = Vector((0, 0, 1.4)) - Vector(loc); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
area('key', (-2.2, -3.2, 3.0), 320, 2.5, (1, 0.95, 0.88))
area('fill', (2.8, -2.5, 1.6), 70, 3.0, (0.85, 0.9, 1))
area('rim', (1.0, 3.0, 3.2), 380, 1.5)
cam_d = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam
def look(cam, loc, tgt): cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
sc.render.resolution_x = W; sc.render.resolution_y = H
def head_pos(h):
    arm = armature_of(h)
    if arm:
        b = next((b for b in arm.pose.bones if b.name.lower() == 'head'), None)
        if b: return arm.matrix_world @ b.head
    pts = [h.matrix_world @ Vector(c) for c in h.bound_box]; return Vector((sum(p.x for p in pts) / 8, 0, max(p.z for p in pts) - 0.12))
shots = [] if BVH else [('lineup', None)] + [(h.name, h) for h in people]
if BVH:
    h = people[0]; dest = armature_of(h); dest.location = (0, 0, 0)
    bpy.ops.import_anim.bvh(filepath=BVH, rotate_mode='NATIVE', use_fps_scale=True, update_scene_fps=False, update_scene_duration=False)
    src = bpy.context.object; report['bvh_bones'] = [b.name for b in src.data.bones]
    sc.render.fps = 24
    act = src.animation_data.action; f0, f1 = [int(x) for x in act.frame_range]; report['bvh_frames'] = (f0, f1)
    bpy.context.scene.frame_set(f0); bpy.context.view_layer.update()
    sh = (src.matrix_world @ src.pose.bones['Hips'].head).z; dh = (dest.matrix_world @ dest.pose.bones['Hips'].head).z
    k = dh / sh if sh > 1e-4 else 1.0; src.scale = (src.scale.x * k,) * 3; bpy.context.view_layer.update()
    report['bvh_scale'] = k
    # same bone rolls -> world rotations transfer one to one
    def rolls(o):
        bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='EDIT'); r = {b.name: b.roll for b in o.data.edit_bones}; bpy.ops.object.mode_set(mode='OBJECT'); return r
    sr = rolls(src)
    bpy.context.view_layer.objects.active = dest; bpy.ops.object.mode_set(mode='EDIT')
    for b in dest.data.edit_bones:
        if b.name in sr: b.roll = sr[b.name]
    bpy.ops.object.mode_set(mode='OBJECT')
    matched = []
    for pb in dest.pose.bones:
        if pb.name in src.pose.bones:
            c = pb.constraints.new('COPY_ROTATION'); c.target = src; c.subtarget = pb.name; c.owner_space = c.target_space = 'WORLD'; matched.append(pb.name)
    c = dest.pose.bones['Hips'].constraints.new('COPY_LOCATION'); c.target = src; c.subtarget = 'Hips'; c.owner_space = c.target_space = 'WORLD'
    report['matched'] = matched
    src.hide_render = True; src.hide_viewport = True
    # feet on the floor: lowest foot over the clip
    lows = []
    for f in range(f0, f1 + 1, 4):
        sc.frame_set(f)
        lows.append(min((dest.matrix_world @ dest.pose.bones[n].tail).z for n in ('LeftToeBase', 'RightToeBase') if n in dest.pose.bones))
    src.location.z -= min(lows) - 0.02; report['floor_shift'] = min(lows)
    N = int(os.environ.get('FRAMES', '96')); f1 = min(f1, f0 + N - 1)
    sc.frame_start, sc.frame_end = f0, f1
    cam_d.lens = 30; cam_d.dof.use_dof = True; cam_d.dof.aperture_fstop = 4
    for f in range(f0, f1 + 1):
        sc.frame_set(f); hp = dest.matrix_world @ dest.pose.bones['Hips'].head
        t = (f - f0) / max(1, f1 - f0); ang = math.radians(-60 + 80 * t)
        loc = hp + Vector((math.sin(ang) * 2.6, -math.cos(ang) * 2.6, -0.45 + 0.2 * t)); look(cam, loc, hp + Vector((0, 0, 0.25)))
        cam_d.dof.focus_distance = (loc - hp).length
        cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f); cam_d.keyframe_insert('dof.focus_distance', frame=f)
    sc.render.fps = 24; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92
    sc.render.filepath = os.path.join(OUT, 'frames', 'f_'); t0 = time.time()
    bpy.ops.render.render(animation=True)
    report['anim_s'] = round(time.time() - t0, 1); report['anim_frames'] = f1 - f0 + 1
for name, h in shots:
    t0 = time.time()
    if h is None:
        cam_d.lens = 45; cam_d.dof.use_dof = False; look(cam, (0, -2.6 - 0.75 * len(people), 1.1), (0, 0, 0.9))
    else:
        hp = head_pos(h) + Vector((0, 0, 0.06)); cam_d.lens = 85; cam_d.dof.use_dof = True; cam_d.dof.aperture_fstop = 2.8
        loc = hp + Vector((0.35, -1.25, 0.03)); look(cam, loc, hp); cam_d.dof.focus_distance = (loc - hp).length
    sc.render.filepath = os.path.join(OUT, f'{name}.png'); bpy.ops.render.render(write_still=True)
    report.setdefault('render_s', {})[name] = round(time.time() - t0, 1)
json.dump(report, open(os.path.join(OUT, 'report.json'), 'w'), indent=1, default=str)
print('REPORT', json.dumps(report, default=str)[:4000])
