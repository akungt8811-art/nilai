// Merekam animasi frame demi frame (30 fps) memakai Playwright.
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 360, height: 640 }, deviceScaleFactor: 2 });
  await p.goto('file://' + process.cwd() + '/index.html');
  await p.addStyleTag({ content: 'html,body{margin:0}#c{display:none}#st{max-height:none;width:360px;height:640px;border-radius:0}' });
  const shots = await p.evaluate(() => S.map(s => ({ d: s.d, txt: s.txt })));
  fs.writeFileSync('shots.json', JSON.stringify(shots));
  const total = shots.reduce((a, s) => a + s.d, 0), FPS = 30, n = Math.floor(total * FPS);
  fs.mkdirSync('frames', { recursive: true });
  const st = p.locator('#st');
  for (let i = 0; i < n; i++) {
    await p.evaluate(t => window.renderAt(t), i / FPS);
    await st.screenshot({ path: `frames/f${String(i).padStart(5, '0')}.jpg`, type: 'jpeg', quality: 92 });
    if (i % 300 === 0) console.log('frame', i, '/', n);
  }
  await b.close();
})();
