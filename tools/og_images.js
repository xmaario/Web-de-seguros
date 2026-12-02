// Generates one social preview image (1200x630) per article into images/og/<slug>.jpg.
// Usage: node tools/og_images.js   (needs Playwright; skips images whose title has not changed)
const fs = require('fs'), path = require('path'), crypto = require('crypto');
const { chromium } = require('playwright');
const root = path.join(__dirname, '..');
const outDir = path.join(root, 'images', 'og');
fs.mkdirSync(outDir, { recursive: true });
const manifestPath = path.join(outDir, 'manifest.json');
const manifest = fs.existsSync(manifestPath) ? JSON.parse(fs.readFileSync(manifestPath, 'utf8')) : {};
const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
const items = [];
for (const f of fs.readdirSync(path.join(root, 'tools', 'content'))) {
  if (!f.endsWith('.html')) continue;
  const raw = fs.readFileSync(path.join(root, 'tools', 'content', f), 'utf8');
  const [head, body] = raw.split('\n---\n');
  const get = k => (head.match(new RegExp('^' + k + ': (.+)$', 'm')) || [])[1];
  if (get('type') !== 'article') continue;
  const slug = path.basename(get('path'), '.html');
  const h1 = ((body || '').match(/<h1>(.*?)<\/h1>/s) || [])[1] || get('title');
  const title = h1.replace(/<[^>]+>/g, '').trim();
  const category = get('category') || 'Insurance';
  const key = crypto.createHash('sha1').update(title + '|' + category + '|v1').digest('hex');
  if (manifest[slug] === key && fs.existsSync(path.join(outDir, slug + '.jpg'))) continue;
  items.push({ slug, title, category, key });
}
const page = ({ title, category }) => `<!doctype html><html><head><meta charset="utf-8"><style>
*{margin:0;box-sizing:border-box} body{width:1200px;height:630px;font-family:-apple-system,"Segoe UI",Helvetica,Arial,sans-serif;background:#fff;color:#1d1d1f;display:flex;flex-direction:column;padding:72px 80px 56px;position:relative}
.bar{position:absolute;left:0;right:0;top:0;height:14px;display:flex}.bar i{flex:1}.b1{background:#0066cc}.b2{background:#7a3ff0}.b3{background:#0a7d70}
.cat{font-size:30px;font-weight:700;color:${category === 'Home insurance' ? '#0a7d70' : '#0066cc'}}
h1{font-size:${title.length > 60 ? 62 : 72}px;line-height:1.08;letter-spacing:-.02em;font-weight:800;margin-top:22px;max-width:1000px}
.foot{margin-top:auto;display:flex;justify-content:space-between;align-items:flex-end;font-size:30px}
.brand{font-weight:800;font-size:38px}.brand span{color:#0066cc}.url{color:#5e5e63}
</style></head><body><div class="bar"><i class="b1"></i><i class="b2"></i><i class="b3"></i></div>
<div class="cat">${esc(category)}</div><h1>${esc(title)}</h1>
<div class="foot"><div class="brand">Unpack<span>Insurance</span></div><div class="url">unpackinsurance.com</div></div></body></html>`;
(async () => {
  if (!items.length) { console.log('og images: up to date'); return; }
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1200, height: 630 } });
  for (const it of items) {
    await p.setContent(page(it));
    await p.screenshot({ path: path.join(outDir, it.slug + '.jpg'), type: 'jpeg', quality: 82 });
    manifest[it.slug] = it.key;
  }
  await b.close();
  fs.writeFileSync(manifestPath, JSON.stringify(manifest, null, 1) + '\n');
  console.log('og images: generated', items.length);
})();
