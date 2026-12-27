"""逐頁檢查溢出、重疊、按鈕高度與等寬：360dp × 4 段字級 × 深淺 × 立體平面 × 直橫"""
import sys, os
from harness import *
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/shots'; os.makedirs(OUT, exist_ok=True)
CHK = r"""()=>{const B=[],W=innerWidth,H=innerHeight,vis=e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);return r.width>0&&r.height>0&&s.visibility!='hidden'};const top=document.querySelector('.cam')||[...document.querySelectorAll('.lay')].pop();const scope=top?[top]:[document.querySelector('#top'),document.querySelector('.page.on'),document.querySelector('#nav')];
const nm=e=>(e.className&&e.className.baseVal===undefined?e.className:'')+':'+(e.textContent||e.ariaLabel||'').trim().slice(0,16);
for(const s of scope){for(const e of [s,...s.querySelectorAll('*')]){if(!vis(e)||e.closest('.pic,.gd,.lv,video')&&!e.matches('.pic')||e.closest('svg')&&e.tagName!='svg')continue;const r=e.getBoundingClientRect();if(!e.closest('.lane')&&!e.closest('.prog')&&(r.right>W+1||r.left<-1))B.push('超出畫面 '+nm(e));if(e.scrollWidth>e.clientWidth+1&&e.clientWidth&&!e.closest('.lane,.prog,.art,.pic,.cam')&&getComputedStyle(e).display!='inline')B.push('內容溢出 '+nm(e)+' '+e.scrollWidth+'>'+e.clientWidth);if(getComputedStyle(e).textOverflow=='ellipsis')B.push('截斷 '+nm(e))}
for(const b of s.querySelectorAll('button')){if(!vis(b))continue;const r=b.getBoundingClientRect(),h=b.classList.contains('sw')?parseFloat(getComputedStyle(b,'::before').height):r.height;const land=innerHeight<=560&&b.closest('#nav');if(h<(land?44:47.5))B.push('太矮 '+nm(b)+' '+h.toFixed(0));for(const c of b.querySelectorAll('*')){const q=c.getBoundingClientRect();if(q.width&&(q.top<r.top-1||q.bottom>r.bottom+1||q.left<r.left-1||q.right>r.right+1)&&!c.closest('svg *'))B.push('字超出按鈕 '+nm(b))}
 if(b.matches('.btn,.seg button,#nav button')){const g=document.createRange();g.selectNodeContents(b);const rs=[...g.getClientRects()].filter(q=>q.width>1);if(rs.length&&!b.querySelector('svg')){const lines=new Set(rs.map(q=>Math.round(q.top))).size;if(lines>2)B.push('超過兩行 '+nm(b));const cx=(Math.min(...rs.map(q=>q.left))+Math.max(...rs.map(q=>q.right)))/2,cy=(Math.min(...rs.map(q=>q.top))+Math.max(...rs.map(q=>q.bottom)))/2;if(Math.abs(cx-(r.left+r.right)/2)>2||Math.abs(cy-(r.top+r.bottom)/2)>2.5)B.push('沒置中 '+nm(b))}}}
for(const g of s.querySelectorAll('.btns,.seg,.pal,#nav')){const L=[...g.children].map(x=>x.getBoundingClientRect()).filter(r=>r.width);const rows={};L.forEach(r=>(rows[Math.round(r.top)]=rows[Math.round(r.top)]||[]).push(r));for(const k in rows){const w=rows[k].map(r=>r.width),h=rows[k].map(r=>r.height);if(Math.max(...w)-Math.min(...w)>1||Math.max(...h)-Math.min(...h)>1)B.push('同列不等寬高 '+nm(g))}}}
const d=top&&top.querySelector('.sheet,.dlg');if(d){const r=d.getBoundingClientRect();if(r.top<-1||r.bottom>H+1)B.push('面板超出畫面')}
for(const s of document.querySelectorAll('.page.on p,.lay .body p,.sheet .shB p')){const lh=parseFloat(getComputedStyle(s).lineHeight),n=Math.round(s.getBoundingClientRect().height/lh);if(n>2&&s.closest('.page'))B.push('說明超過兩行 '+n+' '+nm(s))}
return[...new Set(B)]}"""
# 假的人物資料：特徵點由平均頭模投影，照片是色塊，不用任何真人照片
FAKE = """async()=>{const m=await HD.load(),lm=Array.from({length:478},()=>[.5,.5,0]);for(let i=0;i<m.lm.length;i++)lm[m.lm[i]]=[.5+m.ref[i*3]*3,.5-(m.ref[i*3+1]-.27)*2.25,-m.ref[i*3+2]*3];const c=document.createElement('canvas');c.width=900;c.height=1200;const g=c.getContext('2d');g.fillStyle='#b9ab95';g.fillRect(0,0,900,1200);g.fillStyle='#d9a98a';g.beginPath();g.ellipse(450,590,190,270,0,0,7);g.fill();const b=await new Promise(r=>c.toBlob(r,'image/jpeg'));for(const s of SHOTS)await IDB.put('ph:x:'+s.k,{b,w:900,h:1200,lm:s.yaw!=null?lm:null,asp:.75,q:{},at:1,warn:s.k=='l45'?'臉轉正，看著鏡頭。':''});await IDB.put('hd:x',{adj:{back:5},tape:{round:56.5,over:31},hair:{thick:1},hairY:.2});await HU.solve('x',await IDB.get('hd:x'));await HU.load();await HU.draw();await new Promise(r=>setTimeout(r,250))}"""
bad = 0; n = 0
with sync_playwright() as pw:
    b = chrome(pw)
    for (w, h) in [tuple(map(int, x.split('x'))) for x in (sys.argv[2] if len(sys.argv) > 2 else '360x780,780x360,412x915,820x1180').split(',')]:
        for scale in (90, 100, 115, 130):
            for dark in (0, 1):
                for skin in ('d3', 'flat'):
                    p = ctx(b, w, h, dark=dark, ver=V, lst=apks(['1.0.1', '1.0.0']), dpr=2)
                    p.evaluate(f"S.scale={scale};S.skin='{skin}';S.sound=false;Ppl.L.push({{id:'x',name:'名字很長的測試人物王小明',c:2}});Ppl.cur='x';applyTheme();drawTop()")
                    p.evaluate(FAKE)
                    steps = [(k, f"go('{k}')") for k in ('Head', 'Book', 'Try', 'Ana', 'Card', 'Set')] + [('Col', "Bk.mode='c';go('Book');Bk.draw()"), ('BkS', "Bk.mode='s';go('Head');go('Book')")]
                    steps += [(k, f"ACT['{k}']()") for k in ('photos', 'facea', 'adj', 'tape', 'color', 'hair', 'headhelp', 'who', 'look', 'share', 'help', 'priv', 'lic', 'notes', 'speed', 'pwa')] + [('video', 'VID.open()'), ('vcam', 'Cam.open(0,true)'), ('scan', 'Scan.open()'), ('rep', "HU.rec.scan={n:42,sil:42,side:4,move:2.8,rms:1.4,r0:5.7};Scan.report();delete HU.rec.scan"), ('book', "Bk.open('hush-cut')"), ('book2', "Bk.open('burst-fade')"), ('toc', "Bk.open('contour-bob');BK.i=1;BK.rest()"), ('det', "Bk.detail('burst-fade')"), ('gen', "Gen.sheet('soft-wolf')"), ('gen1', "Gen.sheet('soft-wolf');document.querySelector('[data-m=one]').click()"), ('gover', 'Gen.over()'), ('trend', 'Trend.sheet()'), ('bkfil', 'Bk.filter()'), ('bksrc', 'Bk.src()'), ('cd', "CB.detail('巧克力棕')"), ('cbase', 'CB.setBase()'), ('chelp', 'CB.help()'), ('chk', 'HU.check()'), ('one', 'HU.one(0,()=>{})'), ('empty', "HU.rec={adj:{},tape:{},hair:{}};go('Book');go('Head')"), ('cam', "navigator.mediaDevices.getUserMedia=()=>new Promise(()=>{});Cam.open(3)"), ('camx', "Cam.close()"), ('all', 'Upd.all()'), ('upd', 'Upd.check(true)'), ('menu', "Ppl.menu('x',()=>{})"), ('add', "Ppl.add()"), ('need', "window.__can=false;Upd.install('u','1.0.1')"), ('prog', "window.__can=true;Upd.install('u','1.0.1');Upd.onApk({state:'download',pct:.4,msg:'0.6／1.5 MB'})"), ('err', "Upd.onApk({state:'error',msg:'下載不完整'})"), ('wipe', 'wipe()')]
                    for k, js in steps:
                        p.evaluate("if(Cam.el)Cam.close();while(layers.length)layers[0].close();document.querySelectorAll('.lay').forEach(x=>x.remove())"); p.evaluate('()=>{' + js + '}'); p.wait_for_timeout(330 if len(k) != 4 or k not in ('Head', 'Book', 'Card') else 230)
                        if k in ('facea', 'color', 'photos', 'one'): p.wait_for_timeout(450)
                        L = p.evaluate(CHK); n += 1
                        if L: bad += len(L); print(w, h, scale, dark, skin, k, L[:5])
                        if (scale, skin) in ((130, 'd3'), (100, 'd3')) and w in (360, 780): p.wait_for_timeout(500 if k in ('Head', 'adj', 'facea', 'color', 'scan', 'rep', 'video', 'vcam', 'book', 'gen1', 'cd', 'trend', 'gover') else 0); p.screenshot(path=f'{OUT}/{w}_{scale}_{dark}_{k}.png')
                    if p.errs: bad += 1; print('JS 錯誤', p.errs[:3])
                    p.context.close()
    b.close()
print('檢查', n, '個畫面，問題', bad); sys.exit(bool(bad))
