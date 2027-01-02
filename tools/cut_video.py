"""Cut a list of source spans out of a video and join them (straight cuts, 10 ms audio fades), memory-safe.
Usage: python3 -I tools/cut_video.py VIDEO IN16k.wav SPANS.json OUT.mp4
SPANS.json: [[start, end, "label"], ...] in source seconds (0.08 s pre / 0.16 s post padding added); an edge given as {"near": t}
snaps to the quietest 10 ms within -0.15/+0.05 s of t (use it for trims inside an utterance). Each span is encoded separately
(H.264 CRF 17, AAC 192k, timeline reset before fades) and the parts are concatenated losslessly."""
import json, sys, subprocess, wave, numpy as np
video, wav, spans, out = sys.argv[1], sys.argv[2], json.loads(open(sys.argv[3]).read()), sys.argv[4]
w = wave.open(wav); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
db = 20 * np.log10(np.sqrt((a[:len(a)//160*160].reshape(-1, 160) ** 2).mean(1)) + 1e-9)
def snap(t):
    lo, hi = int((t - 0.15) * 100), int((t + 0.05) * 100)
    return (lo + int(np.argmin(db[lo:hi]))) / 100
PRE, POST = 0.08, 0.16
segs = []
for s, e, lab in spans:
    s = snap(s["near"]) if isinstance(s, dict) else s - PRE
    e = snap(e["near"]) if isinstance(e, dict) else e + POST
    segs.append((round(max(0, s), 3), round(e, 3), lab))
import os, tempfile
tmp = tempfile.mkdtemp(dir=os.path.dirname(os.path.abspath(out)))
parts, t = [], 0.0
for i, (s, e, lab) in enumerate(segs):
    d = round(e - s, 3)
    part = os.path.join(tmp, f"p{i:02d}.mp4")
    # seek just before the cut, then decode-accurate trim; every part gets identical encoder settings so they concat losslessly
    pre = s - max(0, s - 2)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0, s - 2):.3f}", "-i", video,
                    "-map", "0:v:0", "-map", "0:a:0",
                    "-vf", f"trim=start={pre:.3f}:duration={d},setpts=PTS-STARTPTS,format=yuv420p",
                    "-af", f"atrim=start={pre:.3f}:duration={d},asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st={d - 0.01:.3f}:d=0.01",
                    "-r", "30000/1001", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-profile:v", "high", "-g", "60",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", part], check=True)
    parts.append(part)
    print(f"{lab:10s} src {s:7.2f}-{e:7.2f} -> out {t:6.2f}-{t + d:6.2f}", flush=True); t += d
lst = os.path.join(tmp, "list.txt")
open(lst, "w").write("".join(f"file '{p_}'\n" for p_ in parts))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-movflags", "+faststart", out], check=True)
print(f"total {t:.2f}s -> {out}")
