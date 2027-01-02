// Caption/date PNGs for every version in build/versions.json -> renders/vt_<version>_NN.png
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path');
const V = JSON.parse(fs.readFileSync('build/versions.json', 'utf8'));
const font = w => 'file://' + path.resolve(`assets/fonts/poppins-latin-${w}-normal.woff2`);
const css = `@font-face{font-family:P;font-weight:600;src:url(${font(600)})}@font-face{font-family:P;font-weight:800;src:url(${font(800)})}
html,body{margin:0;width:1080px;height:1920px;background:transparent}
.cap{position:absolute;left:60px;right:60px;top:300px;text-align:center;font-family:P,sans-serif;font-weight:600;font-size:46px;color:#fff;
 text-shadow:0 2px 6px rgba(0,0,0,.85),0 0 2px #000}
.date{position:absolute;left:0;right:0;top:390px;text-align:center;font-family:P,sans-serif;font-weight:800;font-size:58px;color:#FFD400;
 text-shadow:0 3px 8px rgba(0,0,0,.85),0 0 2px #000}`;
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  for (const [name, v] of Object.entries(V)) for (const [i, t] of v.texts.entries()) {
    await p.setContent(`<style>${css}</style><div class="${t.kind}">${t.text}</div>`); await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: `renders/vt_${name}_${String(i).padStart(2, '0')}.png`, omitBackground: true }); }
  await b.close(); })();
