"""Generates assets/hero.svg. Standard library only: python build.py"""
import math, os, sys

W, EYE_H, H = 840, 330, 480
STEP, PITCH = 8, 7.5            # sampling along a line, distance between lines
CX, CY = W / 2, EYE_H / 2 + 8
BG, INK = "#08080a", "#f4f4f5"

def smooth(a, b, v):
    k = max(0, min(1, (v - a) / (b - a)))
    return k * k * (3 - 2 * k)

def light(x, y, lid, gaze, ring, ph):
    """Brightness 0..1 at a point. lid 0 closed..1 open, ring 0..1 blends the hypno rings in."""
    dx, dy = x - CX, y - CY
    e = max(0, 1 - (dx / 300) ** 2)
    edge = 122 * lid * e - abs(dy)                       # >0 inside the eye
    out = .10 + .09 * math.sin(dx * .021 + dy * .035 + ph) * math.sin(dy * .028 - ph)
    out = max(0, out * (1.15 - math.hypot(dx / 430, dy / 190)))   # fade to black at the borders
    gx, gy = dx - gaze * 105, dy
    d = math.hypot(gx, gy)
    white = .86
    iris = .05
    moon = smooth(-3, 3, 50 - d) * smooth(-3, 3, math.hypot(gx + 24, gy + 8) - 42)
    inside = iris + moon * .93
    inside += (white - inside) * smooth(76, 82, d)
    if ring: inside += ((.5 + .46 * math.sin(d * .105 - ph * 4)) - inside) * ring
    return out + (inside - out) * smooth(-4, 4, edge) * (1 if lid > .02 else 0)

# time, lid, gaze, rings
KEYS = [(0, 1, 0, 0), (1.6, 1, 0, 0), (1.72, 1, -.33, 0), (1.84, 1, -.7, 0), (1.96, 1, -1, 0), (3.1, 1, -1, 0),
        (3.22, 1, -.5, 0), (3.34, 1, 0, 0), (3.46, 1, .5, 0), (3.58, 1, 1, 0), (4.7, 1, 1, 0),
        (4.82, .5, 1, 0), (4.92, 0, .5, 0), (5.06, .5, 0, 0), (5.24, 1, 0, 0), (6.6, 1, 0, 0),
        (7.1, 1, 0, 1), (7.5, 1, 0, 1), (7.9, 1, 0, 1), (8.3, 1, 0, 1), (8.7, 1, 0, 1), (9.2, 1, 0, 0),
        (10.2, 1, 0, 0), (10.34, .5, 0, 0), (10.5, 0, 0, 0), (11.3, 0, 0, 0), (11.6, .5, 0, 0), (12, 1, 0, 0)]
END = KEYS[-1][0]

def line(y, key):
    """Top half of one line, in units of STEP and a tenth of a pixel."""
    t, lid, gaze, ring = key
    ph = 2 * math.pi * t / END
    hs = [max(1, round(light(x, y, lid, gaze, ring, ph) * PITCH / 2 * 10 * .94)) for x in range(0, W + 1, STEP)]
    d = f"M0 2V-{hs[0]}l"
    d += "".join(f"{'' if i == 0 else ' '}1{'' if b - a > 0 else ' ' if b == a else ' '}{a - b}" for i, (a, b) in enumerate(zip(hs, hs[1:])))
    return (d + "V2z").replace("1-", "1 -").replace(" -", "-")

def word(y):
    """mrnormal as plain geometric strokes, one path per letter."""
    def arch(x, r): return f"M{x} {62}V{2+r}a{r} {r} 0 0 1 {2*r} 0V62"
    shapes = {
        "m": (88, "M0 62V-5" + arch(0, 22) + arch(44, 22)),
        "r": (25, "M0 62V-5M0 27a25 25 0 0 1 25-25"),
        "n": (48, "M0 62V-5" + arch(0, 24)),
        "o": (54, "M0 28.5a27 26.5 0 0 1 54 0a27 26.5 0 0 1-54 0z"),
        "a": (54, "M0 28.5a27 26.5 0 0 1 54 0a27 26.5 0 0 1-54 0zM54-5V62"),
        "l": (0, "M0 62V-32"),
    }
    gap = {"r": 20}
    w = "mrnormal"
    total = sum(shapes[c][0] + gap.get(c, 30) for c in w) - 30
    x, out = (W - total) / 2, ""
    for i, c in enumerate(w):
        out += f'<g transform="translate({x:g} {y})"><path class="l" style="animation-delay:{.15 + i * .06:.2f}s" d="{shapes[c][1]}"/></g>'
        x += shapes[c][0] + gap.get(c, 30)
    return out

def hero(at=None):
    times = ";".join(f"{k[0] / END:.4f}".rstrip("0").rstrip(".") for k in KEYS)
    live, still, n = "", "", int(EYE_H / PITCH)
    for i in range(n):
        y = (i + .5) * PITCH
        frames = [line(y, k) for k in KEYS]
        pre = frames[0]
        anim = f'<animate attributeName="d" dur="{END}s" begin="{-(at or 0)}s" repeatCount="indefinite" keyTimes="{times}" values="{";".join(frames)}"/>'
        live += f'<g transform="translate(0 {y})"><path id="p{i}" transform="scale({STEP} .1)" d="{pre}">{anim}</path><use href="#p{i}" transform="scale(1-1)"/></g>'
        still += f'<g transform="translate(0 {y})"><path id="s{i}" transform="scale({STEP} .1)" d="{pre}"/><use href="#s{i}" transform="scale(1-1)"/></g>'
    css = """.l{fill:none;stroke:%s;stroke-width:14;animation:u 1s cubic-bezier(.16,1,.3,1) both}
@keyframes u{from{transform:translateY(110px)}}
.still{display:none}
@media (prefers-reduced-motion:reduce){.live{display:none}.still{display:inline}.l{animation:none}}""" % INK
    if at is not None: css += '.l{animation:none}'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="mrnormal">'
            f'<title>mrnormal</title><style>{css}</style><defs><clipPath id="c"><rect width="{W}" height="{H}" rx="14"/></clipPath>'
            f'<clipPath id="w"><rect y="{EYE_H}" width="{W}" height="108"/></clipPath></defs>'
            f'<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="{BG}"/><g fill="{INK}"><g class="live">{live}</g><g class="still">{still}</g></g>'
            f'<g clip-path="url(#w)">{word(EYE_H + 43)}</g></g>'
            f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="13.5" fill="none" stroke="#fff" stroke-opacity=".1"/></svg>')

def save(name, s):
    with open(name, "w", encoding="utf-8", newline="\n") as f: f.write(s)
    print(name, len(s) // 1024, "KB")

if __name__ == "__main__":
    if len(sys.argv) > 1:      # preview: build.py OUTDIR
        for i, t in enumerate((.5, 1.78, 2.4, 4, 4.85, 7.7, 8.3, 10.8)): save(f"{sys.argv[1]}/e{i}.svg", hero(t))
    else:
        save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "hero.svg"), hero())
