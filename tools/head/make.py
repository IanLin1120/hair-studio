#!/usr/bin/env python3
"""把 Google GNM Head 3.0 轉成手機用的精簡檔：python3 tools/head/make.py gnm_head.npz → web/m/head.bin
只留外皮與眼球、前 40 個頭型主成分（int8）。
模型：github.com/google/GNM 提交 62a1406 的 gnm/shape/data/versions/v3_0/gnm_head.npz（Apache-2.0）
臉部對應點：github.com/google/xrblocks 的 FaceCorrespondence.js（Apache-2.0，源自 edualvarado/gnm-webcam-puppet）"""
import sys, os, re, json, base64, struct, numpy as np
here = os.path.dirname(os.path.abspath(__file__)); z = np.load(sys.argv[1], allow_pickle=False); K = 40
g = {str(n): z['vertex_groups'][i] > .5 for i, n in enumerate(z['vertex_group_names'])}
V = z['template_vertex_positions']; T = z['triangles']; B = z['vertex_identity_basis'][:K]
s = open(os.path.join(here, 'FaceCorrespondence.js')).read(); raw = base64.b64decode(re.search(r"PACKED =\s*'([^']+)'", s).group(1)); n = int(re.search(r'COUNT = (\d+)', s).group(1))
ref = np.frombuffer(raw, '<f4', n * 3); lm = np.frombuffer(raw, '<u2', n, n * 12); vx = np.frombuffer(raw, '<u2', n, n * 14); rig = np.frombuffer(raw, 'u1', n, n * 16)
keep = (g['skin'] & ~g['mouth_sock'] & ~g['eye_sockets']) | g['skin_exterior'] | g['eye_exteriors']; keep[vx] = True   # 留著鼻孔內側，才不會透光
ids = np.flatnonzero(keep); mp = np.full(len(V), -1); mp[ids] = np.arange(len(ids)); t = mp[T]; t = t[(t >= 0).all(1)]
eye = (g['eyes'])[ids]; kind = np.where(eye, 1, 0); 
for e in ('left_eye', 'right_eye'):   # 角膜蓋住虹膜，直接把眼球正前方的點當成眼珠
    w = g[e][ids]; P = V[ids][w]; c = P.mean(0); d = (P - c); f = np.linalg.norm(d, axis=1); j = np.flatnonzero(w); kind[j[d[:, 2] / f > .87]] = 2
kind[g['ears'][ids] & (kind == 0)] = 3
b = B[:, ids].reshape(K, -1); sc = np.abs(b).max(1) / 127; q = np.round(b / sc[:, None]).astype('i1')
parts = [('pos', V[ids].astype('<f4')), ('ref', ref.astype('<f4')), ('scale', sc.astype('<f4')), ('tri', t.astype('<u2')), ('lm', lm.astype('<u2')), ('lv', mp[vx].astype('<u2')), ('basis', q), ('rig', rig), ('kind', kind.astype('u1'))]
head = {'k': K, 'n': len(ids), 'src': 'GNM Head 3.0, Google, Apache-2.0', 'a': {}}; body = b''
for k, a in parts: head['a'][k] = [len(body), a.size, a.dtype.str[1:]]; body += a.tobytes(); body += b'\0' * (-len(body) % 4)
h = json.dumps(head).encode(); h += b' ' * (-len(h) % 4); out = os.path.join(here, '..', '..', 'web', 'm', 'head.bin'); open(out, 'wb').write(struct.pack('<I', len(h)) + h + body)
print('verts', len(ids), 'tris', len(t), 'bytes', os.path.getsize(out), 'quant err mm', np.abs(q * sc[:, None] - b).max() * 1000)
