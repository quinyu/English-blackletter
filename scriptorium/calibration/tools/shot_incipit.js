const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 760, height: 605 }, deviceScaleFactor: 2 });
  await p.goto('file:///home/user/english-blackletter/scriptorium/incipit.svg'); await p.screenshot({ path: '/home/user/english-blackletter/scriptorium/incipit.png' }); await b.close(); })();
