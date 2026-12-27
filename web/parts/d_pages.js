/* 五個分頁。還沒做的功能只說明內容與開放階段，不放按鈕 */
const STAGES = ['外殼、設定、自動更新', '拍攝引導、3D 頭模', '髮型書、髮色資料庫', '離線染色、換髮型', 'AI 評分與推薦', '規格卡、PDF、紀錄', '備份、分享、說明書'], STAGE = 4;
const A = {
  head: '<svg viewBox="0 0 220 120"><ellipse class="soft" cx="110" cy="60" rx="100" ry="28"/><path class="soft" stroke-dasharray="3 6" d="M10 60h200"/><path d="M92 104V90C76 84 70 68 72 50c2-20 18-34 40-33 22 1 34 14 34 33l7 13-8 3c1 13-2 21-15 21h-4v17"/><path class="olive" d="M74 44c22 3 42-3 54-19M72 55c10 1 18 0 26-2"/><circle cx="35" cy="78" r="5"/><circle cx="110" cy="88" r="0"/><circle cx="185" cy="78" r="5"/><circle class="olive" cx="35" cy="42" r="4"/><circle class="olive" cx="185" cy="42" r="4"/></svg>',
  book: '<svg viewBox="0 0 220 120"><path d="M110 26C88 12 58 12 34 20v78c24-8 54-8 76 6 22-14 52-14 76-6V20c-24-8-54-8-76 6zM110 26v78"/><path class="olive" d="M58 78V66c-8-5-10-18-3-26 8-9 24-8 29 2 4 8 2 18-5 24v12"/><path class="soft" d="M128 40c14-4 28-4 42-1M128 54c14-4 28-4 42-1M128 68c14-4 28-4 42-1M128 82c9-2 16-3 24-2"/></svg>',
  wand: '<svg viewBox="0 0 220 120"><rect class="soft" x="38" y="12" width="144" height="96" rx="8"/><path d="M110 12v96"/><circle cx="110" cy="60" r="11"/><path d="M106 56l-4 4 4 4M114 56l4 4-4 4"/><path class="soft" d="M66 96V78c-10-8-12-26-2-37 9-9 26-8 34 0"/><path class="olive" d="M124 34c16-6 32 0 38 14 5 14 0 24 4 44M124 42c12-4 24 0 28 12 4 11 0 22 2 40M124 50c8-2 15 2 18 10 3 9 0 18 1 34"/></svg>',
  chart: '<svg viewBox="0 0 220 120"><path class="soft" d="M110 12l46 27v44l-46 25-46-25V39zM110 34l26 15v24l-26 14-26-14V49zM110 60V12M110 60l46-21M110 60l46 23M110 60v48M110 60 64 83M110 60 64 39"/><path d="M110 20l36 24-6 32-30 22-34-21-2-34z"/><circle class="olive" cx="110" cy="20" r="4"/><circle class="olive" cx="146" cy="44" r="4"/><circle class="olive" cx="140" cy="76" r="4"/><circle class="olive" cx="110" cy="98" r="4"/><circle class="olive" cx="76" cy="77" r="4"/><circle class="olive" cx="74" cy="43" r="4"/></svg>',
  card: '<svg viewBox="0 0 220 120"><rect x="40" y="12" width="140" height="96" rx="8"/><path class="soft" d="M40 66h140M86 12v54M133 12v54"/><path class="olive" d="M56 56v-9c-5-4-5-14 1-18 6-4 14-1 15 5 1 6-1 9-4 13v9M103 56v-9c-5-4-6-14 0-18 6-4 14-1 15 5s-2 9-5 13v9M150 56v-9c-5-4-6-14 0-18 6-4 14-1 15 5s-2 9-5 13v9"/><path d="M54 80h44M54 94h30M118 80h46M118 94h34"/></svg>'};
const PAGES = {
  Head: {t: '頭型'},
  Book: {t: '髮型書'},
  Try: {t: '試髮'},
  Ana: {t: '分析', art: 'chart', h: '知道為什麼適合', p: '髮型與髮色分開評分，每個分項和權重都看得到。', s: 5, L: [['chart', '分項評分', '同樣的條件，每次分數都一樣'], ['sun', '個人色彩', '依校色後的膚色推薦髮色'], ['chat', 'AI 顧問', '可以分享到 Claude 再貼回結果']]},
  Card: {t: '紀錄', art: 'card', h: '給設計師看的規格卡', p: '把多角度圖、長度和髮色整理成一張，當場就能看懂。', s: 6, L: [['card', '剪裁規格卡', '各部位長度、層次、吹整步驟'], ['pdf', '匯出 PDF 或長圖', '可以分享到 LINE 或存進相簿'], ['bell', '回剪與補染提醒', '記下店家、價格和滿意度']]}};
const NAV = [['Head', 'head'], ['Book', 'book'], ['Try', 'wand'], ['Ana', 'chart'], ['Card', 'card']];
let tab = 'Head';
const road = () => `<ol class="road">${STAGES.map((t, i) => `<li class="${i + 1 === STAGE ? 'now' : ''}"><i>${i + 1}</i><span>${t}</span><em>${i + 1 === STAGE ? '進行中' : i + 1 < STAGE ? '已開放' : '尚未開放'}</em></li>`).join('')}</ol>`;
function pageHtml(k) { const p = PAGES[k];
  return `<div class="in cols"><section class="card"><div class="art">${A[p.art]}</div><span class="stage">第 ${p.s} 階段開放</span><h2>${p.h}</h2><p>${p.p}</p></section><section class="card"><ul class="pts">${p.L.map(x => `<li>${ik(x[0])}<span><b>${x[1]}</b><small>${x[2]}</small></span></li>`).join('')}</ul></section></div>`; }
function drawTop() { const p = Ppl.now(), t = $('#top'); if (tab === 'Set') { t.innerHTML = `<button class="ic" data-a="home" aria-label="返回">${ik('back')}</button><span class="who"><span><b>設定</b></span></span>`; return; }
  t.innerHTML = `<button class="who" data-a="who" aria-label="切換人物，目前是 ${esc(p.name)}">${Ppl.av(p)}<span><b>${esc(p.name)}</b><small>點一下切換人物</small></span></button>${tab === 'Head' ? `<button class="ic" data-a="set" aria-label="設定">${ik('gear')}</button>` : ''}`; }
function go(k) { if (k !== 'Head' && HV.r) HV.stop(); if (k === tab && $('#pg' + k).innerHTML) { $('#pg' + k).scrollTo({top: 0, behavior: 'smooth'}); return; } tab = k; const pg = $('#pg' + k); if (k === 'Set') { pg.innerHTML = setHtml(); pg.scrollTop = 0; } else if (k === 'Head') HU.draw(); else if (k === 'Book') Bk.draw(); else if (k === 'Try') Try.draw(); else if (!pg.innerHTML) pg.innerHTML = pageHtml(k);
  $$('.page').forEach(x => x.classList.toggle('on', x === pg)); $$('#nav button').forEach(b => { const on = b.dataset.t === (k === 'Set' ? 'Head' : k); b.classList.toggle('on', on); if (on) b.setAttribute('aria-current', 'page'); else b.removeAttribute('aria-current'); }); drawTop(); }
/* 返回鍵：最上層面板 → 設定 → 其他分頁 → 首頁 → 離開 */
window.__back = () => { if (layers.length) { layers[layers.length - 1].close(); return true; } if (tab !== 'Head') { go('Head'); return true; } return false; };
