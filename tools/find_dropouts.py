"""Find digital-silence dropouts (exact zeros) in a recording — DJI/phone mics sometimes drop out mid-take.
Usage: python3 -I tools/find_dropouts.py IN16k.wav   -> list of (start, end) runs longer than 0.1 s"""
import wave, sys, numpy as np
w = wave.open(sys.argv[1]); a = np.frombuffer(w.readframes(w.getnframes()), np.int16)
runs, s = [], None
for i in range(0, len(a), 160):
    z = not a[i:i + 160].any()
    if z and s is None: s = i
    if not z and s is not None:
        if i - s > 1600: runs.append((round(s / 16000, 2), round(i / 16000, 2)))
        s = None
print(runs)
