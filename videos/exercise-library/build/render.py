"""Render one exercise clip from a plan.
Usage: python3 -I build/render.py build/plans/NAME.json
Plan: {"name": "...", "group": "Chest", "clips": [{"n": "0015", "spans": [[a, b, crop?], ...]}, ...]}
crop: omitted = auto from the detector boxes in renders/ana/NNNN.json; or [cx, cy, f] in 0-1 (f = crop size / frame size).
Crops keep the source aspect ratio (portrait stays portrait) and stay steady inside a span."""
import sys, json, os, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(HERE, '..', 'renders')
files = dict(l.rstrip('\n').split('\t')[::-1] for l in open(f'{HERE}/files.tsv'))
ids = {k[19:23]: v for k, v in files.items()}
names = {k[19:23]: k for k in files}

def auto_crop(n, a, b, margin=0.09, fmin=0.62):
    # frame the core of the span (walk-in/walk-out at the ends may leave the crop)
    L = b - a; a, b = a + 0.2 * L, b - 0.15 * L
    d = json.load(open(f'{R}/ana/{n}.json')); boxes = []
    for fr in d['frames']:
        if a <= fr['t'] <= b and fr['p']:
            p = max(fr['p'], key=lambda p: (p['b'][2]-p['b'][0]) * (p['b'][3]-p['b'][1]))
            xs = [k[0] for k in p['k'] if k[2] > 0.4] + [p['b'][0], p['b'][2]]
            ys = [k[1] for k in p['k'] if k[2] > 0.4] + [p['b'][1], p['b'][3]]
            boxes.append([min(xs), min(ys), max(xs), max(ys)])
    B = np.array(boxes); x0, y0 = np.percentile(B[:, 0], 4), np.percentile(B[:, 1], 4)
    x1, y1 = np.percentile(B[:, 2], 96), np.percentile(B[:, 3], 96)
    bw, bh = x1 - x0, y1 - y0
    f = float(np.clip(max(bw, bh) * (1 + 2 * margin), fmin, 1.0))
    return [(x0 + x1) / 2, (y0 + y1) / 2, f]

if sys.argv[1] == '--crop':  # python3 build/render.py --crop NNNN a b
    print([round(v, 2) for v in auto_crop(sys.argv[2], float(sys.argv[3]), float(sys.argv[4]))]); sys.exit()
plan = json.load(open(sys.argv[1])); name = plan['name']
os.makedirs(f'{R}/out/{name}', exist_ok=True); parts = []
for c in plan['clips']:
    n = c['n']; src = f'{R}/raw/{names[n]}'
    if not os.path.exists(src):
        subprocess.run(['bash', f'{HERE}/../../../tools/drive_get.sh', ids[n], src], check=True, stdout=subprocess.DEVNULL)
    W, H = map(int, subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', src]).decode().split(',')[:2])
    OW, OH = (1920, 1080) if W >= H else (1080, 1920)
    for sp in c['spans']:
        a, b = sp[0], sp[1]; cx, cy, f = sp[2] if len(sp) > 2 else auto_crop(n, a, b)
        cw, ch = round(W * f / 2) * 2, round(H * f / 2) * 2
        x = int(np.clip(cx * W - cw / 2, 0, W - cw)); y = int(np.clip(cy * H - ch / 2, 0, H - ch))
        out = f'{R}/out/{name}/p{len(parts):02d}.mp4'
        vf = f'crop={cw}:{ch}:{x}:{y},scale={OW}:{OH}:flags=lanczos,eq=contrast=1.05:saturation=1.08:gamma=0.98,unsharp=5:5:0.4,fps=30,format=yuv420p'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(a), '-to', str(b), '-i', src, '-map', '0:v:0', '-map', '0:a:0',
                        '-vf', vf, '-af', 'aresample=48000,afade=t=in:d=0.04,afade=t=out:st=%.3f:d=0.06' % (b - a - 0.06),
                        '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-c:a', 'aac', '-b:a', '160k', out], check=True)
        parts.append(out); print(n, a, b, 'crop f=%.2f at (%.2f,%.2f)' % (f, cx, cy))
lst = f'{R}/out/{name}/list.txt'; open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
cat = f'{R}/out/{name}/cat.mp4'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', cat], check=True)
final = f'{R}/out/{name}.mp4'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', cat, '-c:v', 'copy', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '160k', final], check=True)
dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', final]))
print(name, '%.1fs' % dur, os.path.getsize(final) // 1024, 'KB')
