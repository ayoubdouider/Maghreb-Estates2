// Render each SVG to PNG at 1x (1080x1350) and 2x (2160x2700) with headless Chromium.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

(async () => {
  const dir = process.argv[2];
  const scales = (process.argv[3] || '1,2').split(',').map(Number);
  const files = fs.readdirSync(dir).filter(f => f.endsWith('.svg')).sort();
  const browser = await chromium.launch();
  for (const scale of scales) {
    const ctx = await browser.newContext({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: scale });
    const page = await ctx.newPage();
    for (const f of files) {
      await page.goto('file://' + path.join(dir, f));
      await page.evaluate(() => document.fonts.ready);
      await page.waitForTimeout(150);
      const out = path.join(dir, f.replace('.svg', scale === 1 ? '.png' : `@${scale}x.png`));
      await page.screenshot({ path: out, clip: { x: 0, y: 0, width: 1080, height: 1350 } });
      console.log(out);
    }
    await ctx.close();
  }
  await browser.close();
})();
