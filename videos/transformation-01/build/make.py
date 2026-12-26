"""Builds the transformation reel. Run from videos/transformation-01: python3 -I build/make.py"""
import json, subprocess, os
E = json.load(open('build/edit.json')); R = 'renders'; FPS = E['fps']
LOOK = {"before": "eq=saturation=0.55:contrast=0.96:brightness=-0.02,colorbalance=bs=0.05:rs=-0.03",
        "after": "eq=contrast=1.10:saturation=1.18:brightness=0.0,curves=preset=medium_contrast,colorbalance=rs=0.03:bs=-0.02,vignette=PI/6"}
FILL = ("split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:3,eq=brightness=-0.15[bg];"
        "[b]scale=1080:1920:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2")
def run(a): subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)
parts = []
for i, s in enumerate(E['segments']):
    o = f"{R}/seg{i:02d}.mp4"; parts.append(o); d = s['d']; n = round(d * FPS)
    enc = ["-r", str(FPS), "-frames:v", str(n), "-an", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", o]
    if s.get('black'):
        run(["-f", "lavfi", "-i", f"color=black:s=1080x1920:r={FPS}", *enc]); continue
    look = LOOK[s['look']]
    if 'img' in s:   # photo: blurred fill + slow push-in
        vf = f"{FILL},{look},zoompan=z='1+0.04*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s=1080x1920:fps={FPS}"
        run(["-loop", "1", "-i", f"{R}/{s['img']}", "-vf", vf, *enc])
    else:
        vf = f"fps={FPS},scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,{look}"
        if s.get('flash'): vf += ",fade=t=in:st=0:d=0.25:color=white"
        run(["-ss", str(s['s']), "-i", f"{R}/{s['vid']}", "-t", f"{d}", "-map", "0:v:0", "-vf", vf, *enc])
open(f"{R}/parts.txt", "w").write("".join(f"file '{os.path.basename(p)}'\n" for p in parts))
run(["-f", "concat", "-safe", "0", "-i", f"{R}/parts.txt", "-c", "copy", f"{R}/video.mp4"])
total = sum(s['d'] for s in E['segments'])
subprocess.run(["python3", "-I", "../../tools/hype_bed.py", f"{R}/bed.wav", f"{total:.2f}", str(E['drop']), "120"], check=True)
ins, f, cur = ["-i", f"{R}/video.mp4"], [], "0:v"
for i, t in enumerate(E['texts']):
    d = t['t1'] - t['t0']; ins += ["-loop", "1", "-framerate", str(FPS), "-t", f"{d:.2f}", "-i", f"{R}/tx_{i:02d}.png"]
    fin = "" if t['t0'] == 0 else "fade=t=in:st=0:d=0.12:alpha=1,"
    f.append(f"[{i+1}:v]format=rgba,{fin}fade=t=out:st={d-0.12:.2f}:d=0.12:alpha=1,setpts=PTS-STARTPTS+{t['t0']}/TB[t{i}]")
    f.append(f"[{cur}][t{i}]overlay=0:0:eof_action=pass:enable='between(t,{t['t0']},{t['t1']})'[v{i}]"); cur = f"v{i}"
k = len(E['texts']) + 1; ins += ["-i", f"{R}/bed.wav"]
f.append(f"[{cur}]format=yuv420p[vout]")
run([*ins, "-filter_complex", ";".join(f), "-map", "[vout]", "-map", f"{k}:a", "-c:v", "libx264", "-crf", "17",
     "-c:a", "pcm_s16le", "-shortest", f"{R}/raw.mov"])
run(["-i", f"{R}/video.mp4", *ins[2:-2], "-filter_complex", ";".join(f), "-map", "[vout]", "-c:v", "libx264", "-crf", "17",
     f"{R}/transformation-no-music.mp4"])
