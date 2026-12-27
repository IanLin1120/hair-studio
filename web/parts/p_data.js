/* ============================================================
   髮型與髮色資料：內建一份，之後從網站抓新版（不必重裝 App）；使用者匯入的流行款另外存
   ============================================================ */
const HAIR_DATA = __HAIR__;
const NM = {g: {f: '女生', m: '男生', u: '中性'}, c: {TW: '台灣', KR: '韓國', JP: '日本', US: '美國', EU: '歐洲', ME: '我的'}, l: {s: '短髮', m: '中長髮', l: '長髮'}, x: {st: '直髮', cu: '捲髮', pm: '燙髮'}, f: {圓: '圓臉', 方: '方臉', 長: '長臉', 菱: '菱形臉', 蛋: '鵝蛋臉', 心: '心形臉'}};
const ANG = [['front', '正面'], ['l45', '左 45°'], ['left', '左側'], ['right', '右側'], ['back', '後面'], ['top', '頭頂']];
const DB = {d: HAIR_DATA, x: [], S: [], im: {},
  ok(d) { return !!d && Number.isInteger(d.v) && Array.isArray(d.styles) && d.styles.length >= 40 && Array.isArray(d.colors) && d.colors.length >= 12 && !!d.src && d.styles.every(s => /^[a-z0-9-]{2,40}$/.test(s.id) && s.n && Array.isArray(s.d) && s.d.length === 7 && Array.isArray(s.cm) && s.cm.length === 4 && NM.l[s.l] && NM.x[s.x] && NM.g[s.g] && NM.c[s.c]) && d.colors.every(c => /^#[0-9A-F]{6}$/i.test(c.x)) && Object.values(d.src).every(s => /^https:\/\//.test(s[1])); },
  async load() { const o = await IDB.get('hsdata').catch(() => null); if (o && DB.ok(o) && o.v > HAIR_DATA.v) DB.d = o; DB.x = await IDB.get('hsx').catch(() => null) || []; DB.im = await IDB.get('imx').catch(() => null) || {}; DB.join(); },
  join() { const ids = new Set(DB.x.map(s => s.id)); DB.S = [...DB.x, ...DB.d.styles.filter(s => !ids.has(s.id))]; }, get: id => DB.S.find(s => s.id === id),
  src: s => s.u ? s.src : DB.d.src[s.s], imgs: id => DB.im[id] || {}, n: id => Object.keys(DB.im[id] || {}).length,
  /* 網站上的新資料。內容不對就不採用，舊的照用 */
  async update(man) { try { const r = await fetch(GH.pages + 'hairstyles.json?t=' + Date.now(), {cache: 'no-store'}); if (!r.ok) throw new Error('連線失敗 ' + r.status); const d = await r.json(); if (!DB.ok(d)) throw new Error('資料格式不對'); if (d.v <= DB.d.v) { if (man) toast('髮型資料已是最新版'); return; } await IDB.put('hsdata', d); DB.d = d; DB.join(); if (tab === 'Book') Bk.draw(); toast('髮型資料已更新'); } catch (e) { if (man) toast('無法更新：' + e.message, 3500); } },
  /* ---------- 圖片：原圖與縮圖分開存，清單只記大小 ---------- */
  async put(id, v, cv, by) { const jpg = (c, q) => new Promise((ok, no) => c.toBlob(b => b ? ok(b) : no(new Error('圖片轉檔失敗')), 'image/webp', q)), t = document.createElement('canvas'), k = Math.min(1, 420 / Math.max(cv.width, cv.height)); t.width = Math.round(cv.width * k); t.height = Math.round(cv.height * k); const g = t.getContext('2d'); g.imageSmoothingQuality = 'high'; g.drawImage(cv, 0, 0, t.width, t.height); const b = await jpg(cv, .9), tb = await jpg(t, .82); await IDB.put(`im:${id}:${v}`, {b, tb}); (DB.im[id] = DB.im[id] || {})[v] = {w: cv.width, h: cv.height, s: b.size, by, at: Date.now()}; Th.drop(id, v); await IDB.put('imx', DB.im); },
  async del(id, v) { await IDB.del(`im:${id}:${v}`); if (DB.im[id]) { delete DB.im[id][v]; if (!Object.keys(DB.im[id]).length) delete DB.im[id]; } Th.drop(id, v); await IDB.put('imx', DB.im); }};
/* 縮圖：捲到附近才讀，網址集中管理，最多留 120 張 */
const mineImg = (s, v) => (DB.imgs(s.id)[v] || {}).by === 'ref';
const Th = {m: new Map(), async url(id, v) { const k = id + ':' + v; if (Th.m.has(k)) { const u = Th.m.get(k); Th.m.delete(k); Th.m.set(k, u); return u; } const r = await IDB.get('im:' + k); if (!r) return ''; const u = URL.createObjectURL(r.tb); Th.m.set(k, u); if (Th.m.size > 120) { const [a, b] = Th.m.entries().next().value; Th.m.delete(a); setTimeout(() => URL.revokeObjectURL(b), 4000); } return u; },
  drop(id, v) { const k = id + ':' + v, u = Th.m.get(k); if (u) { Th.m.delete(k); setTimeout(() => URL.revokeObjectURL(u), 4000); } },
  ob: null, watch(root) { if (Th.ob) Th.ob.disconnect(); Th.ob = new IntersectionObserver(L => L.forEach(e => { if (e.isIntersecting) { Th.ob.unobserve(e.target); Th.fill(e.target); } }), {root, rootMargin: '300px'}); $$('img[data-th]', root).forEach(i => Th.ob.observe(i)); },
  async fill(i) { const [id, v] = i.dataset.th.split(':'), u = await Th.url(id, v).catch(() => ''); if (u) i.src = u; }, all: r => $$('img[data-th]', r).forEach(Th.fill)};
/* 一款的主圖：有真人圖就用，沒有才用線稿並標示 */
const pic = (s, v = 'front') => DB.imgs(s.id)[v] ? `<img data-th="${s.id}:${v}" alt="${esc(s.n)}">` : v === 'front' ? DR.svg(s) : '';
/* 收藏：每個人物分開 */
const Fav = {d: null, pid: '', async load() { if (Fav.pid === Ppl.cur && Fav.d) return Fav.d; const p = Ppl.cur, d = await IDB.get('fav:' + p) || {s: [], c: []}; Fav.pid = p; return Fav.d = d; }, has: (k, id) => !!Fav.d && Fav.d[k].includes(id), async tap(k, id) { const d = await Fav.load(), i = d[k].indexOf(id); if (i < 0) d[k].unshift(id); else d[k].splice(i, 1); await IDB.put('fav:' + Fav.pid, d).catch(saveErr); toast(i < 0 ? '已收藏' : '已取消收藏', 1400); return i < 0; }};
