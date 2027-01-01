"""Generates the animated SVGs in assets/. Standard library only: python build.py"""
import math, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__))
WOOL = {  # the 16 carpet colours
    "white": "e9ecec", "orange": "f07613", "magenta": "bd44b3", "sky": "3aafd9",
    "yellow": "f8c627", "lime": "70b919", "pink": "ed8dac", "gray": "3e4447",
    "silver": "8e8e86", "cyan": "158991", "purple": "792aac", "blue": "35399d",
    "brown": "724728", "green": "546d1b", "red": "a12722", "black": "141519",
}
N = ["######.", "#######"] + ["##...##"] * 6
M = ["###########.", "############"] + ["##...##...##"] * 6
R = ["#####", "#####"] + ["##..."] * 6
O = [".#####.", "#######"] + ["##...##"] * 4 + ["#######", ".#####."]
A = ["######.", "#######", ".....##", ".######", "#######", "##...##", "#######", ".######"]
L = ["##"] * 11
WORD = [M, R, N, O, R, M, A, L]

def freeze(t):
    """For previews only: stop every animation at second t."""
    return "" if t is None else f"*{{animation-play-state:paused!important;--t:{-t}s}}"

def header(ink, t=None):
    rnd = random.Random(7)
    W, H, p = 840, 250, 10
    cols = sum(len(g[0]) for g in WORD) + 2 * (len(WORD) - 1)
    x0, base = (W - cols * p) / 2, 180
    loud = ["f07613", "3aafd9", "f8c627", "70b919", "ed8dac", "bd44b3"]
    cells, cx = [], 0
    for g in WORD:
        for r, row in enumerate(g):
            for c, ch in enumerate(row):
                if ch == "#":
                    x = x0 + (cx + c) * p
                    y = base - (len(g) - r) * p
                    tx = round(rnd.uniform(0, W - p) - x)
                    ty = round(rnd.uniform(0, H - p) - y)
                    d = (cx + c) * 0.016 + r * 0.02
                    cells.append(f'<rect x="{x:g}" y="{y:g}" width="9" height="9" rx="1.5" '
                                 f'style="--x:{tx}px;--y:{ty}px;--c:#{rnd.choice(loud)};--d:{d:.2f}s"/>')
        cx += len(g[0]) + 2
    css = f"""
rect{{fill:{ink};transform-box:fill-box;transform-origin:center;animation:n 16s calc(var(--d) + var(--t,0s)) infinite both}}
@keyframes n{{
0%{{transform:translate(var(--x),var(--y)) scale(.55);fill:var(--c);animation-timing-function:cubic-bezier(.16,1,.3,1)}}
13%{{transform:none;fill:var(--c)}}
17%,50%{{transform:none;fill:{ink}}}
52%{{transform:translateY(-9px);fill:var(--c)}}
55%,90%{{transform:none;fill:{ink};animation-timing-function:cubic-bezier(.7,0,.84,0)}}
100%{{transform:translate(var(--x),var(--y)) scale(.55);fill:var(--c)}}
}}
@media (prefers-reduced-motion:reduce){{rect{{animation:none}}}}
{freeze(t)}"""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="mrnormal">'
            f'<title>mrnormal</title><style>{css}</style>{"".join(cells)}</svg>')

# --- scene: the same sunset once smooth, once in carpet colours -----------------
SKY = [(0, "35399d"), (.38, "a04a9c"), (.66, "ee7f5a"), (1, "f8c95f")]
RIDGES = [(168, 26, .011, .6, "7b3f86"), (200, 22, .017, 2.1, "42306e"), (236, 16, .024, 4.0, "191a33")]
SUN = (560, 142, 46, "fff0c2")

def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def ridge(x, r): return r[0] + r[1] * (math.sin(x * r[2] + r[3]) + .45 * math.sin(x * r[2] * 2.7 + r[3] * 2))
def scene(x, y, H):
    for r in reversed(RIDGES):
        if y > ridge(x, r): return rgb(r[4])
    if math.hypot(x - SUN[0], y - SUN[1]) < SUN[2]: return rgb(SUN[3])
    v = min(1, y / (H * .8))
    for (a, ca), (b, cb) in zip(SKY, SKY[1:]):
        if v <= b:
            k = (v - a) / (b - a)
            return tuple(p + (q - p) * k for p, q in zip(rgb(ca), rgb(cb)))

def mapart(t=None):
    W, H, p = 840, 280, 7
    nx, ny = W // p, H // p
    img = [[list(scene((i + .5) * p, (j + .5) * p, H)) for i in range(nx)] for j in range(ny)]
    pal = [(h, rgb(h)) for h in WOOL.values()]
    out = {}
    for j in range(ny):  # serpentine Floyd-Steinberg
        s = 1 if j % 2 == 0 else -1
        for i in range(nx)[::s]:
            o = img[j][i]
            h, q = min(pal, key=lambda c: 3 * (o[0] - c[1][0]) ** 2 + 4 * (o[1] - c[1][1]) ** 2 + 2 * (o[2] - c[1][2]) ** 2)
            out.setdefault(h, []).append((i, j))
            for di, dj, w in ((s, 0, 7), (-s, 1, 3), (0, 1, 5), (s, 1, 1)):
                if 0 <= i + di < nx and j + dj < ny:
                    for k in range(3): img[j + dj][i + di][k] += (o[k] - q[k]) * w / 16 * .85
    blocks = "".join(f'<path fill="#{h}" d="' + "".join(f"M{i*p} {j*p}h{p}v{p}h-{p}z" for i, j in c) + '"/>' for h, c in out.items())
    grid = "".join(f"M{i*p} 0V{H}" for i in range(1, nx)) + "".join(f"M0 {j*p}H{W}" for j in range(1, ny))
    stops = "".join(f'<stop offset="{o}" stop-color="#{c}"/>' for o, c in SKY)
    hills = "".join(f'<path fill="#{r[4]}" d="M0 {H}' + "".join(f"L{x} {ridge(x, r):.1f}" for x in range(0, W + 1, 8)) + f'V{H}z"/>' for r in RIDGES)
    css = f"""
.a,.b{{animation:s 12s var(--t,0s) infinite cubic-bezier(.65,0,.35,1)}}.b{{animation-name:i}}
@keyframes s{{0%,8%{{transform:translateX(790px)}}45%,58%{{transform:translateX(50px)}}95%,100%{{transform:translateX(790px)}}}}
@keyframes i{{0%,8%{{transform:translateX(-790px)}}45%,58%{{transform:translateX(-50px)}}95%,100%{{transform:translateX(-790px)}}}}
@media (prefers-reduced-motion:reduce){{.a,.b{{animation:none}}.a{{transform:translateX(420px)}}.b{{transform:translateX(-420px)}}}}
{freeze(t)}"""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="A sunset turning into carpet blocks">'
            f'<title>A sunset turning into carpet blocks</title><style>{css}</style>'
            f'<defs><linearGradient id="g" x2="0" y2="1" gradientUnits="objectBoundingBox">{stops}</linearGradient>'
            f'<clipPath id="r"><rect width="{W}" height="{H}" rx="12"/></clipPath>'
            f'<clipPath id="w"><rect width="{W}" height="{H}"/></clipPath></defs>'
            f'<g clip-path="url(#r)"><rect width="{W}" height="{H*.8:g}" fill="url(#g)"/>'
            f'<circle cx="{SUN[0]}" cy="{SUN[1]}" r="{SUN[2]}" fill="#{SUN[3]}"/>{hills}'
            # a moving window; its content moves the other way and so stays put
            f'<g class="a"><g clip-path="url(#w)"><g class="b" shape-rendering="crispEdges">{blocks}'
            f'<path d="{grid}" stroke="#000" stroke-opacity=".13"/></g></g>'
            f'<rect x="-1.5" width="3" height="{H}" fill="#fff"/></g></g></svg>')

def save(name, s):
    with open(name, "w", encoding="utf-8", newline="\n") as f: f.write(s)
    print(name, len(s) // 1024, "KB")

if __name__ == "__main__":
    if len(sys.argv) > 1:  # preview frames: build.py OUTDIR
        for t in (0.3, 1.0, 3.5, 8.9): save(f"{sys.argv[1]}/h{t}.svg", header("#f0f6fc", t))
        for t in (0.5, 3.2, 6): save(f"{sys.argv[1]}/m{t}.svg", mapart(t))
    else:
        a = os.path.join(HERE, "assets")
        save(a + "/mrnormal-dark.svg", header("#f0f6fc"))
        save(a + "/mrnormal-light.svg", header("#1f2328"))
        save(a + "/mapart.svg", mapart())
