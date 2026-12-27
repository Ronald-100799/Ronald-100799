"""Build one reel from a plan: cut (silences + retakes), simple hook texts, photo/molecule cutaways, follow card, coaching note.
Usage (from videos/batch-dec27): python3 -I build/compose.py build/<reel>.json [--recut]
Plan: {"name","src","wav","spans":[[s,e,"U001"],...] (edges may be {"near":t}),
       "hooks":[{"at":[lab,spec],"to":[lab,spec],"sup","hero"}], "notes":[{"at","to","line1","line2"}],
       "cutaways":[{"at","to","kind":"photo"|"mol", ...make_gfx fields}], "follow":[[lab,spec]] (spec = source time of the word 'follow')}
spec: "s+0.3" / "e-0.2" (relative to the span's own edges) or an absolute source time in seconds.
Out: renders/<name>/<name>_1080.mp4 (−14 LUFS) and <name>_720_review.mp4"""
import json, sys, subprocess, os, wave, numpy as np
P = json.load(open(sys.argv[1])); N = P['name']; R = f"renders/{N}"; os.makedirs(R, exist_ok=True)
w = wave.open(f"renders/{P['wav']}"); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
db = 20 * np.log10(np.sqrt((a[:len(a)//160*160].reshape(-1, 160) ** 2).mean(1)) + 1e-9)
def snap(t): lo, hi = int((t - 0.15) * 100), int((t + 0.05) * 100); return (lo + int(np.argmin(db[lo:hi]))) / 100
SP, T = {}, 0.0
for s, e, lab in P['spans']:                      # same edge rules as tools/cut_video.py
    s0 = s["near"] if isinstance(s, dict) else s; e0 = e["near"] if isinstance(e, dict) else e
    ss = snap(s["near"]) if isinstance(s, dict) else max(0, s - 0.08); ee = snap(e["near"]) if isinstance(e, dict) else e + 0.16
    ss, ee = round(ss, 3), round(ee, 3); SP[lab] = (s0, e0, ss, ee, T); T += round(ee - ss, 3)
DUR = T
def at(ref):
    lab, spec = ref; s0, e0, ss, ee, t0 = SP[lab]
    src = (s0 + float(spec[1:]) if spec.startswith("s") else e0 + float(spec[1:])) if isinstance(spec, str) else float(spec)
    return round(t0 + min(max(src, ss), ee) - ss, 3)
cut = f"{R}/cut.mp4"; spans_f = f"{R}/spans.json"
if "--recut" in sys.argv or not os.path.exists(cut) or open(spans_f).read() != json.dumps(P['spans']) if os.path.exists(spans_f) else True:
    open(spans_f, "w").write(json.dumps(P['spans']))
    subprocess.run(["python3", "-I", "../../tools/cut_video.py", f"renders/{P['src']}", f"renders/{P['wav']}", spans_f, cut], check=True)
G, OV = [], []                                       # graphics to render; overlays (png, t0, t1)
for i, h in enumerate(P.get('hooks', [])):
    G.append({"id": f"h{i}", "kind": "hook", **{k: v for k, v in h.items() if k not in ('at', 'to')}}); OV.append((f"g_h{i}.png", at(h['at']), at(h['to'])))
for i, h in enumerate(P.get('cutaways', [])):
    G.append({"id": f"c{i}", **{k: v for k, v in h.items() if k not in ('at', 'to')}}); OV.append((f"g_c{i}.png", at(h['at']), at(h['to'])))
for i, h in enumerate(P.get('notes', [])):
    G.append({"id": f"n{i}", "kind": "note", **{k: v for k, v in h.items() if k not in ('at', 'to')}}); OV.append((f"g_n{i}.png", at(h['at']), at(h['to'])))
json.dump(G, open(f"{R}/gfx.json", "w"), ensure_ascii=False, indent=1)
subprocess.run(["node", "build/make_gfx.js", f"{R}/gfx.json"], check=True)
FOL = [round(at(r) - 1.2, 3) for r in P.get('follow', [])]   # the card's tap is at 1.2 s
ins = ["-i", cut]; f = ["[0:v]eq=contrast=1.04:saturation=1.06:gamma=0.98[v0]"]; cur = "v0"; k = 1
for png, t0, t1 in OV:
    ins += ["-loop", "1", "-framerate", "30000/1001", "-t", f"{DUR:.2f}", "-i", f"{R}/{png}"]
    f.append(f"[{cur}][{k}:v]overlay=0:0:enable='between(t,{t0},{t1})'[v{k}]"); cur = f"v{k}"; k += 1
amix = ["[0:a]"]
for t in FOL:
    ins += ["-i", "renders/card.mov"]
    f.append(f"[{k}:v]setpts=PTS-STARTPTS+{max(t,0)}/TB[cv{k}];[{cur}][cv{k}]overlay=0:{P.get('card_y', 560)}:eof_action=pass[v{k}]"); cur = f"v{k}"
    f.append(f"[{k}:a]adelay={int(max(t,0)*1000)}|{int(max(t,0)*1000)},volume=0.8[ca{k}]"); amix.append(f"[ca{k}]"); k += 1
f.append(f"[{cur}]format=yuv420p[vout]")
f.append(f"{''.join(amix)}amix=inputs={len(amix)}:normalize=0:duration=first[aout]" if len(amix) > 1 else "[0:a]anull[aout]")
raw = f"{R}/{N}_raw.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(f), "-map", "[vout]", "-map", "[aout]", "-t", f"{DUR:.3f}",
                "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-c:a", "aac", "-b:a", "256k", raw], check=True)
fin = f"{R}/{N}_1080.mp4"
subprocess.run(["bash", "../reel-10/build/master.sh", raw, fin], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", fin, "-vf", "scale=720:1280", "-c:v", "libx264", "-crf", "26", "-maxrate", "1.6M", "-bufsize", "3.2M", "-preset", "medium",
                "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", f"{R}/{N}_720_review.mp4"], check=True)
json.dump({"dur": DUR, "overlays": OV, "follow": FOL, "spans": {k: v[4] for k, v in SP.items()}}, open(f"{R}/timeline.json", "w"), indent=1)
print(N, f"{DUR:.1f}s", "follow at", FOL)
