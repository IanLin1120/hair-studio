#!/usr/bin/env python3
"""7 款 App 圖示：向量繪製（tools/icons/*.svg），再用 Chrome 轉成 PNG／WebP。全部是自製圖形"""
import math, os, random, sys, base64
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..'); out = os.path.join(here, 'icons'); os.makedirs(out, exist_ok=True)
NAMES = ['墨髮流光', '剪影銀梳', '圓鏡晨光', '栗色長浪', '丸子暮色', '染刷三色', '髮旋金環']
def wrap(defs, body, bg):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{bg[0]}"/><stop offset="1" stop-color="{bg[1]}"/></linearGradient>
<filter id="paper" x="0" y="0" width="1" height="1"><feTurbulence type="fractalNoise" baseFrequency=".7" numOctaves="3" seed="4"/><feColorMatrix values="0 0 0 0 .25  0 0 0 0 .16  0 0 0 0 .08  0 0 0 .55 -.2"/></filter>
<filter id="sh" x="-.3" y="-.3" width="1.6" height="1.6"><feDropShadow dx="0" dy="7" stdDeviation="8" flood-color="#1d0f05" flood-opacity=".32"/></filter>{defs}</defs>
<rect width="512" height="512" fill="url(#bg)"/>{body}<rect width="512" height="512" filter="url(#paper)" opacity=".3"/></svg>'''
def mix(a, b, t):
    A = [int(a[i:i+2], 16) for i in (1, 3, 5)]; B = [int(b[i:i+2], 16) for i in (1, 3, 5)]
    return '#%02x%02x%02x' % tuple(round(x + (y - x) * t) for x, y in zip(A, B))
def strands(f, n, c, w=5, seed=1):
    """n 條髮絲；f(t) 回傳路徑，顏色在 c 之間變化"""
    r = random.Random(seed); L = []
    for i in range(n):
        t = i / (n - 1); k = (math.sin(t * math.pi * 3 + .6) + 1) / 2 * .75 + r.random() * .25
        L.append(f'<path d="{f(t)}" fill="none" stroke="{mix(c[0], c[1], k)}" stroke-width="{w * (.75 + r.random() * .6):.1f}" stroke-linecap="round"/>')
    return ''.join(L)
P = lambda *a: ' '.join(x if isinstance(x, str) else f'{x:.1f}' for x in a)
I = []
# 1 墨髮流光：一束髮絲由右上流到左下，收在髮尾
f = lambda t: P('M', 372 + 74 * t, 64 + 40 * t, 'C', 230 + 120 * t, 120 + 70 * t, 330 + 90 * t, 250 + 20 * t, 208 + 128 * t, 318 + 24 * t, 'S', 118 + 56 * t, 392 + 16 * t, 104 + 26 * t, 448)
I.append(wrap('', '<g filter="url(#sh)">' + strands(f, 44, ('#17130f', '#6a5644'), 6) + '</g><path d="M246 236C300 252 352 270 402 270" fill="none" stroke="#b4532f" stroke-width="17" stroke-linecap="round"/><path d="M250 232C302 246 352 263 398 263" fill="none" stroke="#e39a6c" stroke-width="4" stroke-linecap="round"/>', ('#f7eedd', '#dcc7a2')))
# 2 剪影銀梳：張開的剪刀，背後一把扁梳
teeth = ''.join(f'<rect x="{96 + i * 21.6:.1f}" y="150" width="9" height="104" rx="4.5" fill="#c79a6f"/>' for i in range(15))
def blade(m): return f'<g transform="translate(256 262) scale({m} 1) rotate(19)" filter="url(#sh)"><path d="M-15 24C-19 -60 -15 -150 5 -204 17 -150 19 -60 15 24z" fill="url(#m)"/><path d="M5 -204C7 -150 5 -60 3 24" stroke="#fff" stroke-width="3" fill="none" opacity=".8"/><path d="M0 14C0 60 -4 86 -10 106" stroke="#e6ad7c" stroke-width="21" fill="none" stroke-linecap="round"/><ellipse cx="-22" cy="150" rx="33" ry="42" fill="none" stroke="#e6ad7c" stroke-width="20"/></g>'
I.append(wrap('<linearGradient id="m" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fffaf0"/><stop offset="1" stop-color="#cdbb9c"/></linearGradient>',
 '<g opacity=".5"><rect x="80" y="98" width="352" height="62" rx="18" fill="#c79a6f"/>' + teeth + '</g>' + blade(1) + blade(-1) + '<circle cx="256" cy="262" r="13" fill="#5b3421"/><circle cx="253" cy="259" r="4" fill="#f3d9b8"/>', ('#8a5236', '#40261a')))
# 3 圓鏡晨光：鏡中側臉與短髮
HAIR = 'M322 196C300 190 292 176 290 168 284 200 268 214 262 236 256 262 262 284 252 306 224 330 178 326 160 300 142 262 146 196 178 160 214 122 286 118 318 148 332 162 332 182 322 196Z'
I.append(wrap(f'<linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fffdf6"/><stop offset="1" stop-color="#e9d9bb"/></linearGradient><clipPath id="c"><circle cx="256" cy="226" r="142"/></clipPath><clipPath id="h"><path d="{HAIR}"/></clipPath>',
 '<g filter="url(#sh)"><rect x="240" y="370" width="32" height="96" rx="14" fill="#a97a45"/><circle cx="256" cy="226" r="162" fill="#b98a50"/><circle cx="256" cy="226" r="146" fill="#f1ddb1"/></g><circle cx="256" cy="226" r="142" fill="url(#g)"/><g clip-path="url(#c)"><path d="M212 390V300L250 160 318 168C326 188 326 204 328 214L346 244C348 250 342 254 334 254 338 262 336 268 332 272 334 292 322 304 292 302 288 320 290 350 296 390Z" fill="#e7bd98"/>'
 + f'<path d="{HAIR}" fill="#4a3022"/><g clip-path="url(#h)">' + strands(lambda t: P('M', 322 - 30 * t, 140 + 66 * t, 'C', 260 - 30 * t, 100 + 80 * t, 130 + 110 * t, 150 + 50 * t, 150 + 116 * t, 330), 34, ('#3a261a', '#96633f'), 8, 2) + '</g></g><path d="M134 200C142 160 168 124 206 106" fill="none" stroke="#fff" stroke-width="9" stroke-linecap="round" opacity=".85"/>', ('#7f8c5c', '#4a5636')))
# 4 栗色長浪
f = lambda t: P('M', -20 + 560 * t, -20, 'C', 60 + 480 * t, 90, -60 + 520 * t, 170, 40 + 470 * t, 262, 'S', -30 + 500 * t, 420, 60 + 460 * t, 540)
I.append(wrap('', strands(f, 86, ('#5a2c1c', '#d28a5c'), 9, 3) + '<g filter="url(#sh)"><path d="M150 262h212" stroke="#f7ead2" stroke-width="20" stroke-linecap="round"/><path d="M160 257h180" stroke="#fff" stroke-width="4" stroke-linecap="round"/><circle cx="362" cy="262" r="21" fill="#f7ead2"/></g>', ('#7a3f28', '#4a2115')))
# 5 丸子暮色：丸子頭背影
bun = ''.join(f'<path d="M{256 + 74 * math.cos(a):.1f} {146 + 66 * math.sin(a):.1f}A{74 - k} {66 - k} 0 0 1 {256 + (74 - k) * math.cos(a + 2.4):.1f} {146 + (66 - k) * math.sin(a + 2.4):.1f}" fill="none" stroke="{mix("#2b1b2d", "#8a5a72", (k / 66 + a / 7) % 1)}" stroke-width="8" stroke-linecap="round"/>' for k in range(4, 62, 8) for a in (0, 2.1, 4.2))
I.append(wrap('', '<circle cx="256" cy="250" r="176" fill="#f6c7a0" opacity=".42"/><g filter="url(#sh)"><path d="M212 512V372h88v140z" fill="#e8b996"/><path d="M72 512C84 440 150 424 212 420h88c62 4 128 20 140 92z" fill="#f3e4cf"/><path d="M256 190c74 0 116 50 112 116-3 60-50 98-112 98s-109-38-112-98c-4-66 38-116 112-116z" fill="#33202f"/>'
 + strands(lambda t: P('M', 152 + 208 * t, 330 - 30 * math.sin(t * math.pi), 'Q', 190 + 132 * t, 250, 236 + 40 * t, 196), 34, ('#2b1b2d', '#8a5a72'), 7, 5) + '<ellipse cx="256" cy="146" rx="76" ry="68" fill="#33202f"/>' + bun + '<path d="M206 194q50 24 100 0" stroke="#f0b35e" stroke-width="15" fill="none" stroke-linecap="round"/></g>', ('#d98a78', '#6a4567')))
# 6 染刷三色
def brush(x, rot, col, hi):
    b = ''.join(f'<path d="M{-36 + i * 6.5:.1f} -58Q{(-36 + i * 6.5) * .9:.1f} -120 {(-36 + i * 6.5) * .62:.1f} {-168 + abs(i - 5.5) * 5:.1f}" stroke="{mix(col, hi, (i * 5 % 7) / 7)}" stroke-width="8" stroke-linecap="round" fill="none"/>' for i in range(12))
    return f'<g transform="translate({x} 330) rotate({rot})" filter="url(#sh)">{b}<rect x="-44" y="-68" width="88" height="42" rx="9" fill="#d8b273"/><rect x="-44" y="-56" width="88" height="5" fill="#fff3d6" opacity=".8"/><path d="M-30 -26h60L15 130a15 15 0 0 1-30 0z" fill="#3c2a1f"/></g>'
I.append(wrap('', brush(152, -20, '#5e2430', '#b04a5c') + brush(360, 20, '#8f6d4e', '#e0bf92') + brush(256, 0, '#39465f', '#7f95bb'), ('#f3e6cf', '#cfae83')))
# 7 髮旋金環
def whorl(t):
    a0 = t * 2 * math.pi; pts = []
    for k in range(26):
        r = 12 + k * 14.5; a = a0 + k * .105; pts.append((256 + r * math.cos(a), 256 + r * math.sin(a)))
    return 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in pts)
I.append(wrap('', strands(whorl, 120, ('#1c1715', '#6c4c36'), 9, 7) + '<g fill="none" filter="url(#sh)"><circle cx="256" cy="256" r="150" stroke="#d8a95c" stroke-width="17"/><circle cx="256" cy="256" r="155" stroke="#fbe3b0" stroke-width="3.5"/></g>', ('#2a201a', '#14100d')))
for i, s in enumerate(I): open(os.path.join(out, f'{i}.svg'), 'w', encoding='utf-8').write(s)
from playwright.sync_api import sync_playwright
from PIL import Image
import io, json
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/opt/google/chrome/chrome'); pg = b.new_page(viewport={'width': 512, 'height': 512}); full = []
    for s in I: pg.set_content('<body style="margin:0">' + s.replace('<svg ', '<svg width="512" height="512" style="display:block" ')); full.append(Image.open(io.BytesIO(pg.screenshot())).convert('RGB'))
    b.close()
res = os.path.join(root, 'app', 'src', 'main', 'res', 'drawable-xxxhdpi'); os.makedirs(res, exist_ok=True); L = []
for i, im in enumerate(full):
    # 自適應圖示只有中間 66% 一定看得到：把整張圖縮到 80%，外圍用鏡射延伸補滿
    big = Image.new('RGB', (640, 640)); 
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            t = im.transpose(Image.FLIP_LEFT_RIGHT) if dx else im
            t = t.transpose(Image.FLIP_TOP_BOTTOM) if dy else t
            big.paste(t, (64 + dx * 512, 64 + dy * 512))
    big.resize((432, 432), Image.LANCZOS).save(os.path.join(res, f'ic_full{i}.png'))
    o = io.BytesIO(); im.resize((224, 224), Image.LANCZOS).save(o, 'WEBP', quality=88); L.append([NAMES[i], 'data:image/webp;base64,' + base64.b64encode(o.getvalue()).decode()])
json.dump(L, open(os.path.join(root, 'web', 'look.json'), 'w', encoding='utf-8'), ensure_ascii=False)
for s in (180, 192, 512): full[0].resize((s, s), Image.LANCZOS).save(os.path.join(root, 'web', f'icon-{s}.png'))
Image.open(os.path.join(res, 'ic_full0.png')).resize((512, 512), Image.LANCZOS).save(os.path.join(root, 'web', 'icon-mask.png'))
W = Image.new('RGB', (4 * 300, 600), '#efe5d3')
for i, im in enumerate(full): W.paste(im.resize((280, 280)), (10 + i % 4 * 300, 10 + i // 4 * 300))
W.save('/tmp/icons.png')
