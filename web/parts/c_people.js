/* 人物：每個人的資料用自己的代號分開存；之後的照片、頭模、收藏、試戴、紀錄都綁在這個代號上 */
const Ppl = {L: [], cur: '', COL: ['#a2613a', '#6f7d4c', '#3f6185', '#a94f66', '#6e5896', '#3f7a74'],
  async load() { const d = await IDB.get('people').catch(() => null); if (d && d.L && d.L.length) { Ppl.L = d.L; Ppl.cur = d.L.some(p => p.id === d.cur) ? d.cur : d.L[0].id; } else { const p = {id: 'p' + uid(), name: '我', c: 0, at: Date.now()}; Ppl.L = [p]; Ppl.cur = p.id; await Ppl.save(); } },
  save: () => IDB.put('people', {L: Ppl.L, cur: Ppl.cur}).catch(saveErr), now: () => Ppl.L.find(p => p.id === Ppl.cur) || Ppl.L[0],
  av: p => `<span class="av" style="--c:${Ppl.COL[p.c % 6]}">${esc([...p.name][0] || '？')}</span>`,
  set(id) { Ppl.cur = id; Ppl.save(); drawTop(); Fav.d = null; HU.refresh().then(() => { if (tab === 'Book') Bk.draw(); else if (tab === 'Try') Try.draw(); else if (tab === 'Ana') Ana.draw(); }); },
  async add() { const n = await askText('新增人物', '', '名稱或暱稱', 12); if (!n) return false; const ok = await ask('已取得本人同意？', '建立別人的檔案前，請先得到對方同意。資料只存在這支手機。', '已同意'); if (!ok) return false; const used = Ppl.L.map(p => p.c), c = [0, 1, 2, 3, 4, 5].find(i => !used.includes(i)); const p = {id: 'p' + uid(), name: n, c: c == null ? Ppl.L.length % 6 : c, at: Date.now()}; Ppl.L.push(p); Ppl.set(p.id); toast(`已切換到「${n}」`); return true; },
  sheet() { const sh = sheet('切換人物', '', '<div class="btns" style="--n:1"><button class="btn pri" data-a="add">新增人物</button></div>');
    const draw = () => { sh.body.innerHTML = Ppl.L.map(p => `<div class="person ${p.id === Ppl.cur ? 'on' : ''}"><button class="who" data-p="${p.id}">${Ppl.av(p)}<span><b>${esc(p.name)}</b><small>${p.id === Ppl.cur ? '目前人物' : '點一下切換'}</small></span></button><button class="ic" data-m="${p.id}" aria-label="管理 ${esc(p.name)}">${ik('more')}</button></div>`).join(''); }; draw();
    $('[data-a=add]', sh.el).onclick = async () => { if (await Ppl.add()) draw(); };
    sh.body.onclick = e => { const a = e.target.closest('[data-p]'), m = e.target.closest('[data-m]'); if (a) { Ppl.set(a.dataset.p); sh.close(); toast(`目前人物：${Ppl.now().name}`); } else if (m) Ppl.menu(m.dataset.m, draw); }; },
  menu(id, done) { const p = Ppl.L.find(x => x.id === id); if (!p) return; const only = Ppl.L.length < 2;
    dialog(p.name, only ? '至少要保留一個人物，所以目前不能刪除。' : '改名不會影響資料；刪除後無法復原。', [['改名', async () => { const n = await askText('改名', p.name, '名稱或暱稱', 12); if (n) { p.name = n; await Ppl.save(); drawTop(); done(); } }, 'pri'],
      ...(only ? [] : [['刪除人物', async () => { if (!await ask(`刪除「${p.name}」？`, '照片、頭模和其他資料都會刪除，無法復原。', '確定刪除', true)) return; Ppl.L = Ppl.L.filter(x => x.id !== id); if (Ppl.cur === id) Ppl.cur = Ppl.L[0].id; await Ppl.save(); await HU.drop(id); drawTop(); done(); HU.refresh(); toast('已刪除'); }, 'bad']]), ['取消', null]]); }};
