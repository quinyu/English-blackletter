const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 900, height: 460 }, deviceScaleFactor: 2 });
  await p.goto('file:///home/user/english-blackletter/scriptorium/specimen.svg'); await p.screenshot({ path: '/home/user/english-blackletter/scriptorium/specimen.png' }); await b.close();
})();
