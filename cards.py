"""Generates the cards in assets/. Needs fonttools, brotli and a Geist font file: python cards.py geist.woff2"""
import math, os, sys
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

BG, INK, MUTED = "#08080a", "#f4f4f5", "#a1a1aa"
STILL = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
FONTS = {}

def text(s, x, y, size, weight, fill):
    """Text as outlines, so it looks the same everywhere."""
    f = FONTS.get(weight) or FONTS.setdefault(weight, instantiateVariableFont(TTFont(sys.argv[1]), {"wght": weight}))
    k, glyphs, cmap, pen = size / f["head"].unitsPerEm, f.getGlyphSet(), f.getBestCmap(), None
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for ch in s:
        g = glyphs[cmap[ord(ch)]]
        g.draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        x += g.width * k - size * .01
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>', x

def svg(w, h, label, css, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{label}"><title>{label}</title>'
            f'<style>{css}{STILL}</style><clipPath id="c"><rect width="{w}" height="{h}" rx="14"/></clipPath>'
            f'<g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="{BG}"/>{body}</g>'
            f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="13.5" fill="none" stroke="#fff" stroke-opacity=".12"/></svg>\n')

def card(title, line, css, art):
    return svg(400, 236, f"{title}: {line}", css, art + text(title, 22, 190, 21, 600, INK)[0] + text(line, 22, 214, 14, 400, MUTED)[0]
               + f'<path d="M366 190l8-8m-7 0h7v7" fill="none" stroke="{MUTED}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>')

def mapart():
    """Blocks that grow and shrink in rings, like a picture turning into a map."""
    out, p = "", 16
    for j in range(10):
        for i in range(25):
            d = math.hypot(i - 17, (j - 4) * 1.1)
            s = .12 + .76 * (.5 + .5 * math.cos(d * .62))
            out += f'<rect x="{i*p}" y="{j*p-4}" width="15" height="15" style="--s:{s:.2f};animation-delay:-{(40 - d) * .17 % 5:.2f}s"/>'
    css = f"rect[style]{{fill:{INK};transform-box:fill-box;transform-origin:center;transform:scale(var(--s));animation:b 5s ease-in-out infinite}}@keyframes b{{0%,100%{{transform:scale(.1)}}50%{{transform:scale(.9)}}}}"
    return card("MapartCraft", "Turns pictures into Minecraft map art", css, f'<g clip-path="url(#t)">{out}</g><clipPath id="t"><rect width="400" height="156"/></clipPath>')

def accounts():
    """The lock of the app: the rings line up and the eye opens."""
    css, out = "", ""
    for i, (r, a) in enumerate(((34, 64), (45, 205), (56, 128), (67, 292))):
        c, s = 2 * math.pi * r, -1 if i % 2 else 1
        out += (f'<g transform="translate(200 82)"><g class="r{i}"><circle r="{r}" fill="none" stroke="{INK}" stroke-opacity="{.95 - i * .2:.2f}" stroke-width="1.4" '
                f'stroke-dasharray="{c - 14:.1f} 14" transform="rotate({-90 + 7 / c * 360:.1f})"/></g></g>')
        css += (f".r{i}{{animation:r{i} 9s cubic-bezier(.3,1.3,.5,1) infinite}}@keyframes r{i}{{0%{{transform:rotate({a}deg)}}9%{{transform:rotate({a + s * 70}deg)}}18%{{transform:rotate({a + s * 150}deg)}}"
                f"{27 + i * 1.5}%,82%{{transform:rotate({360 * s}deg)}}{92}%,100%{{transform:rotate({a}deg)}}}}")
    css += (".e{animation:e 9s cubic-bezier(.16,1,.3,1) infinite}@keyframes e{0%,34%{transform:scaleY(.05)}42%,60%{transform:none}62%{transform:scaleY(.05)}65%,82%{transform:none}88%,100%{transform:scaleY(.05)}}")
    eye = f'<g transform="translate(200 82)"><g class="e"><path fill="{INK}" d="M-25 0A31 31 0 0 1 25 0A31 31 0 0 1-25 0z"/><circle r="11.400" fill="{BG}"/><circle r="8.300" fill="{INK}"/><circle cx="-4.800" r="5.900" fill="{BG}"/></g></g>'
    return card("Normal Accounts", "All your Roblox accounts in one window", css, out + eye)

def discord():
    css = ".d{animation:d 1.6s ease-in-out infinite}@keyframes d{0%,60%,100%{transform:none}30%{transform:translateY(-4px)}}"
    label, size = "Message me on Discord", 19
    w = text(label, 0, 0, size, 600, BG)[1]
    x = (400 - w - 54) / 2
    dots = "".join(f'<circle class="d" cx="{x + 11 + i * 9:.1f}" cy="31" r="2.600" fill="{INK}" style="animation-delay:{i * .16:.2f}s"/>' for i in range(3))
    bubble = f'<path fill="{BG}" d="M{x + 8:.1f} 16h24a9 9 0 0 1 9 9v12a9 9 0 0 1-9 9h-14l-9 8v-8.100a9 9 0 0 1-10-8.900v-12a9 9 0 0 1 9-9z"/>'
    s = svg(400, 64, label, css, f'<rect width="400" height="64" fill="{INK}"/>{bubble}{dots}' + text(label, x + 54, 38.5, size, 600, BG)[0])
    return s.replace('stroke="#fff" stroke-opacity=".12"', f'stroke="{BG}" stroke-opacity=".18"')

here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
for name, s in (("mapartcraft", mapart()), ("accounts", accounts()), ("discord", discord())):
    with open(f"{here}/{name}.svg", "w", encoding="utf-8", newline="\n") as f: f.write(s)
    print(name, len(s) // 1024, "KB")
