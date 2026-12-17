"""Voice-over retake cleanup: keep chosen utterances and join them with their own room tone.
Usage: python3 -I tools/cut_audio.py ORIG.wav UTT.json KEEP.json OUT.wav
ORIG.wav: full-quality extract (ffmpeg -i in.m4a -c:a pcm_s24le ORIG.wav); UTT.json from split_utterances.py.
KEEP.json: [3, 7, [12, null, 183.26], ...]  — an index, or [index, new_start|null, new_end|null] to trim inside an utterance.
Joins: 0.06 s before / 0.14 s after each take, 8 ms fades. Then: ffmpeg -i OUT.wav -c:a aac -b:a 192k OUT.m4a"""
import json, sys, wave, numpy as np
src, utt, keep, out = sys.argv[1:5]
U = json.load(open(utt)); K = json.load(open(keep))
w = wave.open(src); SR, n, sw, ch = w.getframerate(), w.getnframes(), w.getsampwidth(), w.getnchannels()
raw = np.frombuffer(w.readframes(n), np.uint8).reshape(-1, ch, sw)[:, 0, :]
if sw == 3:
    x = (raw[:, 0].astype(np.int32) | (raw[:, 1].astype(np.int32) << 8) | (raw[:, 2].astype(np.int8).astype(np.int32) << 16)).astype(np.float32) / 8388608
else:
    x = raw.copy().view(np.int16).reshape(-1).astype(np.float32) / 32768
PRE, POST, F = 0.06, 0.14, int(0.008 * SR)
parts, t = [], 0.0
for k in K:
    i, s0, e0 = (k, None, None) if isinstance(k, int) else (k + [None, None])[:3]
    s, e = U[i]; s = s0 if s0 is not None else s - PRE; e = e0 if e0 is not None else e + POST
    seg = x[max(0, int(s * SR)):min(len(x), int(e * SR))].copy(); r = np.linspace(0, 1, F); seg[:F] *= r; seg[-F:] *= r[::-1]
    parts.append(seg); print(f"U{i:03d} src {s:7.2f}-{e:7.2f} -> out {t:6.2f}-{t + len(seg) / SR:6.2f}"); t += len(seg) / SR
y = np.concatenate(parts)
with wave.open(out, "w") as o:
    o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
print(f"total {t:.2f}s (from {n / SR:.2f}s)")
