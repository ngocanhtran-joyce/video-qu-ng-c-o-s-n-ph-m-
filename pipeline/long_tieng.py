"""Đọc lời bằng giọng dựng sẵn (VieNeu-TTS v3, Apache-2.0).  pip install vieneu
usage: python3 long_tieng.py <loi_doc.py> <thư mục ra> <tên giọng> [số lần đọc]   -> <giọng>/<đoạn>_<lần>.wav"""
import os, runpy, sys, soundfile as sf
from vieneu import Vieneu
L = runpy.run_path(sys.argv[1])["LOI"]; v = sys.argv[3]; d = f"{sys.argv[2]}/{v.replace(' ', '_')}"; os.makedirs(d, exist_ok=True)
t = Vieneu(); v = next(b for a, b in t.list_preset_voices() if b == v)
for i, (_, _, s) in enumerate(L):
    for k in range(int(sys.argv[4]) if len(sys.argv) > 4 else 1): sf.write(f"{d}/{i:02d}_{k}.wav", t.infer(s, voice=v, temperature=.8), 48000)
print("xong", v, flush=True)
