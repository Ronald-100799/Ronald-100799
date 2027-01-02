// Renders each hook line in build/hooks.json to a transparent 1080x1920 PNG (renders/txt_NN.png).
// Usage: node build/make_text.js   (run from videos/reel-11)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const hooks = JSON.parse(fs.readFileSync('build/hooks.json', 'utf8'));
const font = w => 'file://' + path.resolve(`assets/fonts/poppins-latin-${w}-normal.woff2`);
const css = `
@font-face{font-family:P;font-weight:600;src:url(${font(600)})}
@font-face{font-family:P;font-weight:800;src:url(${font(800)})}
@font-face{font-family:P;font-weight:900;src:url(${font(900)})}
html,body{margin:0;width:1080px;height:1920px;background:transparent}
.box{position:absolute;left:60px;right:60px;top:200px;text-align:center;font-family:P,sans-serif}
.sup{display:inline-block;font-weight:600;font-size:46px;color:#fff;padding:6px 22px;border-radius:14px;
 background:rgba(0,0,0,.42);letter-spacing:.2px}
.hero{margin-top:14px;font-weight:900;font-size:78px;line-height:1.05;color:#FFD23F;
 text-shadow:0 4px 18px rgba(0,0,0,.55),0 2px 3px rgba(0,0,0,.6)}`;
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  for (const [i, h] of hooks.entries()) {
    await p.setContent(`<style>${css}</style><div class="box"><div class="sup">${h.sup}</div><div class="hero">${h.hero}</div></div>`);
    await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: `renders/txt_${String(i).padStart(2, '0')}.png`, omitBackground: true });
  }
  await b.close();
})();
