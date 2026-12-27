/* ============================================================
   自動更新：照棋樂無窮的 Upd 模組，每個版本都下載安裝完整 APK
   ============================================================ */
const Upd = {
  gt(a, b) { const x = String(a).split('.').map(Number), y = String(b).split('.').map(Number); for (let i = 0; i < 3; i++) if ((x[i] || 0) !== (y[i] || 0)) return (x[i] || 0) > (y[i] || 0); return false; },
  apk() { try { return (IS_APP && NB.version && NB.version()) || APP_VERSION; } catch (e) { return APP_VERSION; } },
  native: () => !!(IS_APP && NB.installApk), last: 0, st: '',
  say(t) { Upd.st = t; const e = $('#updSt'); if (e) e.textContent = t; },
  boot() { document.addEventListener('visibilitychange', () => { if (!document.hidden) Upd.onResume(); }); setTimeout(() => Upd.auto(), 4000); },
  auto() { if (!S.autoUpd || layers.length || (Upd.instAt && Date.now() - Upd.instAt < 6e5)) return; lsSet('hs.updAt', Date.now()); Upd.check(false); },
  onResume() { if (Upd.pend && Upd.native() && NB.canInstall()) { const p = Upd.pend; Upd.pend = null; if (Upd.dlg) Upd.dlg.close(); setTimeout(() => Upd.install(p.url, p.v), 400); return; }
    if (S.autoUpd && Date.now() - lsGet('hs.updAt', 0) > 30 * 6e4) setTimeout(() => Upd.auto(), 1500); },
  async json(n) { const c = new AbortController(), t = setTimeout(() => c.abort(), 15000); try { const r = await fetch(GH.pages + n + '?t=' + Date.now(), {cache: 'no-store', signal: c.signal}); if (!r.ok) throw new Error(r.status === 404 ? 'GitHub Pages 還沒有發布版本' : 'HTTP ' + r.status); return await r.json(); } catch (e) { throw new Error(e instanceof TypeError || e.name === 'AbortError' ? '網路連線失敗' : e.message); } finally { clearTimeout(t); } },
  notes: s => `<ul>${String(s || '').split('\n').filter(Boolean).map(x => `<li>・${esc(x)}</li>`).join('')}</ul>`,
  open(title, html, btns) { if (Upd.dlg) Upd.dlg.close(); return Upd.dlg = dialog(title, html, btns); },
  async check(manual) { try { Upd.say('檢查中…'); const v = await Upd.json('version.json'); if (!/^\d+\.\d+\.\d+$/.test(v.app)) throw new Error('版本資料格式不對'); const at = new Date().toLocaleString('zh-TW', {hour12: false}).slice(0, -3);
      if (!Upd.gt(v.app, Upd.apk())) { Upd.say(`已是最新版，${at} 檢查`); if (manual) toast('已經是最新版 v' + Upd.apk()); return; }
      Upd.say(`有新版 v${v.app}`); const z = lsGet('hs.updZ', null); if (!manual && z && z.v === v.app && Date.now() - z.t < 12 * 36e5) return;
      if (!manual && layers.length) return;
      if (!IS_APP) { Upd.open('有新版本 v' + v.app, Upd.notes(v.notes), [['稍後', null], ['重新載入', () => location.reload(), 'pri']]); return; }
      Upd.open('有新版本 v' + v.app, Upd.notes(v.notes) + '<p class="note">會直接覆蓋舊版，人物和設定都會保留。</p>', [['稍後', () => lsSet('hs.updZ', {v: v.app, t: Date.now()})], ['下載安裝', () => Upd.latest(), 'pri']]);
    } catch (e) { Upd.say('無法檢查：' + e.message); if (manual) toast('無法檢查更新：' + e.message, 3500); } },
  url: x => GH.pages + 'apk/' + encodeURIComponent(x.file),
  async latest() { try { const L = await Upd.json('apks.json'); if (!L.length) throw new Error('沒有可下載的 APK'); Upd.install(Upd.url(L[0]), L[0].v); } catch (e) { toast('無法取得版本清單：' + e.message, 3500); } },
  /* 所有版本：可以下載網站上任一版。舊版不能直接蓋掉新版，這是 Android 的限制 */
  async all() { const sh = sheet('下載 APK', '<div class="spin"></div>'); try { const L = await Upd.json('apks.json'), now = Upd.apk(); if (sh.closed) return;
      sh.body.innerHTML = (L.length ? `<ul class="rows">${L.map((x, i) => `<li><span><b>v${esc(x.v)}${x.v === now && IS_APP ? '（目前）' : i ? '' : '（最新）'}</b><small>${esc(x.date)}，${(x.size / 1048576).toFixed(1)} MB\n${esc(x.notes)}</small></span><button class="btn" data-i="${i}">下載</button></li>`).join('')}</ul>` : '<p>還沒有發布任何版本。</p>') + '<p class="note">網站保留最近 12 版。Android 不能用舊版直接覆蓋新版，要裝舊版得先解除安裝，手機裡的資料也會一起清除。</p>';
      sh.body.onclick = e => { const b = e.target.closest('[data-i]'); if (!b) return; const x = L[+b.dataset.i]; if (IS_APP && Upd.gt(now, x.v)) { openUrl(Upd.url(x)); toast('舊版改由瀏覽器下載', 3500); return; } sh.close(); Upd.install(Upd.url(x), x.v); };
    } catch (e) { if (!sh.closed) sh.body.innerHTML = `<p>讀不到版本清單：${esc(e.message)}</p>`; } },
  install(url, v) { Upd.lastUrl = url; if (!Upd.native()) { openUrl(url); return; }
    if (!NB.canInstall()) { Upd.pend = {url, v}; Upd.open('需要允許安裝', `第一次在 App 內更新，要先打開「允許安裝應用程式」。回到 App 後會自動繼續。`, [['前往設定', () => NB.askInstall(), 'pri'], ['用瀏覽器下載', () => { Upd.pend = null; openUrl(url); }], ['取消', () => { Upd.pend = null; }]]); return; }
    Upd.pend = null; Upd.instAt = Date.now(); Upd.open('更新到 v' + v, '<p id="apkTx">準備下載…</p><div class="prog ind" id="apkBar"><i></i></div>', [['在背景繼續', null]]); NB.installApk(url); },
  /* 原生端回報下載、安裝進度 */
  onApk(d) { try { d = typeof d === 'string' ? JSON.parse(d) : d; } catch (e) { return; } const set = (t, p) => { const x = $('#apkTx'), b = $('#apkBar'); if (x) x.textContent = t; if (b) { b.classList.toggle('ind', p == null); b.style.setProperty('--p', p || 0); } };
    if (d.state === 'download') set(`下載中 ${d.pct > 0 ? Math.round(d.pct * 100) + '%' : ''} ${d.msg || ''}`, d.pct > 0 ? d.pct : null); else if (d.state === 'installing') set('下載完成，準備安裝…', 1); else if (d.state === 'confirm') set('請在系統視窗按「更新」。完成後重新打開 App。', 1);
    else if (d.state === 'done') { Upd.instAt = 0; set('安裝完成', 1); buzzDone(); Snd.done(); } else if (d.state === 'error') { Upd.instAt = 0; Upd.open('更新沒有完成', esc(d.msg || '未知錯誤'), [['關閉', null], ['用瀏覽器下載', () => openUrl(Upd.lastUrl), 'pri']]); } },

  /* ---------- 分享 App ---------- */
  share() { const url = GH.pages + 'download.html', sh = sheet('分享 App', `<p>對方打開連結，就能下載最新版。</p><canvas class="qr"></canvas>`, '<div class="btns" style="--n:3"><button class="btn pri" data-q="link">分享連結</button><button class="btn" data-q="img">分享圖片</button><button class="btn" data-q="save">存到相簿</button></div>'), cv = $('canvas', sh.el); Upd.qr(cv, url);
    sh.foot.onclick = async e => { const b = e.target.closest('[data-q]'); if (!b) return; const q = b.dataset.q, tx = `${APP_NAME} App：${url}`, name = `${APP_NAME}_QRCode.png`;
      try { if (q === 'link') { if (IS_APP) NB.share(tx); else if (navigator.share) await navigator.share({title: APP_NAME, text: tx}); else copyText(url, '已複製連結'); return; }
        const png = cv.toDataURL('image/png'); if (IS_APP) { const ok = NB.shareImg(png.split(',')[1], name, q === 'img' ? tx : '', q === 'img'); if (q === 'save') toast(ok ? '已存到相簿' : '無法存檔，請改用分享圖片'); else if (!ok) toast('無法分享圖片'); return; }
        if (q === 'img' && navigator.canShare) { const f = new File([await (await fetch(png)).blob()], name, {type: 'image/png'}); if (navigator.canShare({files: [f]})) { await navigator.share({files: [f], text: tx}); return; } }
        const a = document.createElement('a'); a.href = png; a.download = name; a.click(); } catch (x) { if (x.name !== 'AbortError') toast('分享沒有完成'); } }; },
  async qr(cv, url) { const W = cv.width = 1080, H = cv.height = 1440, g = cv.getContext('2d'), F = '"Noto Sans TC","PingFang TC","Microsoft JhengHei",sans-serif', box = (x, y, w, h, r, c) => { g.fillStyle = c; g.beginPath(); if (g.roundRect) g.roundRect(x, y, w, h, r); else g.rect(x, y, w, h); g.fill(); };
    const b = g.createLinearGradient(0, 0, 0, H); b.addColorStop(0, '#f8f0e0'); b.addColorStop(1, '#e6d6b8'); g.fillStyle = b; g.fillRect(0, 0, W, H); g.strokeStyle = '#c9b792'; g.lineWidth = 3; g.strokeRect(36, 36, W - 72, H - 72);
    const im = new Image(); im.src = icon(); await im.decode().catch(() => {}); g.save(); g.beginPath(); if (g.roundRect) g.roundRect(440, 100, 200, 200, 40); else g.rect(440, 100, 200, 200); g.clip(); try { g.drawImage(im, 440, 100, 200, 200); } catch (e) {} g.restore();
    g.textAlign = 'center'; g.fillStyle = '#3a2e22'; g.font = `700 76px ${F}`; g.fillText(APP_NAME, W / 2, 400); g.fillStyle = '#6f5e4a'; g.font = `500 36px ${F}`; g.fillText('換髮型之前，先試試看', W / 2, 462); box(200, 520, 680, 680, 28, '#fffdf8');
    const q = qrcode(0, 'M'); q.addData(url); q.make(); const n = q.getModuleCount(), c = Math.floor(600 / n), o = (W - c * n) / 2, oy = 520 + (680 - c * n) / 2; g.fillStyle = '#2b2018'; for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) if (q.isDark(y, x)) g.fillRect(o + x * c, oy + y * c, c, c);
    g.fillStyle = '#a2613a'; g.font = `700 40px ${F}`; g.fillText('用相機掃描下載', W / 2, 1284); g.fillStyle = '#6f5e4a'; g.font = `400 27px ${F}`; g.fillText(url.replace('https://', ''), W / 2, 1338); }
};
window.Upd = Upd;
