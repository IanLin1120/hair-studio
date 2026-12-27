"""相機不可以卡住：錄影後再拍照、臉部模型沒回應、檔案讀不到、取消選檔"""
import sys, os, base64, http.server, threading, functools, re
from playwright.sync_api import sync_playwright
from harness import MOCK, root
FACE, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True); F = []
def ok(n, c): F.append(n) if not c else None; print('OK ' if c else 'XX ', n, flush=True)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8171), functools.partial(H, directory=os.environ.get('DIST') or os.path.join(root, 'web', 'dist'))); srv.daemon_threads = True; threading.Thread(target=srv.serve_forever, daemon=True).start()
b64 = base64.b64encode(open(FACE, 'rb').read()).decode()
CAM = """(()=>{const im=new Image();im.src='data:image/png;base64,%s';const c=document.createElement('canvas');c.width=960;c.height=1280;const d=()=>{const g=c.getContext('2d'),w=960*.75,h=w*im.height/im.width;g.fillStyle='#999';g.fillRect(0,0,960,1280);if(im.width)g.drawImage(im,(960-w)/2,(1280-h)/2-30,w,h)};setInterval(d,60);navigator.mediaDevices.getUserMedia=async()=>{await im.decode();d();return c.captureStream(15)}})();""" % b64
MSG = "document.querySelector('.cam .cm')?.textContent||''"
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/opt/google/chrome/chrome', args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    def new(block=None, init=''):
        c = b.new_context(viewport={'width': 360, 'height': 780}, device_scale_factor=2, has_touch=True, is_mobile=True); c.add_init_script(MOCK % '"9.9.9"'); c.add_init_script(CAM); init and c.add_init_script(init); p = c.new_page(); p.errs = []; p.on('pageerror', lambda e: p.errs.append(str(e))); p.set_default_timeout(45000)
        if block: p.route(re.compile(block), lambda r: r.abort())
        p.goto('http://127.0.0.1:8171/'); p.wait_for_selector('html[data-ready]'); p.evaluate("S.camSay=false;S.camAuto=false"); return p
    live = lambda p: p.wait_for_function("(()=>{const t=" + MSG + ";return t&&!/準備|啟動|第一次/.test(t)})()")
    shot = lambda p, n: p.screenshot(path=f'{OUT}/{n}.png')
    # 1 錄影完成後再拍照
    p = new(); p.evaluate("VID.make=async()=>{};Cam.face='user';Cam.open(0,true)"); live(p); shot(p, 'video'); p.locator('[data-c=rec]').tap(); p.wait_for_function("Cam.vid&&Cam.vid.on"); p.wait_for_function("Cam.vid.B[3]"); ok('錄影可以開始並取到正面', True); p.evaluate("VID.finish()"); p.wait_for_timeout(300)
    p.evaluate("Cam.open(0,false)"); live(p); ok('錄影後再開拍照：檢查有在跑', True); shot(p, 'photo'); p.locator('[data-c=snap]').tap(); p.wait_for_selector('.dlg .shot'); ok('錄影後再開拍照：可以拍', True); shot(p, 'snap'); p.evaluate("layers.at(-1).close(true);Cam.close();Cam.open(0,true)"); live(p); p.locator('[data-c=rec]').tap(); ok('拍照後再錄影', p.evaluate("Cam.vid.on")); ok('用的是主要模型', not p.evaluate("FM.alt")); ok('無錯誤', not p.errs)
    ok('狀態列跟著變深', ['setBars', '#14100c'] == p.evaluate("(__log.filter(x=>x[0]=='setBars').at(-1)||[]).slice(0,2)")); p.evaluate("Cam.close()")
    # 2 相機裡選相簿後取消
    p.evaluate("Cam.open(0,false)"); live(p); p.evaluate("HTMLInputElement.prototype.click=()=>{};void Cam.act('pick')"); p.wait_for_timeout(200); ok('選檔中先暫停', p.evaluate("Cam.hold")); p.evaluate("__noFile()"); p.wait_for_timeout(300); ok('取消選檔後恢復', not p.evaluate("Cam.hold")); p.context.close()
    # 3 主要模型永遠沒回應 → 換備援
    for n, blk, ini in (('沒有回應', None, "addEventListener('load',()=>{const t=setInterval(()=>{if(window.FaceMesh&&!FaceMesh.__x){FaceMesh.__x=1;FaceMesh.prototype.send=()=>new Promise(()=>{});FaceMesh.prototype.initialize=async()=>{};clearInterval(t)}},5)})"), ('檔案讀不到', r'/m/fm/', '')):
        p = new(blk, ini); p.evaluate("Cam.open(0,false)"); live(p); ok(n + '：自動換備援模型', p.evaluate("FM.alt&&!!FM.g")); ok(n + '：備援找得到臉', '找不到臉' not in p.evaluate(MSG)); print('  ', p.evaluate(MSG), '|', p.evaluate('FM.why')); p.locator('[data-c=snap]').tap(); p.wait_for_selector('.dlg .shot'); ok(n + '：可以拍並算出頭模', p.evaluate("(async()=>!!(await IDB.get('hd:'+Ppl.cur)).fit)()")); p.evaluate("layers.at(-1).close(true);Cam.close();Cam.open(0,true)"); live(p); p.locator('[data-c=rec]').tap(); p.wait_for_function("Cam.vid.B[3]"); ok(n + '：可以錄影', True); p.context.close()
    # 4 兩套都不能用 → 仍可手動拍
    p = new(r'/m/(fm|hr)/'); p.evaluate("Cam.open(0,false)"); p.wait_for_function("/沒有啟動/.test(" + MSG + ")"); ok('都不能用：有說明', True); p.locator('[data-c=snap]').tap(); p.wait_for_selector('.dlg .shot'); ok('都不能用：仍可手動拍', True); shot(p, 'none'); p.context.close()
    # 5 兩套模型的特徵點差多少
    p = new(); r = p.evaluate("""async()=>{const im=new Image();im.src='data:image/png;base64,%s';await im.decode();const c=document.createElement('canvas');c.width=im.width;c.height=im.height;c.getContext('2d').drawImage(im,0,0);const a=await FM.run(c,true);FM.alt=true;const b=await FM.run(c,true),h=Math.abs(a[152][1]-a[10][1])*c.height;let s=0;for(let i=0;i<468;i++)s+=Math.hypot((a[i][0]-b[i][0])*c.width,(a[i][1]-b[i][1])*c.height);return[a.length,b.length,s/468/h*100]}""" % b64); print('  兩套差異（臉高 %）', r); ok('兩套特徵點一致（平均差小於臉高 2%）', r[2] < 2 and r[0] == r[1]); p.context.close(); b.close()
print('失敗', F); sys.exit(bool(F))
