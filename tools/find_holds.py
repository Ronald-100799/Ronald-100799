"""Find held poses (low-motion stretches) in a posing video.
Usage: python3 -I tools/find_holds.py VIDEO [min_hold_s=1.2] [thresh=auto]
Prints: start end duration mean_motion for each hold, plus a motion curve to VIDEO.motion.json."""
import sys, subprocess, json, numpy as np
vid = sys.argv[1]; minh = float(sys.argv[2]) if len(sys.argv) > 2 else 1.2
W, H, FPS = 72, 128, 10
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", vid, "-map", "0:v:0", "-vf", f"fps={FPS},scale={W}:{H},format=gray",
                      "-f", "rawvideo", "-"], capture_output=True).stdout
f = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)
m = np.r_[0, np.abs(np.diff(f, axis=0)).mean(axis=(1, 2))]
ms = np.convolve(m, np.ones(5) / 5, "same")                     # 0.5 s smoothing
thr = float(sys.argv[3]) if len(sys.argv) > 3 else float(np.percentile(ms, 35))
json.dump({"fps": FPS, "motion": [round(x, 3) for x in ms.tolist()], "thr": thr}, open(vid + ".motion.json", "w"))
low = ms < thr; i = 0; out = []
while i < len(low):
    if low[i]:
        j = i
        while j < len(low) and low[j]: j += 1
        if (j - i) / FPS >= minh: out.append((i / FPS, j / FPS, (j - i) / FPS, ms[i:j].mean()))
        i = j
    else: i += 1
print(f"# {vid}: {len(f)/FPS:.1f}s thr={thr:.2f} holds={len(out)}")
for s, e, d, mm in out: print(f"{s:7.1f} {e:7.1f} {d:5.1f} {mm:.2f}")
