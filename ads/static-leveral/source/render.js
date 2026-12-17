const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const jobs = JSON.parse(fs.readFileSync(__dirname + '/jobs.json'));
  const only = process.argv[2];
  fs.mkdirSync(__dirname + '/out', { recursive: true });
  const b = await chromium.launch();
  for (const [html, out, h] of jobs) {
    if (only && !out.includes(only)) continue;
    const p = await b.newPage({ viewport: { width: 1080, height: h }, deviceScaleFactor: 1 });
    await p.goto('file://' + html, { waitUntil: 'networkidle' });
    await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: out });
    await p.close();
    console.log(out);
  }
  await b.close();
})();
