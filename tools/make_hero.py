"""Generate an animated terminal-style profile banner (SVG, SMIL only, no JS)."""
import html
import math
import random
import sys

from PIL import Image, ImageDraw, ImageFont

random.seed(7)
OUT = sys.argv[1] if len(sys.argv) > 1 else "hero.svg"

W, H = 1180, 600
PX, PY, PW, PH = 36, 84, 400, 486          # particle panel
N = 620                                      # particles
FONT_BOLD = "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf"
MONO = "ui-monospace,SFMono-Regular,'JetBrains Mono',Menlo,Consolas,'Liberation Mono',monospace"

BG, BG2 = "#020405", "#061113"
C1, C2, C3 = "#00e8d0", "#ff1744", "#ff0068"  # srcore cyan, red, pink
TXT, DIM, MUTED = "#f4f5f3", "#4d5f63", "#8a9a9e"

# ---------------------------------------------------------------- shapes
S = 360  # shape canvas


def canvas():
    im = Image.new("L", (S, S), 0)
    return im, ImageDraw.Draw(im)


def glyph(text, size, dy=0, font=FONT_BOLD):
    im, d = canvas()
    f = ImageFont.truetype(font, size)
    l, t, r, b = d.textbbox((0, 0), text, font=f)
    d.text(((S - (r - l)) / 2 - l, (S - (b - t)) / 2 - t + dy), text, font=f, fill=255)
    return im


def shield():
    im, d = canvas()

    def quad(p0, p1, p2, n=30):
        return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
                 (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])
                for t in (i / n for i in range(n + 1))]

    outline = [(180, 32), (300, 72), (300, 165)]
    outline += quad((300, 165), (295, 280), (180, 332))
    outline += quad((180, 332), (65, 280), (60, 165))
    outline += [(60, 72), (180, 32)]
    d.line(outline, fill=255, width=26, joint="curve")
    d.line([(125, 185), (165, 230), (240, 140)], fill=255, width=26, joint="curve")
    return im


def lock():
    im, d = canvas()
    d.arc((105, 40, 255, 200), 180, 360, fill=255, width=28)
    d.line([(119, 120), (119, 170)], fill=255, width=28)
    d.line([(241, 120), (241, 170)], fill=255, width=28)
    d.rounded_rectangle((75, 160, 285, 320), radius=26, fill=255)
    d.ellipse((165, 205, 195, 235), fill=0)
    d.rectangle((174, 225, 186, 275), fill=0)
    return im


MONO_BOLD = "/usr/share/fonts/noto/NotoSansMono-Bold.ttf"


def glider():
    """The hacker emblem: Game of Life glider on a 3x3 grid."""
    im, d = canvas()
    x0, y0, c = 45, 45, 90
    for i in range(4):
        d.line([(x0 + i * c, y0), (x0 + i * c, y0 + 3 * c)], fill=255, width=7)
        d.line([(x0, y0 + i * c), (x0 + 3 * c, y0 + i * c)], fill=255, width=7)
    for gx, gy in ((1, 0), (2, 1), (0, 2), (1, 2), (2, 2)):
        cx, cy = x0 + gx * c + c / 2, y0 + gy * c + c / 2
        d.ellipse((cx - 32, cy - 32, cx + 32, cy + 32), fill=255)
    return im


SHAPES = [
    ("lambda", glyph("\u03bb", 330, dy=-6)),
    ("shield", shield()),
    ("shell", glyph(">_", 210, font=MONO_BOLD)),
    ("glider", glider()),
    ("lock", lock()),
    ("skull", glyph("\u2620", 300)),
]


def sample(im, n):
    px = im.load()
    pts = [(x, y) for y in range(0, S, 2) for x in range(0, S, 2) if px[x, y] > 128]
    pick = random.sample(pts, n) if len(pts) >= n else [random.choice(pts) for _ in range(n)]
    ox, oy = PX + (PW - S) / 2, PY + (PH - S) / 2 - 10
    return [(round(ox + x + random.uniform(-1.5, 1.5), 1), round(oy + y + random.uniform(-1.5, 1.5), 1)) for x, y in pick]


targets = [sample(im, N) for _, im in SHAPES]

HOLD, MORPH, INTRO = 2.6, 1.1, 1.6
STEP = HOLD + MORPH
LOOP = STEP * len(SHAPES)
EASE = "0.65 0 0.35 1"


def particle(i):
    sx = round(random.uniform(PX + 10, PX + PW - 10), 1)
    sy = round(random.uniform(PY + 10, PY + PH - 10), 1)
    seq = [t[i] for t in targets]
    vals, keys, splines = [], [], []
    for k, (x, y) in enumerate(seq):
        vals += [f"{x} {y}", f"{x} {y}"]
        keys += [k * STEP / LOOP, (k * STEP + HOLD) / LOOP]
    vals.append(f"{seq[0][0]} {seq[0][1]}")
    keys.append(1)
    splines = ["0 0 1 1" if j % 2 == 0 else EASE for j in range(len(vals) - 1)]
    r = random.choice((1.3, 1.6, 1.6, 1.9))
    return (
        f'<circle r="{r}" transform="translate({sx} {sy})">'
        f'<animateTransform attributeName="transform" type="translate" from="{sx} {sy}" '
        f'to="{seq[0][0]} {seq[0][1]}" dur="{INTRO}s" calcMode="spline" keySplines="{EASE}" '
        f'keyTimes="0;1" fill="freeze"/>'
        f'<animateTransform attributeName="transform" type="translate" begin="{INTRO}s" '
        f'dur="{LOOP:.2f}s" repeatCount="indefinite" calcMode="spline" '
        f'values="{";".join(vals)}" keyTimes="{";".join(f"{k:.4f}" for k in keys)}" '
        f'keySplines="{";".join(splines)}"/></circle>'
    )


groups = {C1: [], C2: [], C3: []}
for i in range(N):
    groups[random.choice((C1, C1, C1, C2, C3))].append(particle(i))

twinkle = {C1: "0.95;0.55;0.95", C2: "0.6;1;0.6", C3: "0.9;0.4;0.9"}
dots = "".join(
    f'<g fill="{c}" opacity="0.9"><animate attributeName="opacity" values="{twinkle[c]}" '
    f'dur="{2.3 + k * 0.7:.1f}s" repeatCount="indefinite"/>{"".join(p)}</g>'
    for k, (c, p) in enumerate(groups.items())
)

# caption under the particles, switches with the shape
cap = []
for k, (name, _) in enumerate(SHAPES):
    on_from, on_to = (k * STEP) / LOOP, (k * STEP + HOLD + MORPH * 0.4) / LOOP
    vals = ["0", "0", "1", "1", "0", "0"] if k else ["1", "1", "0", "0", "1", "1"]
    if k:
        kt = f"0;{on_from:.4f};{on_from + 0.005:.4f};{on_to:.4f};{on_to + 0.005:.4f};1"
    else:
        kt = f"0;{on_to:.4f};{on_to + 0.005:.4f};{(LOOP - MORPH * 0.6) / LOOP:.4f};{(LOOP - MORPH * 0.6) / LOOP + 0.005:.4f};1"
    cap.append(
        f'<text x="{PX + 18}" y="{PY + PH - 18}" font-size="12" fill="{C1}" opacity="0" letter-spacing="1">'
        f'$ render --shape {name}'
        f'<animate attributeName="opacity" begin="{INTRO}s" dur="{LOOP:.2f}s" repeatCount="indefinite" '
        f'calcMode="discrete" values="{";".join(vals)}" keyTimes="{kt}"/></text>'
    )

# ---------------------------------------------------------------- info panel
IX, IR = 474, 1130
FS, CW = 15, 9.0
rows = [
    ("alias", "Shen Rulλng"),
    ("role", "Fullstack Developer"),
    ("training", "Cybersecurity Consultant"),
    ("status", "Coding + Scripting + Securing"),
    ("toolchain", "VS Code, Git, Linux, Docker"),
    None,
    ("stack.lang", "JavaScript, Python, PHP, Bash"),
    ("stack.web", "Node.js, Laravel, Bootstrap, MariaDB"),
    ("stack.infra", "Docker, Proxmox, Nginx, Cloudflare"),
    ("stack.security", "Kali, Metasploit, Burp Suite, Wireshark"),
    None,
    "# contact",
    ("net.github", "@SRC0R3"),
    ("net.discord", "sR"),
    ("net.site", "www.srcore.de"),
]

parts = []
y, t = 150, 0.5
for n, row in enumerate(rows):
    if row is None:
        y += 12
        continue
    clip = f"r{n}"
    parts.append(
        f'<clipPath id="{clip}"><rect x="{IX - 4}" y="{y - 17}" height="24" width="0">'
        f'<animate attributeName="width" from="0" to="{IR - IX + 10}" begin="{t:.2f}s" dur="0.5s" fill="freeze"/>'
        f'</rect></clipPath>'
    )
    if isinstance(row, str):
        lx = IX + len(row) * CW + 12
        parts.append(
            f'<g clip-path="url(#{clip})"><text x="{IX}" y="{y}" font-size="{FS}" fill="{MUTED}">{row}</text>'
            f'<line x1="{lx}" y1="{y - 5}" x2="{IR}" y2="{y - 5}" stroke="{DIM}" stroke-dasharray="3 4" opacity="0.6"/></g>'
        )
    else:
        k, v = row
        lx = IX + len(k) * CW + 10
        rx = IR - len(v) * CW - 10
        parts.append(
            f'<g clip-path="url(#{clip})">'
            f'<text x="{IX}" y="{y}" font-size="{FS}" fill="{C1}">{html.escape(k)}</text>'
            f'<line x1="{lx}" y1="{y - 4}" x2="{rx}" y2="{y - 4}" stroke="{DIM}" stroke-dasharray="1 5" stroke-linecap="round"/>'
            f'<text x="{IR}" y="{y}" font-size="{FS}" fill="{TXT}" font-weight="700" text-anchor="end">{html.escape(v)}</text></g>'
        )
    y += 25
    t += 0.28

prompt_y = y + 14
info = "".join(parts)
end_t = t + 0.2

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{MONO}" role="img" aria-label="Shen Rulλng - whoami --live">
<defs>
  <linearGradient id="edge" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{C1}"><animate attributeName="stop-color" values="{C1};{C2};{C3};{C1}" dur="9s" repeatCount="indefinite"/></stop>
    <stop offset="1" stop-color="{C3}"><animate attributeName="stop-color" values="{C3};{C1};{C2};{C3}" dur="9s" repeatCount="indefinite"/></stop>
  </linearGradient>
  <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{BG2}"/><stop offset="1" stop-color="{BG}"/>
  </linearGradient>
  <filter id="glow" x="-20%" y="-20%" width="140%" height="140%">
    <feGaussianBlur stdDeviation="2.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse">
    <path d="M24 0H0V24" fill="none" stroke="{C1}" stroke-opacity="0.05"/>
  </pattern>
</defs>

<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="16" fill="url(#bg)" stroke="url(#edge)" stroke-width="2"/>
<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="16" fill="url(#grid)"/>
<line x1="2" y1="48" x2="{W - 2}" y2="48" stroke="#0f2427"/>
<circle cx="26" cy="25" r="6" fill="#ff5f57"/><circle cx="46" cy="25" r="6" fill="#febc2e"/><circle cx="66" cy="25" r="6" fill="#28c840"/>
<text x="{W / 2}" y="30" font-size="13" fill="{MUTED}" text-anchor="middle">root@srcore:~$ ./whoami --live</text>

<text x="{PX + 2}" y="{PY - 12}" font-size="10" fill="{DIM}" letter-spacing="3">NODE.MAP</text>
<rect x="{PX}" y="{PY}" width="{PW}" height="{PH}" fill="#030a0b" stroke="{C1}" stroke-opacity="0.18"/>
<g stroke="{C1}" stroke-width="2" fill="none">
  <path d="M{PX} {PY + 14}V{PY}H{PX + 14}"/><path d="M{PX + PW - 14} {PY}H{PX + PW}V{PY + 14}"/>
  <path d="M{PX} {PY + PH - 14}V{PY + PH}H{PX + 14}"/><path d="M{PX + PW - 14} {PY + PH}H{PX + PW}V{PY + PH - 14}"/>
</g>
<rect x="{PX + 1}" y="{PY}" width="{PW - 2}" height="2" fill="{C1}" opacity="0.25">
  <animate attributeName="y" values="{PY};{PY + PH - 2};{PY}" dur="6s" repeatCount="indefinite"/>
</rect>
<g filter="url(#glow)">{dots}</g>
{''.join(cap)}

<text x="{IX}" y="104" font-size="15" fill="{C1}" font-weight="700" letter-spacing="2">PROFILE.SYS</text>
<line x1="{IX + 130}" y1="99" x2="{IR - 90}" y2="99" stroke="#0f2427"/>
<circle cx="{IR - 76}" cy="99" r="4" fill="{C2}"><animate attributeName="opacity" values="1;0.25;1" dur="1.6s" repeatCount="indefinite"/></circle>
<text x="{IR}" y="104" font-size="13" fill="{C2}" font-weight="700" text-anchor="end">ONLINE</text>
{info}
<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{end_t:.2f}s" dur="0.3s" fill="freeze"/>
  <text x="{IX}" y="{prompt_y}" font-size="{FS}" fill="{MUTED}"><tspan fill="{C2}">$</tspan> cat README.md</text>
  <rect x="{IX + 15 * CW + 6}" y="{prompt_y - 14}" width="9" height="18" fill="{C2}">
    <animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1s" repeatCount="indefinite"/>
  </rect>
</g>
</svg>
"""

with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(svg)
print(OUT, len(svg) // 1024, "KB")
