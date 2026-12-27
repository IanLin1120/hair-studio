#!/usr/bin/env python3
"""把簽好的 APK 放進 GitHub Pages 內容：python3 tools/publish.py <apk>。更新 apks.json、version.json、網頁版"""
import json, os, shutil, sys, datetime, hashlib
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); os.chdir(root)
KEEP = 12   # 網站保留的版本數
ver = open('VERSION').read().strip(); name = f'HairStudio_v{ver}.apk'; src = sys.argv[1]; notes = open('RELEASE_NOTES.txt', encoding='utf-8').read().strip()
code = sum(int(x) * k for x, k in zip(ver.split('.'), (10000, 100, 1)))
def load(p, d):
    try: return json.load(open(p, encoding='utf-8'))
    except FileNotFoundError: return d
L = load('apks.json', [])
key = lambda x: [int(n) for n in x['v'].split('.')]
if L and key(L[0]) > key({'v': ver}): raise SystemExit(f'版本號不能倒退：目前最新是 v{L[0]["v"]}')
os.makedirs('apk', exist_ok=True); shutil.copy(src, 'apk/' + name); data = open('apk/' + name, 'rb').read()
L = [x for x in L if x['v'] != ver] + [{'v': ver, 'file': name, 'date': datetime.date.today().isoformat(), 'size': len(data), 'sha256': hashlib.sha256(data).hexdigest(), 'notes': notes}]
L.sort(key=key, reverse=True)
for x in L[KEEP:]:
    if os.path.exists('apk/' + x['file']): os.remove('apk/' + x['file'])
json.dump(L[:KEEP], open('apks.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump({'app': ver, 'apk': code, 'notes': notes}, open('version.json', 'w', encoding='utf-8'), ensure_ascii=False)
shutil.copytree('web/dist', '.', dirs_exist_ok=True)
shutil.copy('web/data/hairstyles.json', 'hairstyles.json')   # App 會自動抓新版髮型資料
open('.nojekyll', 'w').close(); print('published', name, len(data))
