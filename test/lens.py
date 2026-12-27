"""鏡頭選擇：模擬一支會先給長焦的手機，確認最後用的是主鏡頭、1 倍、預覽不裁切"""
import sys, os
from harness import *
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/lens'; os.makedirs(OUT, exist_ok=True); F = []
def ok(n, c): print('OK ' if c else 'XX ', n); c or F.append(n)
CAM = """(()=>{localStorage.camTest='1';window.__open=[];window.__z=[];window.__alive=0;const L=%s;const mk=d=>{const c=document.createElement('canvas');c.width=960;c.height=1280;const g=c.getContext('2d');const dr=()=>{g.fillStyle=d.col;g.fillRect(0,0,960,1280);g.strokeStyle='#fff';g.lineWidth=16;g.strokeRect(8,8,944,1264);g.fillStyle='#fff';g.font='70px sans-serif';g.fillText(d.label,60,640)};dr();setInterval(dr,60);const s=c.captureStream(15),t=s.getVideoTracks()[0];let z=d.z0||1;__alive++;const st=t.stop.bind(t);t.stop=()=>{__alive--;st()};Object.defineProperty(t,'label',{value:d.label});t.getSettings=()=>({deviceId:d.deviceId,zoom:z});t.getCapabilities=()=>({zoom:{min:.6,max:10}});t.applyConstraints=async c=>{const q=c.advanced&&c.advanced[0];if(q&&q.zoom){z=q.zoom;__z.push(z)}};return s};
navigator.mediaDevices.enumerateDevices=async()=>L.map(d=>({kind:'videoinput',deviceId:d.deviceId,label:d.label}));navigator.mediaDevices.getUserMedia=async q=>{const v=q.video,d=v.deviceId?L.find(x=>x.deviceId===v.deviceId.exact):v.facingMode.ideal==='user'?L.find(x=>/front/.test(x.label)):L.find(x=>/back/i.test(x.label));__open.push(d.label);return mk(d)}})();"""
T, U, M, FR = [{'deviceId': i, 'label': l, 'col': c, 'z0': z} for i, l, c, z in (('t', 'camera2 3, facing back', '#822', 1), ('u', 'camera2 2, facing back', '#282', 1), ('m', 'camera2 0, facing back', '#246', 2), ('f', 'camera2 1, facing front', '#555', 1))]
INFO = {'main': '0', 'back': .72, 'front': .7, 'list': [{'id': '0', 'k': 'back', 'eq': 24.3, 'v': .72}, {'id': '1', 'k': 'front', 'eq': 22, 'v': .7}, {'id': '2', 'k': 'back', 'eq': 15.8, 'v': .45}, {'id': '3', 'k': 'back', 'eq': 80.4, 'v': 2.2}]}
with sync_playwright() as pw:
    b = chrome(pw)
    def run(name, L, info, w=360, h=780, vid=False):
        p = ctx(b, w, h); p.evaluate(CAM % json.dumps(L)); p.evaluate("i=>{Cam.fv=i;S.camLens=2}", info); p.evaluate(f"Cam.open(0,{str(vid).lower()})"); p.wait_for_function("Cam.st&&document.querySelector('.ln2').textContent"); p.wait_for_timeout(300)
        r = p.evaluate("(()=>{const v=Cam.v.getBoundingClientRect(),q=s=>document.querySelector(s).getBoundingClientRect();return{lab:Cam.tk.label,z:Cam.z,t:document.querySelector('.ln2').textContent,open:__open,alive:__alive,asp:v.width/v.height,src:Cam.v.videoWidth/Cam.v.videoHeight,w:v.width,in:v.top>=q('.ct').bottom-1&&(v.bottom<=q('.cb').top+1||v.right<=q('.cb').left+1)}})()"); p.screenshot(path=f'{OUT}/{name}.png'); print(name, r); return p, r
    for vid in (False, True):
        n = '錄影' if vid else '拍照'
        p, r = run('v' if vid else 'p', [T, U, M, FR], INFO, vid=vid); ok(n + '：先給長焦也會換成主鏡頭', 'camera2 0' in r['lab']); ok(n + '：倍率拉回 1 倍，不記住舊的 2 倍', r['z'] == 1); ok(n + '：顯示約 24 毫米', '主鏡頭' in r['t'] and '24' in r['t']); ok(n + '：長焦已關閉', r['alive'] == 1); ok(n + '：預覽沒有裁切', abs(r['asp'] - r['src']) < .01 and r['in'] and r['w'] > 355)
        if not vid:
            p.locator('[data-c=zoom]').tap(); p.wait_for_timeout(200); ok('可以手動切 2 倍', p.evaluate("Cam.z") == 2); p.evaluate("Cam.close();Cam.open(0)"); p.wait_for_function("Cam.st&&Cam.z===1"); ok('重開回到 1 倍', True)
        p.evaluate("Cam.act('flip')"); p.wait_for_timeout(600); ok(n + '：前鏡頭', 'front' in p.evaluate("Cam.tk.label") and '前鏡頭' in p.inner_text('.ln2')); ok('無錯誤', not p.errs)
    p, r = run('land', [T, U, M, FR], INFO, 780, 360); ok('橫向不壓到按鈕', r['in'])
    p, r = run('web', [T, M, FR], {}); ok('讀不到焦段時用 0 號鏡頭', 'camera2 0' in r['lab'])
    p, r = run('one', [dict(M, label='Back Camera')], {}); ok('只有一顆也能開', len(r['open']) == 1)
    b.close()
print('失敗', F); sys.exit(bool(F))
