"""Anniversary intro + end card generator.

Usage: python3 -I build/make.py MODE W H [FRAMES]   (MODE = intro | card) -> writes index.html
  intro: 9.1 s, three fades timed to the song's opening piano phrases (vocals start ~9.2 s)
  card:  "Blessed 1st year…" shown at once (no fade-in); FRAMES sets its length at 30 fps (default 45 = 1.5 s);
         with FRAMES given it fades out over its last 0.8 s (100 frames = 0:56:20 → 1:00:00)
"""
import sys, random

mode, W, H = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
FRAMES = int(sys.argv[4]) if len(sys.argv) > 4 else None
DUR = 9.1 if mode == "intro" else (round(FRAMES / 30, 4) if FRAMES else 1.5)
rnd = random.Random(7)  # seeded: identical particles every render

# slow gold dust: a few soft specks drifting upward across the whole clip
specks = []
for i in range(26):
    x, y = rnd.uniform(0.04, 0.96) * W, rnd.uniform(0.05, 0.98) * H
    s = rnd.uniform(3, 7)
    o = rnd.uniform(0.18, 0.5)
    drift = rnd.uniform(40, 110) * DUR / 9.1
    specks.append((i, x, y, s, o, drift, rnd.uniform(-20, 20)))
dust_html = "".join(
    f'<i class="dust" id="d{i}" style="left:{x:.0f}px;top:{y:.0f}px;width:{s:.1f}px;height:{s:.1f}px;opacity:{o:.2f}"></i>'
    for i, x, y, s, o, _, _ in specks)
dust_js = "\n".join(
    f'      tl.fromTo("#d{i}", {{ y: 0, x: 0 }}, {{ y: -{d:.0f}, x: {dx:.0f}, duration: {DUR}, ease: "none" }}, 0);'
    for i, _, _, _, _, d, dx in specks)

ORN = ('<svg class="orn" viewBox="0 0 240 20"><path d="M0 10 L100 10" /><path d="M140 10 L240 10" />'
       '<path class="dia" d="M120 3 L127 10 L120 17 L113 10 Z" /></svg>')

if mode == "intro":
    body = f"""
      <div class="blk" id="v1">
        <div class="verse">“A cord of three strands<br />is not quickly broken.”</div>
        {ORN}
        <div class="ref">ECCLESIASTES 4:12</div>
      </div>
      <div class="blk" id="v2">
        <div class="verse">“I have found the one<br />whom my soul loves.”</div>
        {ORN}
        <div class="ref">SONG OF SOLOMON 3:4</div>
      </div>
      <div class="blk" id="m">
        <div class="msg" id="m1">Thanks for sticking through<br />my imperfections, <span class="sc">love</span>.</div>
        <div class="msg" id="m2">Let us grow closer<br />in His divine presence.</div>
      </div>"""
    soft_in = 'opacity: 1, y: 0, filter: "blur(0px)", duration: {d}, ease: "sine.out"'
    js = f"""
      // breathe the candle glow very gently
      tl.fromTo("#glow", {{ opacity: 0 }}, {{ opacity: 1, duration: 1.4, ease: "sine.inOut" }}, 0);
      tl.to("#glow", {{ scale: 1.06, duration: {DUR - 1.4}, ease: "sine.inOut" }}, 1.4);
      function fadeIn(sel, t, d = 0.9) {{ tl.fromTo(sel, {{ opacity: 0, y: 14, filter: "blur(6px)" }}, {{ {soft_in.format(d="d")} }}, t); }}
      function fadeOut(sel, t, d = 0.5) {{ tl.to(sel, {{ opacity: 0, filter: "blur(4px)", duration: d, ease: "sine.in" }}, t); }}
      // verse 1 on the first piano phrase (0.9 s)
      fadeIn("#v1 .verse", 0.85); fadeIn("#v1 .orn", 1.25, 0.8); fadeIn("#v1 .ref", 1.45, 0.8);
      fadeOut("#v1", 2.75);
      // verse 2 on the next phrase (3.4 s)
      fadeIn("#v2 .verse", 3.35); fadeIn("#v2 .orn", 3.75, 0.8); fadeIn("#v2 .ref", 3.95, 0.8);
      fadeOut("#v2", 5.2);
      // the message on 5.8 s, second line a breath later; gone just before the vocals (~9.2 s)
      fadeIn("#m1", 5.75, 1.0); fadeIn("#m2", 6.75, 1.0);
      fadeOut("#m", 8.55, 0.55);
      tl.to("#glow", {{ opacity: 0.55, duration: 0.55, ease: "sine.in" }}, 8.55);"""
else:
    body = f"""
      <div class="blk" id="c" style="opacity:1">
        <div class="script">Blessed</div>
        <div class="first">1<sup>st</sup> year of</div>
        {ORN}
        <div class="vow">“till death do us part”</div>
      </div>"""
    js = """
      tl.set("#glow", { opacity: 1 }, 0);
      tl.to("#glow", { scale: 1.03, duration: DUR_, ease: "sine.inOut" }, 0);"""
    js = js.replace("DUR_", str(DUR))
    if FRAMES:  # appear at once, fade out to black so the last frame is fully dark
        js += f"""
      tl.to(["#c", "#glow", "#dust"], {{ opacity: 0, duration: 0.8, ease: "sine.in" }}, {DUR - 0.8:.4f});"""

html = f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <title>Anniversary {mode}</title>
    <script src="assets/gsap.min.js"></script>
    <style>
      @font-face {{ font-family: "Cormorant"; font-weight: 400; font-style: italic; src: url("assets/fonts/cormorant-garamond-latin-400-italic.woff2") format("woff2"); }}
      @font-face {{ font-family: "Cormorant"; font-weight: 500; font-style: italic; src: url("assets/fonts/cormorant-garamond-latin-500-italic.woff2") format("woff2"); }}
      @font-face {{ font-family: "Cormorant"; font-weight: 500; src: url("assets/fonts/cormorant-garamond-latin-500-normal.woff2") format("woff2"); }}
      @font-face {{ font-family: "Cormorant"; font-weight: 600; src: url("assets/fonts/cormorant-garamond-latin-600-normal.woff2") format("woff2"); }}
      @font-face {{ font-family: "GreatVibes"; font-weight: 400; src: url("assets/fonts/great-vibes-latin-400-normal.woff2") format("woff2"); }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: #0d0907; }}
      #root {{ position: relative; width: {W}px; height: {H}px; overflow: hidden; background: #0d0907; }}
      #glow {{ position: absolute; inset: -10%; opacity: 0;
              background: radial-gradient(ellipse 55% 45% at 50% 48%, rgba(214,160,92,0.28), rgba(140,82,40,0.10) 45%, rgba(13,9,7,0) 75%); }}
      #vig {{ position: absolute; inset: 0; background: radial-gradient(ellipse 80% 75% at 50% 50%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.65) 100%); }}
      .dust {{ position: absolute; border-radius: 50%; background: radial-gradient(circle, rgba(255,224,170,1), rgba(255,200,120,0) 70%); }}
      .blk {{ position: absolute; left: 0; right: 0; top: 0; bottom: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; }}
      .verse, .msg {{ font-family: "Cormorant", Georgia, serif; font-style: italic; font-weight: 500; color: #F6EBDD; letter-spacing: 0.01em;
                     text-shadow: 0 2px 24px rgba(214,160,92,0.25); opacity: 0; }}
      .verse {{ font-size: 78px; line-height: 1.18; }}
      .msg {{ font-size: 66px; line-height: 1.22; }}
      #m2 {{ margin-top: 34px; color: #E9C99A; }}
      .sc {{ color: #E9C99A; }}
      .orn {{ width: 240px; height: 20px; margin: 34px 0 26px; opacity: 0; overflow: visible; }}
      .orn path {{ fill: none; stroke: #C9A26B; stroke-width: 1.6; }}
      .orn .dia {{ fill: #C9A26B; stroke: none; }}
      .ref {{ font-family: "Cormorant", Georgia, serif; font-weight: 600; font-size: 30px; letter-spacing: 0.42em; color: #C9A26B; padding-left: 0.42em; opacity: 0; }}
      .script {{ font-family: "GreatVibes", cursive; font-size: 150px; line-height: 1; color: #E9C99A; text-shadow: 0 2px 30px rgba(214,160,92,0.35); }}
      .first {{ font-family: "Cormorant", Georgia, serif; font-weight: 500; font-size: 64px; letter-spacing: 0.08em; color: #F6EBDD; margin-top: 10px; }}
      .first {{ font-variant-numeric: lining-nums; font-feature-settings: "lnum" 1; }}
      .first sup {{ font-size: 0.55em; }}
      .vow {{ font-family: "Cormorant", Georgia, serif; font-style: italic; font-weight: 500; font-size: 70px; color: #F6EBDD; }}
      #c .orn {{ opacity: 1; margin: 26px 0 22px; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="{W}" data-height="{H}" data-fps="30">
      <div id="glow"></div>
      <div id="dust">{dust_html}</div>
      <div id="vig"></div>{body}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
{dust_js}{js}
      tl.set({{}}, {{}}, {DUR});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
open("index.html", "w").write(html)
print(f"{mode} {W}x{H} {DUR}s")
