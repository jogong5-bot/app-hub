// 앱 화면 점검: 앱마다 네 화면(PC 1920×1080, 아이폰 듀오 펼침 가로·세로, 접힘 세로)으로 열어 사진 한 장씩 + 깨진 곳 요약.
// 실행: node scripts/screens.js [앱id,앱id…] [--out 폴더] [--full]   (앱id를 안 적으면 전부. tongue(haocafe)는 다른 탭이 맡아 뺌)
//   주소를 바로 줘도 됨: node scripts/screens.js 이름=http://…   여러 화면(탭)이 있으면 이름=주소@@눌러볼 CSS
// 크기는 team 스킬 '화면 네 가지'(WebKit 발표, 사파리가 웹에 주는 크기)와 같음. 한 페이지만 볼 땐 team 스킬 screen_check.js, 이건 앱 전부를 한 번에.
// 보는 것: 가로 넘침, 화면 밖으로 나간 글자·버튼, 작은 글씨(12px 미만), 넓은 화면에서 실제로 쓰는 폭(%), 안전 여백에 걸린 글자·버튼.
const fs = require('fs'), path = require('path'), os = require('os');
function findPlaywright() {
  const base = path.join(os.homedir(), 'AppData', 'Local', 'npm-cache', '_npx');
  for (const d of fs.existsSync(base) ? fs.readdirSync(base) : []) {
    const p = path.join(base, d, 'node_modules', 'playwright');
    if (fs.existsSync(p)) return require(p);
  }
  throw new Error('playwright 못 찾음: npx playwright install chromium');
}
const { chromium } = findPlaywright();
function findChrome() { // 깔린 크롬이 playwright 판과 안 맞아도 아무거나 씀
  const base = path.join(process.env.LOCALAPPDATA, 'ms-playwright');
  for (const d of fs.readdirSync(base).filter(d => /^chromium/.test(d)).sort().reverse())
    for (const x of ['chrome-headless-shell-win64/chrome-headless-shell.exe', 'chrome-win64/chrome.exe', 'chrome-win/headless_shell.exe', 'chrome-win/chrome.exe'])
      if (fs.existsSync(path.join(base, d, x))) return path.join(base, d, x);
}
const ROOT = path.resolve(__dirname, '..');
const argv = process.argv.slice(2);
const opt = k => { const i = argv.indexOf(k); return i < 0 ? null : argv.splice(i, 2)[1]; };
const flag = k => { const i = argv.indexOf(k); return i < 0 ? false : !!argv.splice(i, 1); };
const OUT = opt('--out') || path.join(os.tmpdir(), 'screens'); const FULL = flag('--full');
fs.mkdirSync(OUT, { recursive: true });
const SIZES = [
  { k: 'PC', w: 1920, h: 1080 },
  { k: '펼침가로', w: 951, h: 585, m: 1 },
  { k: '펼침세로', w: 669, h: 867, m: 1 },
  { k: '접힘세로', w: 382, h: 580, m: 1 },
  // 홈 화면에 넣은 앱: 화면 전체를 받는 대신 오른쪽 84·아래 34가 가려짐(사진은 안 찍고 글자 걸림만 봄)
  { k: '홈앱접힘', w: 466, h: 678, m: 1, inset: { right: 84, bottom: 34 }, nopic: 1 },
  { k: '홈앱펼침', w: 951, h: 669, m: 1, inset: { right: 84, bottom: 34 }, nopic: 1 },
];
function targets() {
  const all = {};
  for (const a of JSON.parse(fs.readFileSync(path.join(ROOT, 'apps.json'), 'utf8')).apps)
    if (a.status === 'active' && a.kind !== 'artifact' && a.id !== 'haocafe') all[a.id] = a.url;
  all.hub = 'https://jogong5-bot.github.io/app-hub/';
  try { const p = JSON.parse(fs.readFileSync(path.join(ROOT, '.collect', 'pages.json'), 'utf8'));
    for (const id in p) all[id] = `http://100.72.175.24:8801/${id}/`; } catch (e) {}
  const want = argv.flatMap(a => a.includes('=http') || a.includes('=file') ? [a] : a.split(','));
  if (!want.length) return Object.entries(all);
  return want.map(w => { const i = w.indexOf('='); if (i > 0) return [w.slice(0, i), w.slice(i + 1)];
    if (!all[w]) throw new Error('없는 앱: ' + w + ' / ' + Object.keys(all).join(' ')); return [w, all[w]]; });
}
const probe = inset => {
  const W = innerWidth, H = innerHeight, r = { over: document.documentElement.scrollWidth - W, out: [], small: new Set(), safe: [] };
  let lo = W, hi = 0;
  const scrollX = el => { for (let p = el.parentElement; p; p = p.parentElement) { const o = getComputedStyle(p).overflowX;
    if ((o === 'auto' || o === 'scroll' || o === 'hidden') && p !== document.body) return true; } return false; };
  for (const el of document.querySelectorAll('body *')) {
    if (!el.checkVisibility || !el.checkVisibility({ checkOpacity: true, checkVisibilityCSS: true })) continue;
    const own = [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
    const media = /^(IMG|VIDEO|CANVAS|BUTTON|INPUT|SELECT|TEXTAREA)$/.test(el.tagName) || el.tagName === 'svg';
    if (!own && !media) continue;
    const b = el.getBoundingClientRect(); if (b.width < 2 || b.height < 2) continue;
    const name = el.tagName.toLowerCase() + (el.className && el.className.baseVal === undefined ? '.' + String(el.className).split(' ')[0] : '') + ' "' + (el.innerText || '').trim().slice(0, 14) + '"';
    if (own && parseFloat(getComputedStyle(el).fontSize) < 12) r.small.add(parseFloat(getComputedStyle(el).fontSize) + 'px ' + name);
    if (scrollX(el)) { if (b.left >= 0 && b.right <= W) { lo = Math.min(lo, b.left); hi = Math.max(hi, b.right); } continue; }
    lo = Math.min(lo, Math.max(0, b.left)); hi = Math.max(hi, Math.min(W, b.right));
    if (b.right > W + 1 || b.left < -1) r.out.push(name + ' ' + Math.round(b.left) + '~' + Math.round(b.right));
    if (inset && inset.right && own && b.right > W - inset.right + 1) r.safe.push(name + ' →' + Math.round(b.right));
  }
  r.use = Math.round((hi - lo) / W * 100); r.small = [...r.small].slice(0, 4); r.nSafe = r.safe.length; r.safe = r.safe.slice(0, 3); r.out = r.out.slice(0, 4);
  r.tall = +(document.documentElement.scrollHeight / H).toFixed(1);
  return r;
};
(async () => {
  const br = await chromium.launch({ executablePath: findChrome(), args: ['--mute-audio'] });
  for (const [id, raw] of targets()) {
    const [url, click] = raw.split('@@'); const shots = [];
    console.log(`\n## ${id}`);
    for (const s of SIZES) {
      const ctx = await br.newContext({ viewport: { width: s.w, height: s.h }, deviceScaleFactor: 1, isMobile: !!s.m, hasTouch: !!s.m, locale: 'ko-KR' });
      const pg = await ctx.newPage(); const errs = [];
      pg.on('pageerror', e => errs.push(e.message.slice(0, 80)));
      try {
        if (s.inset) { const c = await ctx.newCDPSession(pg); await c.send('Emulation.setSafeAreaInsetsOverride', { insets: s.inset }).catch(() => {}); }
        await pg.goto(url, { waitUntil: 'load', timeout: 30000 }); await pg.waitForTimeout(1500);
        if (click) for (const c of click.split('>>')) { await pg.locator(c).first().click({ timeout: 5000 }); await pg.waitForTimeout(600); }
        const r = await pg.evaluate(probe, s.inset || null);
        const f = path.join(OUT, `${id}_${s.k}.png`); if (!s.nopic) { await pg.screenshot({ path: f, fullPage: FULL }); shots.push([s, f]); }
        const bad = [];
        if (r.over > 1) bad.push(`가로 넘침 ${r.over}px`);
        if (r.out.length) bad.push('밖으로: ' + r.out.join(', '));
        if (r.small.length) bad.push('작은 글씨: ' + r.small.join(', '));
        if (r.nSafe) bad.push(`안전 여백에 걸림 ${r.nSafe}: ` + r.safe.join(', '));
        if (errs.length) bad.push('에러: ' + errs[0]);
        console.log(`- ${s.k} ${s.w}×${s.h}: 폭 ${r.use}% · 길이 ${r.tall}화면${bad.length ? ' | ' + bad.join(' | ') : ''}`);
      } catch (e) { console.log(`- ${s.k}: 못 엶 — ${e.message.split('\n')[0].slice(0, 120)}`); }
      await ctx.close();
    }
    if (!shots.length) continue;
    const pos = { PC: [0, 0, 960, 540], 펼침가로: [0, 550, 634, 390], 펼침세로: [970, 0, 400, 518], 접힘세로: [970, 528, 280, 425] };
    const body = shots.map(([s, f]) => { const [x, y, w, h] = pos[s.k]; return `<div style="position:absolute;left:${x}px;top:${y}px;width:${w}px;height:${h}px;overflow:hidden;background:#888"><img style="width:100%;display:block" src="data:image/png;base64,${fs.readFileSync(f).toString('base64')}"></div>`; }).join('');
    const pg = await br.newPage({ viewport: { width: 1370, height: 996 } });
    await pg.setContent(`<body style="margin:0;background:#c3c">${body}`, { waitUntil: 'load' });
    await pg.screenshot({ path: path.join(OUT, `${id}.png`) }); await pg.close();
    shots.forEach(([, f]) => FULL || fs.unlinkSync(f));
  }
  await br.close(); console.log('\n사진: ' + OUT);
})();
