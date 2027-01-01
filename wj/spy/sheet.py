"""3 pictures per shot side by side: python3 sheet.py DIR out.jpg S1,S2"""
import sys, glob, cv2, numpy as np
R = []
for s in sys.argv[3].split(','):
    q = [cv2.resize(cv2.imread(p), (640, 360), interpolation=cv2.INTER_AREA) for p in sorted(glob.glob(f'{sys.argv[1]}/{s}_*.jpg'))[:3]]
    if q: q += [np.zeros_like(q[0])] * (3 - len(q)); cv2.putText(q[0], s, (8, 30), 0, 1, (0, 255, 255), 2); R.append(np.hstack(q))
cv2.imwrite(sys.argv[2], np.vstack(R))
