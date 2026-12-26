"""Builds each version in build/versions.json with the sample reel's own audio.
Run from videos/transformation-01: python3 -I build/make_versions.py [NAME ...]
Outputs renders/out/<NAME>.mp4 (with the sample audio) and <NAME>_silent.mp4 (for adding the sound in Instagram)."""
import json, subprocess, os, sys
V = json.load(open('build/versions.json')); R = 'renders'; FPS = 30; os.makedirs(f'{R}/out', exist_ok=True)
LOOK = {"before": "eq=saturation=0.6:contrast=0.96:brightness=-0.02,colorbalance=bs=0.05:rs=-0.03",
        "after": "eq=contrast=1.10:saturation=1.18,curves=preset=medium_contrast,colorbalance=rs=0.03:bs=-0.02,vignette=PI/6",
        "bw": "hue=s=0,eq=contrast=1.35:brightness=-0.06:gamma=0.9,curves=preset=strong_contrast,vignette=PI/4,noise=alls=8:allf=t"}
FILL = ("split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:3,eq=brightness=-0.15[bg];"
        "[b]scale=1080:1920:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2")
CROP = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920"
def run(a): subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)
for name in (sys.argv[1:] or V):
    v = V[name]; parts = []
    for i, s in enumerate(v['segments']):
        o = f"{R}/vs_{name}_{i:02d}.mp4"; parts.append(o); d = s['d']; n = round(d * FPS)
        enc = ["-r", str(FPS), "-frames:v", str(n), "-an", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", o]
        if s.get('black'): run(["-f", "lavfi", "-i", f"color=black:s=1080x1920:r={FPS}", *enc]); continue
        if 'flicker' in s:   # black / white / after-frame strobe on the drop (as in sample 1)
            f = s['flicker']
            vf = (f"fps={FPS},{CROP},{LOOK['after']},"
                  "drawbox=c=black:t=fill:enable='eq(mod(n\\,4)\\,0)',drawbox=c=white:t=fill:enable='eq(mod(n\\,4)\\,2)'")
            run(["-ss", str(f['s']), "-i", f"{R}/{f['vid']}", "-map", "0:v:0", "-vf", vf, *enc]); continue
        look = LOOK[s['look']]
        if 'img' in s:
            vf = f"{FILL},{look},zoompan=z='1+0.05*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s=1080x1920:fps={FPS}"
            run(["-loop", "1", "-i", f"{R}/{s['img']}", "-vf", vf, *enc]); continue
        k = "max(0\\,1-t/0.3)"
        FXF = {"flash": f"{CROP},fade=t=in:st=0:d=0.18:color=white",
               "punch": f"{CROP},zoompan=z='1+0.25*max(0\\,1-on/9)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps={FPS}",
               "shake": f"scale=1166:2074,crop=1080:1920:x='43+34*sin(t*95)*{k}':y='77+26*cos(t*71)*{k}'",
               "glitch": f"{CROP},rgbashift=rh=26:bh=-26:enable='lt(t\\,0.16)',fade=t=in:st=0:d=0.08:color=white",
               "fadeblack": f"{CROP},fade=t=in:st=0:d=0.3", "cut": CROP}
        base = f"fps={FPS},scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920"
        vf = f"{base},{FXF.get(s.get('fx', 'cut'), CROP)},{look}"
        run(["-ss", str(s['s']), "-i", f"{R}/{s['vid']}", "-t", f"{d + 0.1}", "-map", "0:v:0", "-vf", vf, *enc])
    lst = f"{R}/vs_{name}.txt"; open(lst, "w").write("".join(f"file '{os.path.basename(p)}'\n" for p in parts))
    run(["-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", f"{R}/vs_{name}.mp4"])
    ins, f, cur = ["-i", f"{R}/vs_{name}.mp4"], [], "0:v"
    for i, t in enumerate(v['texts']):
        d = t['t1'] - t['t0']; ins += ["-loop", "1", "-framerate", str(FPS), "-t", f"{d:.2f}", "-i", f"{R}/vt_{name}_{i:02d}.png"]
        f.append(f"[{i+1}:v]format=rgba,setpts=PTS-STARTPTS+{t['t0']}/TB[t{i}]")
        f.append(f"[{cur}][t{i}]overlay=0:0:eof_action=pass:enable='between(t,{t['t0']},{t['t1']})'[v{i}]"); cur = f"v{i}"
    f.append(f"[{cur}]format=yuv420p[vout]")
    enc = ["-c:v", "libx264", "-preset", "medium", "-crf", "22", "-maxrate", "6M", "-bufsize", "12M", "-movflags", "+faststart"]
    run([*ins, "-filter_complex", ";".join(f), "-map", "[vout]", "-t", str(v['dur']), *enc, f"{R}/out/{name}_silent.mp4"])
    run(["-i", f"{R}/out/{name}_silent.mp4", "-i", f"{R}/{v['audio']}", "-map", "0:v", "-map", "1:a:0", "-c:v", "copy",
         "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", f"{R}/out/{name}.mp4"])
    print(name, "done")
