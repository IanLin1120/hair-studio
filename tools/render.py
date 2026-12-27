#!/usr/bin/env python3
"""把 58 款髮型算成示意圖（主圖＋六個角度）：python3 tools/render.py [款式 id,...] → web/r/"""
import sys, os, io, base64; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'test'))
from harness import *
from PIL import Image
V = {'main': (.52, .05), 'front': (0, .04), 'l45': (.785, .04), 'left': (1.571, .04), 'right': (-1.571, .04), 'back': (3.1416, .04), 'top': (0, 1.3)}
out = os.path.join(root, 'web', 'r'); os.makedirs(out, exist_ok=True); tot = 0
with sync_playwright() as pw:
    b = chrome(pw); p = ctx(b, 420, 560, dpr=2); p.evaluate("(async()=>{HV.stop();const d=document.createElement('div');d.id='zz';d.style='position:fixed;inset:0;z-index:99';document.body.append(d);await HV.mount(d);HV.r.setClearColor('#efe6d6',1);HV.est=false;HV.size();window.PP={f:HD.build(HV.m,HR.face('f'),{}),m:HD.build(HV.m,HR.face('m'),{})}})()"); p.wait_for_timeout(600)
    ids = sys.argv[1].split(',') if len(sys.argv) > 1 else p.evaluate("DB.S.map(s=>s.id)")
    for i in ids:
        p.evaluate(f"(()=>{{const s=DB.get('{i}'),P=PP[s.g==='m'?'m':'f'];HV.set(P);HV.hair(s,P,{{q:2.2}},[s.hx])}})()")
        for v, (y, t) in V.items():
            u = p.evaluate(f"(()=>{{cancelAnimationFrame(HV.af);HV.af=0;HV.yaw={y};HV.pit={t};HV.zoom={1.02 if v != 'top' else 1.15};HV.draw();cancelAnimationFrame(HV.af);HV.af=0;HV.place();HV.r.render(HV.sc,HV.cam);return HV.r.domElement.toDataURL('image/png')}})()"); im = Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGB').resize((420, 560) if v in ('main', 'front') else (330, 440), Image.LANCZOS); f = os.path.join(out, f'{i}-{v}.webp'); im.save(f, 'WEBP', quality=78 if v in ('main', 'front') else 72, method=6); tot += os.path.getsize(f)
    print(len(ids), '款', round(tot / 1e6, 2), 'MB', p.errs[:2]); b.close()
