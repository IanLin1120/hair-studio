"""測試共用：模擬原生 NB 與 GitHub Pages"""
import json, os
from playwright.sync_api import sync_playwright
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
HTML = open(os.path.join(root, 'web', 'dist', 'index.html'), encoding='utf-8').read()
MOCK = """window.__log=[];window.NB=new Proxy({version:()=>%s,canInstall:()=>window.__can!==false,arState:()=>window.__ar||'ok',setLook:i=>{__log.push(['setLook',i]);return true},shareImg:(b,n,t,s)=>{__log.push(['shareImg',b.length,n,s]);return true},display:()=>'{"now":120,"max":120,"model":"TEST","sdk":35,"save":false}'},{get:(o,k)=>o[k]||((...a)=>{__log.push([k,...a])})});"""
V = {'app': '1.0.1', 'apk': 10001, 'notes': '測試更新一\n測試更新二'}
def apks(vs): return [{'v': v, 'file': f'HairStudio_v{v}.apk', 'date': '2026-12-27', 'size': 1500000, 'notes': '說明一\n說明二'} for v in vs]
def local(r):
    n = r.request.url.split('?')[0].split('app.local/')[1] or 'index.html'; f = os.path.join(root, 'web', 'dist', n)
    return r.fulfill(path=f, content_type='text/html' if n.endswith('html') else 'application/javascript' if n.endswith('.js') else 'application/octet-stream') if os.path.isfile(f) else r.fulfill(status=404, body='')
def ctx(b, w=360, h=780, app='1.0.0', ver=None, lst=None, dark=False, down=False, **k):
    c = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=k.pop('dpr', 2), has_touch=True, is_mobile=True, color_scheme='dark' if dark else 'light')
    if app: c.add_init_script(MOCK % json.dumps(app))
    def pages(r):
        u = r.request.url.split('?')[0]
        if down: return r.abort()
        if u.endswith('version.json') and ver: return r.fulfill(json=ver, headers={'access-control-allow-origin': '*'})
        if u.endswith('apks.json') and lst: return r.fulfill(json=lst, headers={'access-control-allow-origin': '*'})
        return r.fulfill(status=404, body='', headers={'access-control-allow-origin': '*'})
    c.route('https://ianlin1120.github.io/**', pages); c.route('https://app.local/**', local)
    p = c.new_page(); p.errs = []; p.on('pageerror', lambda e: p.errs.append(str(e))); p.goto('https://app.local/index.html'); p.wait_for_selector('html[data-ready]'); return p
def chrome(pw): return pw.chromium.launch(executable_path='/opt/google/chrome/chrome', args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
