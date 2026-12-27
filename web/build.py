#!/usr/bin/env python3
"""組合單檔網頁：python3 web/build.py → web/dist/，並複製到 APK 的 assets"""
import os, shutil, json, subprocess, tempfile
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..')
R = lambda *p: open(os.path.join(here, *p), encoding='utf-8').read()
ver = open(os.path.join(root, 'VERSION')).read().strip(); cfg = json.load(open(os.path.join(root, 'app.json'), encoding='utf-8'))
notes = [x.strip() for x in open(os.path.join(root, 'RELEASE_NOTES.txt'), encoding='utf-8') if x.strip()]
app = '\n'.join(R('parts', n + '.js') for n in ['a_core', 'b_icons', 'c_people', 'g_head', 'h_view', 'i_cam', 'j_headui', 'k_color', 'l_real', 'm_scan', 'n_video', 'v_hair3', 'o_draw', 'p_data', 'q_view', 'r_gen', 's_flip', 't_book', 'u_color', 'w_dye', 'x_try', 'y_ref', 'z_ana', 'd_pages', 'e_update', 'f_settings'])
for k, v in {'__VER__': ver, '__NAME__': cfg['name'], '__REPO__': cfg['repo'], '__LOOK__': R('look.json'), '__HAIR__': R('data', 'hairstyles.json'), '__NOTES__': json.dumps(notes, ensure_ascii=False)}.items(): app = app.replace(k, v)
assert '</script' not in app.lower() and f"APP_VERSION = '{ver}'" in app
desc = 'AI 髮型髮色 App：先試再剪。'
html = f'''<!DOCTYPE html>
<html lang="zh-Hant" data-theme="light" data-face="d3">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover,user-scalable=no">
<meta name="theme-color" content="#efe5d3">
<title>{cfg['name']}</title>
<meta name="description" content="{desc}">
<meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="{cfg['name']}">
<link rel="icon" href="icon-192.png"><link rel="apple-touch-icon" href="icon-180.png"><link rel="manifest" href="manifest.webmanifest">
<style>{R('base.css')}</style>
</head>
{R('shell.html')}<script>{R('vendor', 'qrgen.js')}</script>
<script>{app}</script>
</body>
</html>
'''
man = json.dumps({'id': './', 'name': cfg['name'], 'short_name': cfg['name'], 'description': desc, 'lang': 'zh-Hant', 'scope': './', 'start_url': './', 'display': 'standalone', 'background_color': '#efe5d3', 'theme_color': '#efe5d3', 'icons': [{'src': f'icon-{s}.png', 'sizes': f'{s}x{s}', 'type': 'image/png'} for s in (192, 512)] + [{'src': 'icon-mask.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'maskable'}]}, ensure_ascii=False)
for d in (os.path.join(here, 'dist'), os.path.join(root, 'app', 'src', 'main', 'assets')):
    os.makedirs(d, exist_ok=True); open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(html); open(os.path.join(d, 'manifest.webmanifest'), 'w', encoding='utf-8').write(man)
    for n in ('icon-180.png', 'icon-192.png'): shutil.copy(os.path.join(here, n), d)
    shutil.copytree(os.path.join(here, 'm'), os.path.join(d, 'm'), dirs_exist_ok=True); shutil.copytree(os.path.join(here, 'r'), os.path.join(d, 'r'), dirs_exist_ok=True)
for n in ('icon-512.png', 'icon-mask.png', 'sw.js'): shutil.copy(os.path.join(here, n), os.path.join(here, 'dist'))
if shutil.which('node'):
    with tempfile.NamedTemporaryFile('w', suffix='.js', encoding='utf-8') as t: t.write(app); t.flush(); r = subprocess.run(['node', '--check', t.name], capture_output=True, text=True)
    if r.returncode: raise SystemExit('語法錯誤：' + r.stderr[:600])
print(f'built v{ver}  {len(html)} chars')
