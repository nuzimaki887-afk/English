// node thumb8.js -> thumbnail8.jpg (1280x720 YouTube thumbnail)
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1280, height: 720 } });
  const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto('file://' + __dirname + '/index8.html'); await p.evaluate(() => window.ready);
  await p.evaluate(() => { buildThumb(); document.getElementById('boilT').setAttribute('seed', 3); });
  await p.screenshot({ path: 'thumbnail8.jpg', type: 'jpeg', quality: 92 });
  console.log('errors', errs); await b.close();
})();
