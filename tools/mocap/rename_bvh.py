# rename source rig joints to CMU/MPFB names. usage: rename_bvh.py map(quat|mixamo) files...
import sys, re
M = {'quat': {'DEF-hips':'Hips','DEF-spine.001':'LowerBack','DEF-spine.002':'Spine','DEF-spine.003':'Spine1','DEF-neck':'Neck','DEF-head':'Head',
  'DEF-thigh.L':'LeftUpLeg','DEF-shin.L':'LeftLeg','DEF-foot.L':'LeftFoot','DEF-toe.L':'LeftToeBase',
  'DEF-thigh.R':'RightUpLeg','DEF-shin.R':'RightLeg','DEF-foot.R':'RightFoot','DEF-toe.R':'RightToeBase',
  'DEF-shoulder.L':'LeftShoulder','DEF-upper_arm.L':'LeftArm','DEF-forearm.L':'LeftForeArm','DEF-hand.L':'LeftHand',
  'DEF-shoulder.R':'RightShoulder','DEF-upper_arm.R':'RightArm','DEF-forearm.R':'RightForeArm','DEF-hand.R':'RightHand'},
 'soma': {'Hips':'Hips','Spine1':'LowerBack','Spine2':'Spine','Chest':'Spine1','Neck1':'Neck','Neck2':'Neck1','Head':'Head',
  'LeftLeg':'LeftUpLeg','LeftShin':'LeftLeg','LeftFoot':'LeftFoot','LeftToeBase':'LeftToeBase',
  'RightLeg':'RightUpLeg','RightShin':'RightLeg','RightFoot':'RightFoot','RightToeBase':'RightToeBase',
  'LeftShoulder':'LeftShoulder','LeftArm':'LeftArm','LeftForeArm':'LeftForeArm','LeftHand':'LeftHand',
  'RightShoulder':'RightShoulder','RightArm':'RightArm','RightForeArm':'RightForeArm','RightHand':'RightHand'},
 'mixamo': {'Hips':'Hips','Spine':'LowerBack','Spine1':'Spine','Spine2':'Spine1','Neck':'Neck','Head':'Head',
  'LeftUpLeg':'LeftUpLeg','LeftLeg':'LeftLeg','LeftFoot':'LeftFoot','LeftToeBase':'LeftToeBase',
  'RightUpLeg':'RightUpLeg','RightLeg':'RightLeg','RightFoot':'RightFoot','RightToeBase':'RightToeBase',
  'LeftShoulder':'LeftShoulder','LeftArm':'LeftArm','LeftForeArm':'LeftForeArm','LeftHand':'LeftHand',
  'RightShoulder':'RightShoulder','RightArm':'RightArm','RightForeArm':'RightForeArm','RightHand':'RightHand'}}
m = M[sys.argv[1]]
for f in sys.argv[2:]:
    s = open(f).read()
    def sub(mo):
        n = re.sub(r'^.*?:', '', mo.group(2))   # strip mixamorig: prefix
        n2 = m.get(n)
        return mo.group(1) + (n2 if n2 else 'x_' + n)
    s = re.sub(r'^(\s*(?:ROOT|JOINT) )(\S+)', sub, s, flags=re.M)
    open(f, 'w').write(s)
