"""Scrolling 'ARSENAL & TARGET ENVIRONMENTS' icon strip as animated SVG.

Usage: python3 make_arsenal.py <icon_dir> <out.svg>
<icon_dir> holds <slug>.svg files from cdn.simpleicons.org (24x24 viewBox).
"""
import pathlib
import re
import sys

ICON_DIR, OUT = pathlib.Path(sys.argv[1]), sys.argv[2]
W, H = 1180, 120
BG, CYAN, RED = "#020405", "#00e8d0", "#ff1744"
MONO = "ui-monospace,SFMono-Regular,'JetBrains Mono',Menlo,Consolas,'Liberation Mono',monospace"

WINDOWS = ("M0 3.449L9.75 2.1v9.451H0m10.949-9.602L24 0v11.4H10.949M0 12.6h9.75v9.451L0 "
           "20.699M10.949 12.6H24V24l-12.901-1.801")
ORDER = ["kalilinux", "parrotsecurity", "archlinux", "debian", "ubuntu", "windows",
         "proxmox", "vmware", "docker", "metasploit", "wireshark", "portswigger", "owasp",
         "torproject", "hackthebox", "tryhackme", "python", "gnubash", "go", "rust",
         "cplusplus", "c", "nodedotjs"]

paths = []
for slug in ORDER:
    if slug == "windows":
        paths.append(WINDOWS)
        continue
    svg = (ICON_DIR / f"{slug}.svg").read_text(encoding="utf-8")
    paths.append(" ".join(re.findall(r'<path[^>]*\sd="([^"]+)"', svg)))

SIZE, GAP = 34, 30
step = SIZE + GAP
row_w = step * len(paths)
s = SIZE / 24
icons = "".join(
    f'<path transform="translate({i * step} 0) scale({s:.4f})" d="{d}"/>' for i, d in enumerate(paths)
)
row = f'<g fill="{CYAN}" fill-opacity="0.8">{icons}</g>'
dur = len(paths) * 1.8

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Arsenal and target environments">
<defs>
  <linearGradient id="fade" x1="0" x2="1">
    <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="0.12" stop-color="#fff"/>
    <stop offset="0.88" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
  </linearGradient>
  <mask id="m"><rect width="{W}" height="{H}" fill="url(#fade)"/></mask>
</defs>
<rect width="{W}" height="{H}" rx="16" fill="{BG}"/>
<text x="{W / 2}" y="36" font-family="{MONO}" font-size="14" letter-spacing="3" fill="{CYAN}" text-anchor="middle"><tspan fill="{RED}">//</tspan> ARSENAL &amp; TARGET ENVIRONMENTS</text>
<g mask="url(#m)">
  <g transform="translate(0 58)">
    <g>
      {row}<g transform="translate({row_w} 0)">{row}</g>
      <animateTransform attributeName="transform" type="translate" from="0 0" to="{-row_w} 0" dur="{dur:.1f}s" repeatCount="indefinite"/>
    </g>
  </g>
</g>
</svg>
"""
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(svg)
print(OUT, len(svg) // 1024, "KB")
