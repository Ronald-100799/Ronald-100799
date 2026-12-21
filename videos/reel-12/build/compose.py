"""Grade + hook plates over Ron's footage. Usage (from videos/reel-12): python3 -I build/compose.py renders/in.mp4 renders/raw.mov"""
import json, subprocess, sys
src, out = sys.argv[1], sys.argv[2]
H = json.load(open('build/hooks.json'))
G = "eq=contrast=1.08:saturation=1.10:brightness=-0.01:gamma=0.98,curves=preset=medium_contrast,colorbalance=rs=0.02:bs=-0.01,vignette=PI/6"
ins, f, cur = ["-i", src], [f"[0:v]{G}[v0]"], "v0"
for i, h in enumerate(H):
    n, d, t0 = i + 1, h['t1'] - h['t0'], h['t0']
    ins += ["-loop", "1", "-framerate", "30", "-t", f"{d:.3f}", "-i", f"renders/txt_{i:02d}.png"]
    fin = "" if t0 == 0 else "fade=t=in:st=0:d=0.15:alpha=1,"
    f.append(f"[{n}:v]format=rgba,{fin}fade=t=out:st={d-0.15:.3f}:d=0.15:alpha=1,setpts=PTS-STARTPTS+{t0}/TB[t{n}]")
    y = "0" if t0 == 0 else f"'-36*max(0,1-(t-{t0})/0.18)'"   # quick drop-in, settles in 0.18 s
    f.append(f"[{cur}][t{n}]overlay=0:{y}:eof_action=pass:enable='between(t,{t0},{h['t1']})'[v{n}]"); cur = f"v{n}"
f.append(f"[{cur}]format=yuv420p[vout]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(f), "-map", "[vout]", "-map", "0:a:0",
                "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-c:a", "pcm_s24le", out], check=True)
