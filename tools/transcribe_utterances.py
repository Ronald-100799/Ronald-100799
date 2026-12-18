"""Transcribe each utterance on its own (Whisper drifts into nonsense on long files full of retakes).
Usage: python3 -I tools/transcribe_utterances.py IN16k.wav UTT.json OUT.json [--model large-v3-turbo|large-v3] [--ids 3,7,12] [--translate] [--lang ta]
Turbo is ~3x faster; use large-v3 (+ --translate) to confirm the takes you plan to keep.
Needs: pip install faster-whisper (models download from Hugging Face). Pass audio as numpy, never a path (PyAV bug)."""
import wave, json, sys, argparse, numpy as np
from faster_whisper import WhisperModel
ap = argparse.ArgumentParser(); ap.add_argument("wav"); ap.add_argument("utt"); ap.add_argument("out")
ap.add_argument("--model", default="large-v3-turbo"); ap.add_argument("--ids", default=""); ap.add_argument("--translate", action="store_true"); ap.add_argument("--lang", default="ta")
A = ap.parse_args()
w = wave.open(A.wav); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768; SR = 16000
U = json.load(open(A.utt)); ids = [int(x) for x in A.ids.split(",")] if A.ids else range(len(U))
m = WhisperModel(A.model, compute_type="int8", cpu_threads=4)
out = []
for i in ids:
    s, e = U[i]
    seg = np.concatenate([np.zeros(SR // 4, np.float32), a[max(0, int((s - 0.08) * SR)):int((e + 0.08) * SR)], np.zeros(SR // 4, np.float32)])
    ss = list(m.transcribe(seg, language=A.lang, beam_size=5, condition_on_previous_text=False, temperature=0, word_timestamps=True)[0])
    r = {"i": i, "s": s, "e": e, "text": " ".join(x.text.strip() for x in ss),
         "words": [[x.word.strip(), round(x.start - 0.33 + s, 2), round(x.end - 0.33 + s, 2)] for q in ss for x in q.words]}
    if A.translate:
        r["en"] = " ".join(x.text.strip() for x in m.transcribe(seg, language=A.lang, task="translate", beam_size=5, condition_on_previous_text=False, temperature=0)[0])
    out.append(r)
    print(f"U{i:03d} {s:7.2f}-{e:7.2f} ({e - s:4.1f}s) {r['text'][:300]}" + (f"\n      EN: {r['en'][:300]}" if A.translate else ""), flush=True)
    json.dump(out, open(A.out, "w"), ensure_ascii=False, indent=1)
print("DONE", flush=True)
