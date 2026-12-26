"""Clean transformation edits: full poses (hit -> hold -> release), straight cuts snapped to the beat,
sample audio extended by looping whole bars after the drop. Run from videos/transformation-01:
  python3 -I build/make_clean.py plan     # resolves timings -> build/versions.json (for text PNGs)
  node build/make_versions_text.js
  python3 -I build/make_clean.py render   # renders/clean/<V>.mp4 (full quality) + <V>_drive.mp4 (<7.2 MB) + _silent"""
import json, subprocess, sys, os, wave, numpy as np
R = 'renders'; FPS = 30; C = json.load(open('build/clean.json')); G = json.load(open('build/beatgrid.json'))
LOOK = {"before": "eq=saturation=0.6:contrast=0.96:brightness=-0.02,colorbalance=bs=0.05:rs=-0.03",
        "after": "eq=contrast=1.08:saturation=1.12,curves=preset=medium_contrast,colorbalance=rs=0.02:bs=-0.01",
        "bw": "hue=s=0,eq=contrast=1.3:brightness=-0.05:gamma=0.92,curves=preset=strong_contrast,vignette=PI/5"}
FILL = ("split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:3,eq=brightness=-0.15[bg];"
        "[b]scale=1080:1920:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2")
CROP = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920"
def run(a): subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)
def plan(name):
    v = C[name]; g = G[v['audio']]; b = g['beat']; drop = g['drop']
    # before: last segment fills up to the drop
    used = sum(s.get('d', 0) for s in v['before']); bef = []; t = 0
    for s in v['before']:
        d = s.get('d', round(drop - used, 3)); bef.append({**s, 'd': d}); t += d
    aft = []; cur = drop
    for vid, s, e, label, *flag in v['after']:
        want = cur + (e - s); k = int(np.ceil((want - drop) / b - 1e-6)); snap = drop + k * b   # next beat: never cut a pose short
        if snap - want > 0.45: snap = snap - b if want - (snap - b) <= 0.15 else want
        if flag and snap > want: snap = want                       # hard end (e.g. camera covered right after)
        d = round(snap - cur, 3); aft.append({'vid': vid, 's': s, 'd': d, 'label': label}); cur = snap
    end = round(cur, 3); marks = {"0": 0, "drop": drop, "end": end, "b1": bef[0]['d'] if len(bef) > 1 else drop, "a1": end}
    texts = [{"t0": marks[a], "t1": marks[z], "kind": k, "text": txt} for k, txt, a, z in v['texts']]
    return {"audio": v['audio'], "bw": v.get('bw', False), "before": bef, "after": aft, "dur": end, "texts": texts}
def extend_audio(src, g, total, out):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{R}/samples/{src}.mp4", "-map", "0:a:0", "-ac", "2", "-ar", "48000",
                          "-f", "f32le", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, np.float32).reshape(-1, 2); sr = 48000; l0, l1 = (int(x * sr) for x in g['loop'])
    y = a[:l1].copy(); xf = int(0.012 * sr); ramp = np.linspace(0, 1, xf)[:, None]
    while len(y) < total * sr + sr:
        seg = a[l0:l1].copy(); y[-xf:] = y[-xf:] * (1 - ramp) + seg[:xf] * ramp; y = np.vstack([y, seg[xf:]])
    y = y[: int(total * sr)]; f = int(1.0 * sr); y[-f:] *= np.linspace(1, 0, f)[:, None]
    w = wave.open(out, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes()); w.close()
def render(name, p):
    os.makedirs(f"{R}/clean", exist_ok=True); parts = []; af = LOOK['bw'] if p['bw'] else LOOK['after']
    for i, s in enumerate(p['before'] + p['after']):
        o = f"{R}/cl_{name}_{i:02d}.mp4"; parts.append(o); n = round(s['d'] * FPS)
        enc = ["-r", str(FPS), "-frames:v", str(n), "-an", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", o]
        look = LOOK['before'] if i < len(p['before']) else af
        if 'img' in s:
            vf = f"{FILL},{look},zoompan=z='1+0.04*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s=1080x1920:fps={FPS}"
            run(["-loop", "1", "-i", f"{R}/{s['img']}", "-vf", vf, *enc])
        else:
            run(["-ss", str(s['s']), "-i", f"{R}/{s['vid']}", "-t", f"{s['d'] + 0.1}", "-map", "0:v:0", "-vf", f"fps={FPS},{CROP},{look}", *enc])
    lst = f"{R}/cl_{name}.txt"; open(lst, "w").write("".join(f"file '{os.path.basename(x)}'\n" for x in parts))
    run(["-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", f"{R}/cl_{name}.mp4"])
    ins, f, cur = ["-i", f"{R}/cl_{name}.mp4"], [], "0:v"
    for i, t in enumerate(p['texts']):
        d = t['t1'] - t['t0']; ins += ["-loop", "1", "-framerate", str(FPS), "-t", f"{d:.2f}", "-i", f"{R}/vt_{name}_{i:02d}.png"]
        f.append(f"[{i+1}:v]format=rgba,setpts=PTS-STARTPTS+{t['t0']}/TB[t{i}]")
        f.append(f"[{cur}][t{i}]overlay=0:0:eof_action=pass:enable='between(t,{t['t0']},{t['t1']})'[v{i}]"); cur = f"v{i}"
    f.append(f"[{cur}]format=yuv420p[vout]")
    wav = f"{R}/cl_{name}.wav"; extend_audio(p['audio'], G[p['audio']], p['dur'], wav)
    full, sil, drv = (f"{R}/clean/{name}{x}.mp4" for x in ("", "_silent", "_drive"))
    run([*ins, "-filter_complex", ";".join(f), "-map", "[vout]", "-t", str(p['dur']), "-c:v", "libx264", "-preset", "slow", "-crf", "19",
         "-movflags", "+faststart", sil])
    run(["-i", sil, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", full])
    kbps = int((7.0 * 8 * 1024 * 1024 / p['dur'] - 128000) / 1000)          # fits the Drive connector's ~7.5 MB per call
    run(["-i", sil, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-b:v", f"{kbps}k",
         "-maxrate", f"{int(kbps*1.3)}k", "-bufsize", f"{kbps*2}k", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", drv])
if sys.argv[1] == "plan":
    P = {n: plan(n) for n in C}; json.dump(P, open("build/clean_plan.json", "w"), indent=1, ensure_ascii=False)
    json.dump({n: {"texts": p["texts"]} for n, p in P.items()}, open("build/versions.json", "w"), indent=1, ensure_ascii=False)
    for n, p in P.items(): print(n, "dur", p['dur'], [(a['label'].split(' ·')[0], a['d']) for a in p['after']])
else:
    P = json.load(open("build/clean_plan.json"))
    for n in (sys.argv[2:] or P): render(n, P[n]); print(n, "rendered")
