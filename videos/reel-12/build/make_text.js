// Renders each line in build/hooks.json as a transparent 1080x1920 PNG (renders/txt_NN.png).
// Style: plum support plate + butter-yellow hero plate (complements the lilac hoodie / cream wall).
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const hooks = JSON.parse(fs.readFileSync('build/hooks.json', 'utf8'));
const font = w => 'file://' + path.resolve(`assets/fonts/poppins-latin-${w}-normal.woff2`);
const css = `
@font-face{font-family:P;font-weight:600;src:url(${font(600)})}
@font-face{font-family:P;font-weight:800;src:url(${font(800)})}
@font-face{font-family:P;font-weight:900;src:url(${font(900)})}
html,body{margin:0;width:1080px;height:1920px;background:transparent}
.box{position:absolute;left:50px;right:50px;top:175px;text-align:center;font-family:P,sans-serif}
.sup{display:inline-block;font-weight:800;font-size:46px;color:#fff;background:#2A0F3D;padding:8px 24px 10px;
 border-radius:14px;transform:rotate(-1.5deg);box-shadow:0 8px 24px rgba(42,15,61,.35)}
.hero{display:inline-block;margin-top:-4px;font-weight:900;font-size:80px;line-height:1.08;color:#2A0F3D;
 background:#FFE45C;padding:6px 28px 12px;border-radius:18px;box-shadow:0 10px 30px rgba(42,15,61,.35)}
.big .sup{font-size:54px}.big .hero{font-size:104px;padding:8px 34px 16px}
.emoji{background:none;box-shadow:none;font-size:90px}`;
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  for (const [i, h] of hooks.entries()) {
    const emo = /^\p{Extended_Pictographic}+$/u.test(h.hero) ? ' emoji' : '';
    await p.setContent(`<style>${css}</style><div class="box${h.big ? " big" : ""}"><div class="sup">${h.sup}</div><br><div class="hero${emo}">${h.hero}</div></div>`);
    await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: `renders/txt_${String(i).padStart(2, '0')}.png`, omitBackground: true });
  }
  await b.close();
})();
