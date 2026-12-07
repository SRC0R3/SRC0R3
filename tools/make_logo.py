"""SR/CORE logo banner as animated SVG (glyph outlines, no web font needed).

Usage: python3 make_logo.py <glitch.ttf> <skull.png> <out.svg>
Font: Glitch Goblin by GGBotNet, SIL Open Font License 1.1.
"""
import base64
import io
import sys

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from PIL import Image

FONT, SKULL, OUT = sys.argv[1:4]
W, H = 1180, 300
BG, WHITE, CYAN, PINK, RED, DIM = "#020405", "#f4f5f3", "#00e8d0", "#ff0068", "#ff1744", "#6b7b80"
SIZE = 132
BASE_Y = 175
MONO = "ui-monospace,SFMono-Regular,'JetBrains Mono',Menlo,Consolas,'Liberation Mono',monospace"

font = TTFont(FONT)
cmap = font.getBestCmap()
gs = font.getGlyphSet()
upm = font["head"].unitsPerEm
scale = SIZE / upm
hmtx = font["hmtx"]


def glyph_path(ch, x):
    name = cmap[ord(ch)]
    pen = SVGPathPen(gs)
    gs[name].draw(TransformPen(pen, (scale, 0, 0, -scale, x, BASE_Y)))
    return pen.getCommands(), hmtx[name][0] * scale


def tinted(color):
    im = Image.open(SKULL).convert("RGBA")
    r, g, b = (int(color[i:i + 2], 16) for i in (1, 3, 5))
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            a = px[x, y][3]
            px[x, y] = (r, g, b, a)
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    return base64.b64encode(buf.getvalue()).decode()


# layout: S R / C [skull] R E
spacing = 0.02 * SIZE
parts, x = [], 0.0
for ch in "SR":
    d, adv = glyph_path(ch, x); parts.append(("w", d)); x += adv + spacing
x += 0.04 * SIZE
d, adv = glyph_path("/", x); parts.append(("r", d)); x += adv + 0.04 * SIZE + spacing
d, adv = glyph_path("C", x); parts.append(("w", d)); x += adv + spacing
x += 0.15 * SIZE
sk_w = 0.62 * SIZE
sk_h = sk_w * 260 / 171
sk_x, sk_y = x, BASE_Y + 0.16 * SIZE - sk_h
x += sk_w + spacing
for ch in "RE":
    d, adv = glyph_path(ch, x); parts.append(("w", d)); x += adv + spacing
total = x - spacing
off = (W - total) / 2

skull = {c: tinted(c) for c in (RED, CYAN, PINK)}


def word(fill_white, fill_red, skull_color, dx=0):
    paths = "".join(
        f'<path d="{d}" fill="{fill_white if k == "w" else fill_red}"/>' for k, d in parts
    )
    img = (f'<image x="{sk_x:.1f}" y="{sk_y:.1f}" width="{sk_w:.1f}" height="{sk_h:.1f}" '
           f'href="data:image/png;base64,{skull[skull_color]}"/>')
    return f'<g transform="translate({off + dx:.1f} 0)">{paths}{img}</g>'


# glitch: short bursts every 6s, like the site's sweep
burst = "0;0;0.6;0;0.55;0;0"
kt = "0;0.82;0.83;0.85;0.86;0.88;1"
glitch = (
    f'<g opacity="0">{word(CYAN, CYAN, CYAN, dx=-5)}'
    f'<animate attributeName="opacity" values="{burst}" keyTimes="{kt}" dur="6s" repeatCount="indefinite" calcMode="discrete"/>'
    f'<animateTransform attributeName="transform" type="translate" values="0 0;0 0;-4 1;3 -1;-2 0;0 0;0 0" keyTimes="{kt}" dur="6s" repeatCount="indefinite" calcMode="discrete"/></g>'
    f'<g opacity="0">{word(PINK, PINK, PINK, dx=5)}'
    f'<animate attributeName="opacity" values="{burst}" keyTimes="{kt}" dur="6s" begin="0.05s" repeatCount="indefinite" calcMode="discrete"/>'
    f'<animateTransform attributeName="transform" type="translate" values="0 0;0 0;4 -1;-3 1;2 0;0 0;0 0" keyTimes="{kt}" dur="6s" begin="0.05s" repeatCount="indefinite" calcMode="discrete"/></g>'
)

prompt = "root@srcore:~$ whoami"
pw = len(prompt) * 9.6 + 22
px0 = (W - pw) / 2
svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="SR/CORE">
<defs>
  <radialGradient id="vig" cx="50%" cy="50%" r="65%">
    <stop offset="0" stop-color="#06181a"/><stop offset="1" stop-color="{BG}"/>
  </radialGradient>
  <pattern id="grid" width="60" height="60" patternUnits="userSpaceOnUse">
    <path d="M60 0H0V60" fill="none" stroke="{CYAN}" stroke-opacity="0.045"/>
  </pattern>
  <filter id="glow" x="-10%" y="-30%" width="120%" height="160%">
    <feGaussianBlur in="SourceAlpha" stdDeviation="10" result="b"/>
    <feFlood flood-color="{CYAN}" flood-opacity="0.22"/><feComposite in2="b" operator="in" result="g"/>
    <feOffset in="SourceAlpha" dx="3" dy="4" result="o"/><feFlood flood-color="#000" flood-opacity="0.55"/>
    <feComposite in2="o" operator="in" result="s"/>
    <feMerge><feMergeNode in="g"/><feMergeNode in="s"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
</defs>
<rect width="{W}" height="{H}" rx="16" fill="url(#vig)"/>
<rect width="{W}" height="{H}" rx="16" fill="url(#grid)"/>
<g stroke-width="1.5" opacity="0.5">
  <line x1="70" y1="52" x2="250" y2="52" stroke="{CYAN}" stroke-opacity="0.4"/>
  <line x1="930" y1="40" x2="1110" y2="40" stroke="{CYAN}" stroke-opacity="0.4"/>
  <line x1="990" y1="262" x2="1120" y2="262" stroke="{RED}" stroke-opacity="0.5"/>
  <line x1="90" y1="250" x2="260" y2="250" stroke="{RED}" stroke-opacity="0.4"/>
</g>
<g filter="url(#glow)">{word(WHITE, RED, RED)}</g>
{glitch}
<text x="{px0:.1f}" y="250" font-family="{MONO}" font-size="16" fill="{DIM}" letter-spacing="0.5"><tspan fill="{CYAN}">root@srcore</tspan>:~$ <tspan fill="#c9d1d3">whoami</tspan></text>
<rect x="{px0 + pw - 12:.1f}" y="237" width="9" height="16" fill="{RED}">
  <animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1.1s" repeatCount="indefinite"/>
</rect>
</svg>
"""
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(svg)
print(OUT, len(svg) // 1024, "KB", "word width", round(total))
