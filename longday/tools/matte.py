import sys,cv2,numpy as np,onnxruntime as o
s=o.InferenceSession('/tmp/seg/rvm.onnx')
for p in sys.argv[1:]:
    x=cv2.imread(p); r=[np.zeros((1,1,1,1),np.float32)]*4; a=(x[...,::-1].transpose(2,0,1)[None]/255).astype(np.float32)
    for _ in range(4): q=s.run(None,dict(src=a,r1i=r[0],r2i=r[1],r3i=r[2],r4i=r[3],downsample_ratio=np.array([.3],np.float32))); r=q[2:]
    cv2.imwrite(p.replace('.png','_m.png'),np.dstack([x,(q[1][0,0]*255).astype(np.uint8)]))
