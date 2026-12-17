"""Split speech into utterances at pauses (for retake detection).
Usage: python3 -I tools/split_utterances.py IN16k.wav OUT.json
IN must be mono 16 kHz 16-bit (ffmpeg -i X -map 0:a:0 -ac 1 -ar 16000 IN16k.wav).
Writes [[start, end], ...] in seconds; gaps < 0.25 s are merged, blips < 0.15 s dropped."""
import wave, json, sys, numpy as np
w = wave.open(sys.argv[1]); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
db = 20 * np.log10(np.sqrt((a[:len(a)//160*160].reshape(-1, 160) ** 2).mean(1)) + 1e-9)
db = np.convolve(db, np.ones(5) / 5, 'same')
floor, p85 = np.percentile(db, 15), np.percentile(db, 85)
thr = max(floor + 10, p85 - 24)
segs, s = [], None
for i, v in enumerate(list(db > thr) + [False]):
    if v and s is None: s = i
    if not v and s is not None: segs.append([s, i]); s = None
m = []
for s, e in segs:
    if m and s - m[-1][1] < 25: m[-1][1] = e
    else: m.append([s, e])
m = [[s / 100, e / 100] for s, e in m if e - s >= 15]
json.dump(m, open(sys.argv[2], 'w'))
print(f"thr {thr:.1f} dB · {len(m)} utterances · speech {sum(e - s for s, e in m):.1f}s")
