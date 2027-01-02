// Text plates for the transformation reel -> renders/tx_NN.png (transparent 1080x1920)
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path');
const E = JSON.parse(fs.readFileSync('build/edit.json', 'utf8'));
const font = w => 'file://' + path.resolve(`assets/fonts/poppins-latin-${w}-normal.woff2`);
const css = `@font-face{font-family:P;font-weight:800;src:url(${font(800)})}@font-face{font-family:P;font-weight:900;src:url(${font(900)})}
html,body{margin:0;width:1080px;height:1920px;background:transparent}
.box{position:absolute;left:40px;right:40px;top:230px;text-align:center;font-family:P,sans-serif}
.hook{display:inline-block;font-weight:900;font-size:86px;color:#111;background:#fff;padding:10px 34px 16px;border-radius:20px;box-shadow:0 12px 40px rgba(0,0,0,.45)}
.chip{display:inline-block;font-weight:900;font-size:64px;letter-spacing:4px;color:#fff;background:#E3242B;padding:8px 30px 12px;border-radius:14px;box-shadow:0 10px 30px rgba(0,0,0,.45)}`;
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  for (const [i, t] of E.texts.entries()) {
    await p.setContent(`<style>${css}</style><div class="box"><div class="${t.kind}">${t.text}</div></div>`);
    await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: `renders/tx_${String(i).padStart(2, '0')}.png`, omitBackground: true }); }
  await b.close(); })();
