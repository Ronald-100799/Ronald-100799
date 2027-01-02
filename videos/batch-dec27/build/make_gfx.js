// Renders the graphics a reel plan needs into renders/<reel>/g_<id>.png (1080x1920).
// Usage: node build/make_gfx.js renders/<reel>/gfx.json   (written by build/compose.py)
// kinds: hook {sup, hero}  · note {line1, line2}  · photo {img, label}  · mol {imgs:[{src,name}], title, sub, source}
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path');
const list = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')); const outDir = path.dirname(process.argv[2]);
const f = w => 'file://' + path.resolve(`assets/fonts/poppins-latin-${w}-normal.woff2`);
const file = p => 'data:image/png;base64,' + fs.readFileSync(path.resolve(p)).toString('base64');   // file:// images don't load from setContent
const base = `@font-face{font-family:P;font-weight:600;src:url(${f(600)})}@font-face{font-family:P;font-weight:800;src:url(${f(800)})}
@font-face{font-family:P;font-weight:900;src:url(${f(900)})}
html,body{margin:0;width:1080px;height:1920px;background:transparent;font-family:P,sans-serif;overflow:hidden}`;
const T = {
 hook: g => `<style>${base}.box{position:absolute;left:50px;right:50px;top:${g.top||120}px;text-align:center}
  .sup{display:inline-block;font-weight:600;font-size:40px;color:#fff;padding:6px 20px;border-radius:12px;background:rgba(0,0,0,.45)}
  .hero{margin-top:12px;font-weight:900;font-size:${g.size||66}px;line-height:1.06;color:#FFD23F;text-shadow:0 4px 18px rgba(0,0,0,.6),0 2px 3px rgba(0,0,0,.6)}</style>
  <div class="box">${g.sup ? `<div class="sup">${g.sup}</div>` : ''}${g.hero ? `<div class="hero">${g.hero}</div>` : ''}</div>`,
 note: g => `<style>${base}.n{position:absolute;left:50%;transform:translateX(-50%);top:${g.top||1560}px;white-space:nowrap;
  background:rgba(12,12,14,.62);border:2px solid rgba(255,210,63,.75);border-radius:22px;padding:14px 30px;text-align:center}
  .a{font-weight:800;font-size:38px;color:#FFD23F;letter-spacing:.3px}.b{font-weight:600;font-size:30px;color:#fff;margin-top:4px}</style>
  <div class="n"><div class="a">${g.line1}</div><div class="b">${g.line2}</div></div>`,
 photo: g => `<style>${base}body{background:#0d0f13}.bg{position:absolute;inset:-60px;background:url(${file(g.img)}) center/cover;filter:blur(40px) brightness(.45)}
  .card{position:absolute;left:50%;top:${g.top||'50%'};transform:translate(-50%,-50%);width:${g.w||940}px;border-radius:28px;overflow:hidden;box-shadow:0 24px 60px rgba(0,0,0,.55)}
  .card img{display:block;width:100%}.lab{position:absolute;left:0;right:0;top:${g.labTop||150}px;text-align:center;font-weight:800;font-size:52px;color:#fff;text-shadow:0 3px 12px rgba(0,0,0,.6)}
  .lab span{color:#FFD23F}</style><div class="bg"></div><div class="card"><img src="${file(g.img)}"></div>${g.label ? `<div class="lab">${g.label}</div>` : ''}`,
 mol: g => `<style>${base}body{background:radial-gradient(ellipse at 50% 40%,#1c2030 0%,#0b0c10 75%)}
  .t{position:absolute;left:0;right:0;top:150px;text-align:center;font-weight:900;font-size:72px;color:#FFD23F}
  .s{position:absolute;left:0;right:0;top:250px;text-align:center;font-weight:600;font-size:36px;color:#fff;opacity:.9}
  .w{position:absolute;left:40px;right:40px;top:340px;bottom:190px;display:flex;flex-direction:${g.dir||'column'};align-items:center;justify-content:center;gap:24px}
  .m{display:flex;flex-direction:column;align-items:center}.m img{${g.imgCss||'width:700px'}}.m b{font-weight:800;font-size:38px;color:#fff;margin-top:-10px}
  .src{position:absolute;left:0;right:0;bottom:90px;text-align:center;font-weight:600;font-size:24px;color:#aab}</style>
  <div class="t">${g.title}</div>${g.sub ? `<div class="s">${g.sub}</div>` : ''}
  <div class="w">${g.imgs.map(i => `<div class="m"><img src="${file(i.src)}">${i.name ? `<b>${i.name}</b>` : ''}</div>`).join('')}</div>
  ${g.source ? `<div class="src">${g.source}</div>` : ''}`};
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  for (const g of list) {
    await p.setContent(T[g.kind](g), { waitUntil: 'load' }); await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: `${outDir}/g_${g.id}.png`, omitBackground: g.kind === 'hook' || g.kind === 'note' });
  }
  await b.close();
})();
