/* 設定。只放已經能用的項目，其他功能完成時才會出現 */
const seg = (k, L) => `<div class="seg" style="--n:${L.length}" role="group">${L.map(([v, t]) => `<button data-k="${k}" data-v="${v}" class="${String(S[k]) === String(v) ? 'on' : ''}" aria-pressed="${String(S[k]) === String(v)}">${t}</button>`).join('')}</div>`;
const sub = (t, d, h) => `<div class="sub"><div class="lab"><b>${t}</b>${d ? `<small>${d}</small>` : ''}</div>${h}</div>`;
const swi = (k, t, d) => `<div class="set"><span><b>${t}</b><small>${d}</small></span><button class="sw ${S[k] ? 'on' : ''}" data-sw="${k}" role="switch" aria-checked="${!!S[k]}" aria-label="${t}"></button></div>`;
const row = (a, i, t, d, x) => `<button class="set" data-a="${a}">${ik(i)}<span><b>${t}</b><small ${x || ''}>${d}</small></span>${ik('next')}</button>`;
const setHtml = () => `<div class="in"><h3 class="h">外觀</h3><section class="card list">
${sub('明暗', '', seg('theme', [['auto', '自動'], ['light', '淺色'], ['dark', '深色']]))}${sub('介面', '', seg('skin', [['d3', '立體'], ['flat', '平面']]))}${sub('文字大小', '', seg('scale', [[90, '小'], [100, '標準'], [115, '大'], [130, '特大']]))}
${sub('重點色', '', `<div class="pal">${Object.entries(PALETTES).map(([k, p]) => `<button class="opt ${S.palette === k ? 'on' : ''}" data-k="palette" data-v="${k}" aria-pressed="${S.palette === k}"><i style="--c:${p[isDark() ? 3 : 1]}"></i>${p[0]}</button>`).join('')}</div>`)}
${row('look', 'look', 'App 圖示', '目前：' + LOOK[lookI()][0])}${sub('畫面方向', IS_APP ? '' : '網頁版跟著裝置旋轉，固定方向只在 App 有效', IS_APP ? seg('orient', [[0, '自動'], [2, '直式'], [1, '橫式']]) : '')}</section>
<h3 class="h">震動與音效</h3><section class="card list">${sub('震動強度', !IS_APP && (IS_IOS || !navigator.vibrate) ? '這個瀏覽器不支援震動，Android App 才有效' : '選了就會試震一下', seg('hapLv', [[0, '關'], [1, '弱'], [2, '中'], [3, '強']]))}${swi('hapAll', '碰到畫面就震動', '關掉後，只有按鈕會震動')}${swi('sound', '按鍵音效', '點按和完成時的短音')}</section>
<h3 class="h">版本與更新</h3><section class="card list">${swi('autoUpd', '自動檢查更新', '打開 App 或回到畫面時檢查')}${row('chk', 'refresh', '檢查更新', Upd.st || '目前版本 v' + Upd.apk(), 'id="updSt"')}${IS_APP ? row('all', 'dl', '下載 APK', '最新版或之前的版本') : ''}${row('notes', 'doc', '更新內容', 'v' + APP_VERSION)}${row('share', 'share', '分享 App', '連結或 QR Code')}${IS_APP ? row('site', 'web', '開啟網頁版', '電腦和 iPhone 也能用') : row('pwa', 'web', '加到主畫面', '像 App 一樣全螢幕使用')}</section>
<h3 class="h">說明與資料</h3><section class="card list">${row('help', 'help', '使用說明', '這一版可以做什麼')}${row('speed', 'speed', '流暢度測試', '測這支手機的畫面更新率')}${row('priv', 'lock', '隱私說明', '資料存在哪裡')}${row('lic', 'doc', '授權資訊', '使用到的開源元件')}${row('wipe', 'trash', '刪除所有資料', '人物與設定全部清除')}</section></div>`;
const redraw = () => { const p = $('#pgSet'), y = p.scrollTop; p.innerHTML = setHtml(); p.scrollTop = y; };
const NOTES = __NOTES__;
const txt = L => L.map(([h, t]) => `<div><b>${h}</b><p>${t}</p></div>`).join('');
const SHEETS = {
  notes: () => sheet('v' + APP_VERSION + ' 更新內容', `<ul class="pts">${NOTES.map(x => `<li><span></span><span>${esc(x)}</span></li>`).join('')}</ul>`),
  help: () => sheet('使用說明', txt([['切換人物', '點左上角的名字，可以新增、改名、刪除人物。之後每個人的頭型和紀錄都會分開。'], ['設定', '在「頭型」分頁按右上角齒輪，可以換配色、圖示、文字大小和震動強度。'], ['更新', '有新版時會自動提醒，按「下載安裝」就會覆蓋舊版，資料會保留。'], ['還沒開放的功能', '各分頁會寫明在第幾階段開放。完整的翻書說明書在第 7 階段提供。']])),
  priv: () => sheet('隱私說明', txt([['只存在這支手機', '人物名稱和設定都存在手機裡，不會上傳，也不讓系統自動備份到雲端。'], ['會連線的時候', '只有檢查更新、下載新版和打開網頁時會連到 GitHub，連線時不會傳送你的資料。'], ['之後的照片功能', '照片和頭模同樣預設只存手機。第一次要傳給外部服務前，會先說明傳給誰並請你同意。'], ['刪除', '用「刪除所有資料」或解除安裝，就會全部清除。']])),
  lic: () => sheet('授權資訊', txt([['QR Code Generator for JavaScript', 'Kazuhiko Arase，MIT 授權。「QR Code」是 DENSO WAVE 的註冊商標。'], ['介面、圖示、音效', '沿用棋樂無窮的架構改寫；App 圖示和音效都是自製，沒有使用外部素材。']])),
  pwa: () => sheet('加到主畫面', IS_IOS ? txt([['1. 用 Safari 打開', '在 LINE 等 App 裡打開的話，請先改用 Safari。'], ['2. 按分享', '選「加入主畫面」，再按「加入」。'], ['iPhone 的限制', '網頁版不支援震動，換 App 圖示也只會改畫面裡的圖示。']]) : txt([['Android', '建議安裝 App，震動、換圖示和自動更新才完整。'], ['電腦', '用 Chrome 或 Edge 打開，按網址列右邊的安裝圖示。']]), IS_IOS ? '' : '<div class="btns" style="--n:1"><button class="btn pri" data-a="dlp">前往下載頁</button></div>'),
  look() { let o = lookI(); const sh = sheet('App 圖示', '', '<div class="btns" style="--n:1"><button class="btn pri" data-ok>套用圖示</button></div>'), draw = () => { sh.body.innerHTML = `<div class="pal">${LOOK.map((x, i) => `<button class="opt ${i === o ? 'on' : ''}" data-i="${i}" aria-pressed="${i === o}"><img src="${x[1]}" alt="">${x[0]}</button>`).join('')}</div><p class="note">${IS_APP ? '桌面圖示要幾秒才會換好。如果原本的捷徑不見了，從應用程式清單再拖回桌面。' : '網頁版只會換畫面裡的圖示。'}</p>`; }; draw();
    sh.body.onclick = e => { const b = e.target.closest('[data-i]'); if (b) { o = +b.dataset.i; draw(); } }; $('[data-ok]', sh.el).onclick = () => { if (IS_APP && !NB.setLook(o)) { toast('這支手機無法更換圖示'); return; } S.look = o; saveS(); sh.close(); redraw(); toast(`已換成「${LOOK[o][0]}」`); }; },
  /* 量動畫每一格的間隔：做不到的更新率如實顯示 */
  speed() { let d = {}; try { d = IS_APP ? JSON.parse(NB.display()) : {}; } catch (e) {} const hz = x => Math.round(x) + ' Hz'; let raf = 0;
    const sh = sheet('流暢度測試', `<p>測試 5 秒，中間請不要碰畫面。</p><div class="lane"><i></i></div><div data-out><p class="note">${d.max ? `螢幕目前 ${hz(d.now)}，最高 ${hz(d.max)}${d.save ? '。省電模式開啟中，更新率可能被限制' : ''}` : '網頁版讀不到螢幕規格，只測實際更新率。'}</p></div>`, '<div class="btns" style="--n:1"><button class="btn pri" data-go>開始測試</button></div>', () => cancelAnimationFrame(raf)), b = $('[data-go]', sh.el), i = $('.lane i', sh.el);
    b.onclick = () => { b.disabled = true; const T = []; let t0 = 0; const w = $('.lane', sh.el).clientWidth - i.offsetWidth; const f = t => { if (sh.closed) return; t0 = t0 || t; T.push(t); const p = ((t - t0) / 1200) % 2; i.style.transform = `translateX(${w * (p < 1 ? p : 2 - p)}px)`; if (t - t0 < 5000) { raf = requestAnimationFrame(f); return; }
      const D = T.slice(1).map((x, k) => x - T[k]).slice(5), s = [...D].sort((a, c) => a - c), med = s[s.length >> 1], drop = D.reduce((a, x) => a + Math.max(0, Math.round(x / med) - 1), 0), fps = 1000 * D.length / D.reduce((a, x) => a + x, 0); b.disabled = false; b.textContent = '再測一次'; buzzDone(); Snd.done();
      const r = `平均 ${fps.toFixed(1)} 張／秒，每張約 ${med.toFixed(1)} 毫秒，掉了 ${drop} 張，最久一次 ${s[s.length - 1].toFixed(1)} 毫秒`; $('[data-out]', sh.el).innerHTML = `<p><b>${r}</b></p><div class="btns" style="--n:1"><button class="btn" data-cp>複製結果</button></div>`; $('[data-cp]', sh.el).onclick = () => copyText(`${d.model || navigator.platform}，螢幕 ${d.now ? hz(d.now) + '／最高 ' + hz(d.max) : '未知'}；${r}；v${APP_VERSION}`); }; raf = requestAnimationFrame(f); }; }
};
async function wipe() { if (!await ask('刪除所有資料？', '所有人物和設定都會清除，無法復原。', '繼續', true)) return; if (!await ask('最後確認', '刪除後 App 會回到剛安裝的樣子。', '全部刪除', true)) return;
  try { await IDB.clear(); Object.keys(localStorage).filter(k => k.startsWith('hs.')).forEach(k => localStorage.removeItem(k)); if (IS_APP) { NB.setLook(0); NB.orient(0); } location.reload(); } catch (e) { saveErr(e); } }
const ACT = {home: () => go('Head'), set: () => go('Set'), who: () => Ppl.sheet(), chk: () => Upd.check(true), all: () => Upd.all(), share: () => Upd.share(), site: () => openUrl(GH.pages), dlp: () => openUrl(GH.pages + 'download.html'), wipe, ...SHEETS};
document.addEventListener('click', e => { const q = s => e.target.closest(s); let b;
  if ((b = q('#nav [data-t]'))) { go(b.dataset.t); return; }
  if ((b = q('[data-k]'))) { const k = b.dataset.k, v = b.dataset.v; S[k] = /^\d+$/.test(v) ? +v : v; saveS(); applyTheme(); if (k === 'orient' && IS_APP) NB.orient(S.orient); if (k === 'hapLv') buzz(30, true); redraw(); return; }
  if ((b = q('[data-sw]'))) { const k = b.dataset.sw; S[k] = !S[k]; saveS(); b.classList.toggle('on', S[k]); b.setAttribute('aria-checked', S[k]); return; }
  if ((b = q('[data-a]')) && ACT[b.dataset.a]) ACT[b.dataset.a](); });

/* ---------- 啟動 ---------- */
(async () => { $('#nav').innerHTML = NAV.map(([k, i]) => `<button data-t="${k}">${ik(i)}<span>${PAGES[k].t}</span></button>`).join(''); Object.assign(S, lsGet('hs.look', {})); applyTheme(); await IDB.open(); Object.assign(S, await IDB.get('S').catch(() => null) || {}); applyTheme(); await Ppl.load(); go('Head'); if (IS_APP && S.orient) NB.orient(S.orient); Upd.boot();
  if (!IS_APP && /^https?:$/.test(location.protocol) && 'serviceWorker' in navigator) navigator.serviceWorker.register('sw.js').catch(() => {}); if (!IDB.db) toast('無法使用手機儲存空間，這次的變更不會保留', 5000); document.documentElement.dataset.ready = '1'; })();
