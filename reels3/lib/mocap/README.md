# Shared mocap library (grows daily)
All clips are CMU/MPFB-named BVH (Y-up) that reels3/*/src/mocap.js retargets onto the real_* MakeHuman cast.
- quaternius/ : Quaternius Universal Animation Library (free/standard), CC0. 46 game-style clips (short: PickUp 0.9 s, Hit 0.4 s -> play at speed 0.4-0.6).
Add a new bank: `python tools/mocap/gltf2bvh.py <file.gltf|.fbx> <outdir> <prefix>` (needs `pip install bpy`), then
`python tools/mocap/rename_bvh.py quat|mixamo <outdir>/*.bvh`. Mixamo / Rokoko (Mixamo skeleton) FBX use the `mixamo` map.
Test any clip on a person: reels3/motionlab/index.html?clips=quaternius/q_Walk_Loop&who=real_dad
