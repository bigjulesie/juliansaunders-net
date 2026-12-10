// Renders the social sharing image for a creator page: node og.js kybernaut
// Writes public/creators/<slug>/og.png (1200x630). Uses the portrait when the config has one.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const slug = process.argv[2] || 'kybernaut';
const root = __dirname;
const c = JSON.parse(fs.readFileSync(path.join(root, 'creators', slug + '.json'), 'utf8'));
const site = JSON.parse(fs.readFileSync(path.join(root, 'creators', 'shared.json'), 'utf8')).site.replace(/^https?:\/\//, '');
const esc = s => String(s).replace(/[&<>"]/g, ch => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[ch]));
const wordmark = fs.readFileSync(path.join(root, 'public/brand/wordmark-jules-ink.svg'), 'utf8');
const p = (c.intro.portrait || {}).src;
const portrait = p ? `<img class="p" src="data:image/${path.extname(p).slice(1).replace('jpg', 'jpeg')};base64,${fs.readFileSync(path.join(root, 'public', p)).toString('base64')}">` : '';

const html = `<!doctype html><html><head>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Geist:wght@400..800&family=Geist+Mono:wght@500&display=swap">
<style>
*{box-sizing:border-box}html,body{margin:0;width:1200px;height:630px;overflow:hidden}
body{background:#fff;font-family:Geist,sans-serif;color:#1d1d1f;-webkit-font-smoothing:antialiased;display:flex}
.t{flex:1;padding:64px 72px;display:flex;flex-direction:column}
.w svg{height:44px;width:auto;display:block}
.e{margin:auto 0 24px;font-family:'Geist Mono',monospace;font-size:20px;letter-spacing:.16em;color:#6e6e73}
h1{margin:0;font-size:${p ? 84 : 104}px;line-height:.98;letter-spacing:-.05em;font-weight:700}
.s{background:linear-gradient(92deg,#f59f00 0%,#e8590c 45%,#d6336c 100%);-webkit-background-clip:text;background-clip:text;color:transparent}
.u{margin-top:36px;font-size:24px;color:#6e6e73;font-weight:500}
.p{width:440px;height:630px;object-fit:cover}
</style></head><body>
<div class="t"><div class="w">${wordmark}</div>
<p class="e">${esc(c.intro.eyebrow.toUpperCase())}</p>
<h1>${esc(c.intro.title)} <span class="s">${esc(c.intro.title_accent)}</span></h1>
<p class="u">${esc(site)}/${esc(c.slug)}</p></div>${portrait}
</body></html>`;

(async () => {
  const b = await chromium.launch();
  const pg = await b.newPage({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 1 });
  await pg.setContent(html, { waitUntil: 'networkidle' });
  await pg.evaluate(() => document.fonts.ready);
  const out = path.join(root, 'public/creators', slug);
  fs.mkdirSync(out, { recursive: true });
  await pg.screenshot({ path: path.join(out, 'og.png') });
  await b.close();
  console.log('wrote', path.join(out, 'og.png'));
})();
