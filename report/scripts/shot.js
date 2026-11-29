// Usage: node shot.js <url> <out.png> [width] [height] [fullPage]
// Optional env ROWS=N: crop the page just below the N-th data row of the first table.
const { chromium } = require('playwright');
(async () => {
  const [url, out, w = '1500', h = '900', full = 'false'] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: 2 });
  await p.goto(url, { waitUntil: 'networkidle', timeout: 60000 }).catch(() => {});
  await p.waitForTimeout(2500);
  if (process.env.ROWS) {
    const box = await (await p.$(`table tr:nth-child(${+process.env.ROWS + 1})`)).boundingBox();
    await p.screenshot({ path: out, fullPage: true, clip: { x: 0, y: 0, width: +w, height: Math.ceil(box.y + box.height + 16) } });
  } else {
    await p.screenshot({ path: out, fullPage: full === 'true' });
  }
  await b.close();
})();
