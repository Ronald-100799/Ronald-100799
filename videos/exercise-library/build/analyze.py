"""Analyse one proxy clip: per-frame camera motion and the main person's box + pose keypoints.
Usage: python3 build/analyze.py NNNN   (reads renders/proxy/NNNN.mp4, writes renders/ana/NNNN.json)"""
import sys, json, os, cv2, numpy as np
from ultralytics import YOLO
n = sys.argv[1]; root = os.path.join(os.path.dirname(__file__), '..', 'renders')
cap = cv2.VideoCapture(f'{root}/proxy/{n}.mp4'); fps = cap.get(cv2.CAP_PROP_FPS)
model = YOLO(f'{root}/yolo11n-pose.pt')
frames, prev = [], None
i = 0
while True:
    ok, fr = cap.read()
    if not ok: break
    g = cv2.resize(cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY), (64, 64)).astype(np.float32)
    motion = float(np.abs(g - prev).mean()) if prev is not None else 0.0
    prev = g
    rec = {'t': round(i / fps, 2), 'm': round(motion, 2), 'p': []}
    if i % 2 == 0:  # pose at 5 fps
        r = model(fr, imgsz=640, verbose=False, conf=0.3)[0]
        H, W = fr.shape[:2]
        for b, k in zip(r.boxes.xyxy.tolist(), r.keypoints.data.tolist()):
            rec['p'].append({'b': [round(b[0]/W, 3), round(b[1]/H, 3), round(b[2]/W, 3), round(b[3]/H, 3)],
                             'k': [[round(x/W, 3), round(y/H, 3), round(c, 2)] for x, y, c in k]})
    frames.append(rec); i += 1
os.makedirs(f'{root}/ana', exist_ok=True)
json.dump({'fps': fps, 'W': W, 'H': H, 'frames': frames}, open(f'{root}/ana/{n}.json', 'w'))
print(n, len(frames), 'frames')
