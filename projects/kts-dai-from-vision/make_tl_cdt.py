import json, sys
out = sys.argv[1]
END = 61.0
V = [[0.3], [4.9], [7.4], [13.2], [19.0], [25.2], [29.2], [37.2], [42.4], [48.3], [55.5]]
S = [
 dict(t0=0.0, t1=1.3, k="vid", a="approach", off=2.2),
 dict(t0=1.3, t1=1.85, k="vid", a="approach", rew=1),
 dict(t0=1.85, t1=2.35, k="vid", a="exc", sp=0.0001, freeze=1),
 dict(t0=2.35, t1=4.6, k="vid", a="exc"),
 dict(t0=4.6, t1=7.1, k="bp", a="p10.jpg", x=1, only=1),
 dict(t0=7.1, t1=9.4, k="vid", a="piles"),
 dict(t0=9.4, t1=11.0, k="fill", a="p01.jpg", z0=1.0, z1=1.1, px=.35),
 dict(t0=11.0, t1=12.0, k="fill", a="p02.jpg", z0=1.08, z1=1.0),
 dict(t0=12.0, t1=13.0, k="fill", a="p03.jpg", z0=1.0, z1=1.08),
 dict(t0=13.0, t1=17.6, k="vid", a="kts1", x=1),
 dict(t0=17.6, t1=19.4, k="fill", a="p04.jpg", z0=1.0, z1=1.08, px=.55),
 dict(t0=19.4, t1=21.4, k="fill", a="p06.jpg", z0=1.08, z1=1.0),
 dict(t0=21.4, t1=25.0, k="vid", a="kts2"),
 dict(t0=25.0, t1=28.6, k="tl", step=0.45, list=["p01.jpg","p03.jpg","p04.jpg","p05.jpg","p06.jpg","p07.jpg","p08.jpg","p10.jpg"], x=1),
 dict(t0=28.6, t1=33.0, k="vid", a="approach"),
 dict(t0=33.0, t1=37.0, k="vid", a="roof"),
 dict(t0=37.0, t1=40.4, k="wipe", at=1.6, A=dict(k="vid", a="rawroom"), B=dict(k="fit", a="p14.jpg"), x=1),
 dict(t0=40.4, t1=43.4, k="wipe", at=1.3, A=dict(k="fill", a="p08.jpg"), B=dict(k="fit", a="p10.jpg")),
 dict(t0=43.4, t1=45.2, k="fit", a="p13.jpg"),
 dict(t0=45.2, t1=46.8, k="fit", a="p12.jpg"),
 dict(t0=46.8, t1=48.3, k="fit", a="p11.jpg"),
 dict(t0=48.3, t1=51.6, k="vid", a="pano", x=1),
 dict(t0=51.6, t1=53.5, k="fit", a="p18.jpg"),
 dict(t0=53.5, t1=55.3, k="fit", a="p16.jpg"),
 dict(t0=55.3, t1=END, k="face", sp=0.92, x=1),
]
T = [["h1", 0.0, 1.3, 540, 900], ["h2", 2.35, 4.6, 540, 420],
     ["c1", 4.6, 7.4, 540, 330], ["loc", 7.1, 11.0, 540, 170],
     ["c2", 13.0, 16.2, 540, 330], ["c3", 25.0, 28.6, 540, 330],
     ["c4", 37.0, 40.0, 540, 330], ["before", 37.2, 38.6, 540, 1420], ["after", 38.6, 40.3, 540, 1420],
     ["before", 40.5, 41.7, 540, 1420], ["after", 41.7, 43.3, 540, 1420],
     ["c5", 48.3, 51.6, 540, 330], ["end", 55.6, END, 540, 1380]]
D = json.load(open(sys.argv[2])) if len(sys.argv) > 2 else None  # độ dài từng câu voice
for i, (st,) in enumerate(V):
    d = D[i] if D else 4
    if i == 10: continue  # câu cuối trùng thẻ kết
    T.append([f"s{i}", st, st + d + 0.15, 540, 1700])
json.dump(dict(end=END, voice=V, shots=S, texts=T), open(out, "w"), ensure_ascii=False, indent=0)
