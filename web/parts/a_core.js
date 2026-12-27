'use strict';
/* ============================================================
   核心：工具、儲存、主題、震動、面板（沿用棋樂無窮的架構）
   ============================================================ */
const APP_NAME = '__NAME__', APP_VERSION = '__VER__';
const GH = {repo: 'https://github.com/IanLin1120/__REPO__', pages: 'https://ianlin1120.github.io/__REPO__/'};
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
const el = html => { const t = document.createElement('template'); t.innerHTML = html.trim(); return t.content.firstElementChild; };
const uid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 7);
const IS_APP = typeof window.NB === 'object' && !!window.NB, NB = window.NB || {};
const IS_IOS = /iPad|iPhone|iPod/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
const lsGet = (k, d) => { try { const v = localStorage.getItem(k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } };
const lsSet = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} };

/* ---------- IndexedDB：設定與人物；之後的照片、頭模也放這裡，只存在手機 ---------- */
const IDB = {db: null, mem: new Map(),
  open: () => new Promise(res => { try { const r = indexedDB.open('hairstudio', 1);
    r.onupgradeneeded = () => { if (!r.result.objectStoreNames.contains('kv')) r.result.createObjectStore('kv'); };
    r.onsuccess = () => { IDB.db = r.result; res(true); }; r.onerror = r.onblocked = () => res(false); } catch (e) { res(false); } }),
  run(mode, fn) { if (!IDB.db) return Promise.reject(new Error('無法使用手機儲存空間'));
    return new Promise((res, rej) => { const t = IDB.db.transaction('kv', mode), q = fn(t.objectStore('kv')); t.oncomplete = () => res(q && q.result); t.onerror = t.onabort = () => rej(t.error || new Error('儲存失敗')); }); },
  get: k => IDB.db ? IDB.run('readonly', s => s.get(k)) : Promise.resolve(IDB.mem.get(k)),
  put: (k, v) => IDB.db ? IDB.run('readwrite', s => s.put(v, k)) : Promise.resolve(void IDB.mem.set(k, v)),
  del: k => IDB.db ? IDB.run('readwrite', s => s.delete(k)) : Promise.resolve(void IDB.mem.delete(k)),
  clear: () => IDB.db ? IDB.run('readwrite', s => s.clear()) : Promise.resolve(IDB.mem.clear())};

/* ---------- 設定 ---------- */
const S_DEF = {autoUpd: true, theme: 'auto', skin: 'd3', palette: 'earth', scale: 100, hapLv: 2, hapAll: true, sound: true, orient: 0, look: 0, camTol: 3, camSay: true, camVib: true, camAuto: true, scanDist: .8, real: false};
let S = {...S_DEF};
const saveS = () => { lsSet('hs.look', {theme: S.theme, skin: S.skin, palette: S.palette, scale: S.scale}); return IDB.put('S', S).catch(saveErr); };
const saveErr = e => toast('儲存失敗：' + (e && e.message || e), 4000);

/* ---------- 震動：碰到畫面時震一次，按鈕本身不再重複觸發 ---------- */
let buzzAt = 0, touchAt = -1e9;
function buzz(ms = 12, force) { const lv = S.hapLv; if (!lv) return; const now = performance.now(); if (!force && now - buzzAt < 45) return; buzzAt = now;
  try { if (IS_APP && NB.vibrate2) NB.vibrate2(Math.round(ms * [0, .8, 1, 1.4][lv]), [0, 70, 150, 255][lv]); else if (navigator.vibrate) navigator.vibrate(Math.max(1, Math.round(ms * [0, .5, 1, 2.2][lv]))); } catch (e) {} }
const HIT = 'button,input,select,textarea,a,[data-a]';
document.addEventListener('pointerdown', e => { const hit = e.target.closest && e.target.closest(HIT); if (S.hapAll || hit) { touchAt = performance.now(); /* 選震動強度時，改由新強度試震，不重複震 */ if (!(hit && hit.dataset.k === 'hapLv')) buzz(hit ? 12 : 8); } if (hit) Snd.tap(); }, true);
/* 鍵盤或輔助功能按下的按鈕沒有觸碰事件，補一次 */
document.addEventListener('click', e => { if (performance.now() - touchAt > 700 && e.target.closest && e.target.closest(HIT)) buzz(12); }, true);
const buzzDone = () => { buzz(20, true); setTimeout(() => buzz(36, true), 130); };

/* ---------- 音效：用 Web Audio 現場合成，不用外部音檔 ---------- */
const Snd = {c: null, tone(f, t0, d, v) { const c = Snd.c, o = c.createOscillator(), g = c.createGain(); o.type = 'sine'; o.frequency.value = f; const t = c.currentTime + t0; g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + .004); g.gain.exponentialRampToValueAtTime(.0001, t + d); o.connect(g).connect(c.destination); o.start(t); o.stop(t + d + .02); },
  play(L) { if (!S.sound) return; try { const A = window.AudioContext || window.webkitAudioContext; if (!A) return; Snd.c = Snd.c || new A(); if (Snd.c.state === 'suspended') Snd.c.resume(); L.forEach(x => Snd.tone(...x)); } catch (e) {} },
  tap: () => Snd.play([[1150, 0, .035, .035]]), done: () => Snd.play([[660, 0, .16, .07], [990, .11, .26, .07]])};

let toastT; function toast(m, ms = 2400) { const t = $('#toast'); t.textContent = m; t.classList.add('on'); clearTimeout(toastT); toastT = setTimeout(() => t.classList.remove('on'), ms); }
const busy = t => { const b = $('#busy'); b.classList.toggle('on', !!t); if (t) $('b', b).textContent = t; };
/* 選檔：選了、取消、或又開了一次，都一定會有結果，不會讓後面的流程一直等 */
const pickFile = (accept, multi) => new Promise(r => { if (pickFile.end) pickFile.end([]); const f = $('#filePick'); f.accept = accept; f.multiple = !!multi; f.value = ''; const end = L => { if (pickFile.end !== end) return; pickFile.end = null; f.multiple = false; r(L); }; pickFile.end = end; f.onchange = () => end([...f.files]); f.oncancel = () => end([]); f.click(); });
window.__noFile = () => setTimeout(() => { if (pickFile.end) pickFile.end([]); }, 60);
/* 等太久就當作失敗，讓畫面能繼續 */
const late = (p, ms, why) => { let t; return Promise.race([p, new Promise((_, no) => { t = setTimeout(() => no(new Error(why)), ms); })]).finally(() => clearTimeout(t)); };
const openUrl = u => { if (IS_APP && NB.openUrl) NB.openUrl(u); else window.open(u, '_blank', 'noopener'); };
async function copyText(t, ok = '已複製') { try { if (IS_APP && NB.copy) NB.copy(t); else await navigator.clipboard.writeText(t); toast(ok); } catch (e) { toast('無法複製'); } }

/* ---------- 主題 ---------- */
const PALETTES = {
  earth: ['大地棕', '#a2613a', '#85502e', '#e0a066', '#f0b27a', '#2a1a0a'], moss: ['苔蘚綠', '#5a7a44', '#47622f', '#a8c787', '#bcd69e', '#1a2410'],
  teal: ['青瓷', '#3f7a74', '#30625d', '#86c4bb', '#9fd3cb', '#0d2421'], indigo: ['靛藍', '#3f6185', '#304d6c', '#97b7dc', '#adc7e6', '#0f1d2c'],
  plum: ['紫藤', '#6e5896', '#59467c', '#b9a6e0', '#cabbe9', '#1e1430'], rose: ['玫瑰', '#a94f66', '#8d3f54', '#eba0b2', '#f2b5c3', '#2c0f17'],
  amber: ['琥珀', '#916410', '#7e570d', '#e3b55a', '#ecc679', '#2a1d04'], ink: ['墨黑', '#3f3a34', '#2c2824', '#ddd2c2', '#ebe2d5', '#1e1a15']};
const mqDark = window.matchMedia ? matchMedia('(prefers-color-scheme: dark)') : {matches: false};
const isDark = () => S.theme === 'dark' || (S.theme === 'auto' && mqDark.matches);
function applyTheme() { const r = document.documentElement, d = isDark(), p = PALETTES[S.palette] || PALETTES.earth;
  r.dataset.theme = d ? 'dark' : 'light'; r.dataset.face = S.skin === 'flat' ? 'flat' : 'd3'; r.style.setProperty('--ui', (S.scale || 100) / 100);
  r.style.setProperty('--accent', p[d ? 3 : 1]); r.style.setProperty('--accent-2', p[d ? 4 : 2]); r.style.setProperty('--accent-fg', d ? p[5] : '#ffffff');
  const bg = d ? '#1d1812' : '#efe5d3', m = $('meta[name=theme-color]'); if (m) m.content = bg; try { if (IS_APP && NB.setBars) NB.setBars(bg, !d); } catch (e) {} }
if (mqDark.addEventListener) mqDark.addEventListener('change', () => applyTheme());

/* ---------- 面板與對話框：開啟的都放進 layers，返回鍵從最上層開始關 ---------- */
const layers = [];
function layer(w, onClose) { const me = {el: w, closed: false, close(v) { if (me.closed) return; me.closed = true; const i = layers.indexOf(me); if (i >= 0) layers.splice(i, 1); w.classList.remove('on'); w.style.pointerEvents = 'none'; setTimeout(() => w.remove(), 270); if (onClose) onClose(v); setTimeout(() => Ana.back(), 30); }};
  $('.bg', w).onclick = () => me.close(); document.body.append(w); layers.push(me); requestAnimationFrame(() => requestAnimationFrame(() => { if (!me.closed) w.classList.add('on'); })); return me; }
function sheet(title, html, foot, onClose) { const w = el(`<div class="lay" role="dialog" aria-modal="true"><div class="bg"></div><div class="sheet"><div class="shH"><b></b><button class="ic" aria-label="關閉">${ik('x')}</button></div><div class="shB"></div>${foot ? `<div class="shF">${foot}</div>` : ''}</div></div>`);
  $('.shH b', w).textContent = title; $('.shB', w).innerHTML = html || ''; const me = layer(w, onClose); $('.shH .ic', w).onclick = () => me.close(); me.body = $('.shB', w); me.foot = $('.shF', w); return me; }
/* btns：[文字, 動作, 樣式]，按下後自動關閉。兩顆並排，三顆以上直排 */
function dialog(title, html, btns, onClose) { const w = el(`<div class="lay mid" role="alertdialog" aria-modal="true"><div class="bg"></div><div class="dlg"><h3></h3><div class="body">${html}</div><div class="btns" style="--n:${btns.length === 2 ? 2 : 1}">${btns.map((b, i) => `<button class="btn ${b[2] || ''}" data-i="${i}">${esc(b[0])}</button>`).join('')}</div></div></div>`);
  $('h3', w).textContent = title; const me = layer(w, onClose); $$('[data-i]', w).forEach(b => b.onclick = () => { const f = btns[+b.dataset.i][1]; me.close(true); if (f) f(); }); return me; }
const ask = (title, msg, ok, bad) => new Promise(res => { let v = false; dialog(title, esc(msg), [['取消', null], [ok, () => { v = true; }, bad ? 'bad' : 'pri']], () => setTimeout(() => res(v))); });
/* 手動貼上 AI 的回覆。按「讀取」才會帶入 */
const pasteText = use => { const d = dialog('貼上回覆', '<textarea class="fld" rows="6" aria-label="AI 的回覆"></textarea>', [['取消', null], ['讀取', () => { const v = $('textarea', d.el).value.trim(); if (v) setTimeout(() => use(v)); else toast('還沒有貼上內容'); }, 'pri']]); };
const askText = (title, val, ph, max) => new Promise(res => { let v = null; const d = dialog(title, `<input class="fld" maxlength="${max}" placeholder="${esc(ph)}" aria-label="${esc(title)}">`, [['取消', null], ['確定', () => { v = i.value.trim(); }, 'pri']], () => setTimeout(() => res(v))); const i = $('input', d.el); i.value = val || ''; i.onkeydown = e => { if (e.key === 'Enter' && !e.isComposing) { v = i.value.trim(); d.close(); } }; setTimeout(() => i.focus(), 260); });
