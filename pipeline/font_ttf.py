"""Gộp font woff2 (tách latin / latin-ext / tiếng Việt) thành .ttf để gắn phụ đề bằng ffmpeg.
usage: python3 font_ttf.py <.cache/fonts>"""
import os, sys, tempfile
from fontTools.merge import Merger
from fontTools.ttLib import TTFont

G = sys.argv[1]; R = os.path.join(G, "ttf"); os.makedirs(R, exist_ok=True)
for pkg, w, ten in [("be-vietnam-pro", 700, "BeVietnamPro-Bold"), ("oswald", 700, "Oswald-Bold"), ("patrick-hand", 400, "PatrickHand-Regular")]:
    out = os.path.join(R, ten + ".ttf")
    if os.path.exists(out): continue
    with tempfile.TemporaryDirectory() as t:
        fs = []
        for s in ("latin", "latin-ext", "vietnamese"):
            f = TTFont(os.path.join(G, f"_fontsource_{pkg}", "package", "files", f"{pkg}-{s}-{w}-normal.woff2")); f.flavor = None
            for b in ("GSUB", "GPOS", "GDEF", "fpgm", "prep", "cvt ", "gasp", "STAT", "DSIG"):
                if b in f: del f[b]
            fs.append(os.path.join(t, s + ".ttf")); f.save(fs[-1])
        Merger().merge(fs).save(out)
