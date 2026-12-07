from xml.sax.saxutils import escape
from gen_banner import frames, COLS, ROWS, FRAMES

PERIOD = 7.0
W = 1000
CHAR_W = 7.6                      # px per column (textLength forces this)
FS = CHAR_W / 0.6                 # font-size
LH = CHAR_W / 0.6                 # line height == font-size (matches ASPECT 0.6)
ART_W = COLS * CHAR_W
X0 = (W - ART_W) / 2
TOP = 62
ART_H = ROWS * LH
H = int(TOP + ART_H + 104)
TAG = "security tooling  ·  ai evaluation  ·  games  ·  unsolved puzzles"
TAG_Y = TOP + ART_H + 46
TCW = 9.0
FULL = "❯  " + TAG
TAG_W = len(FULL) * TCW
TYPE_VALUES = ";".join(f"{X0 + k * TCW:.1f}" for k in range(len(FULL) + 1))
CUR_VALUES = ";".join(f"{X0 + k * TCW + 6:.1f}" for k in range(len(FULL) + 1))
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"

out = []
o = out.append
o(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="DUKOTAH rendered as rotating 3D ASCII art">')
o(f'''<defs>
<linearGradient id="cu" x1="0" y1="0" x2="1" y2="1">
 <stop offset="0" stop-color="#ffcf99"/><stop offset=".45" stop-color="#e8894a"/><stop offset="1" stop-color="#9c4a22"/>
</linearGradient>
<radialGradient id="glow" cx=".5" cy=".45" r=".6">
 <stop offset="0" stop-color="#e8894a" stop-opacity=".16"/><stop offset="1" stop-color="#e8894a" stop-opacity="0"/>
</radialGradient>
<pattern id="scan" width="4" height="3" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#fff" opacity=".025"/></pattern>
<clipPath id="type"><rect x="0" y="{TAG_Y - 20}" height="30" width="{X0}">
 <animate attributeName="width" values="{TYPE_VALUES}" dur="2.6s" begin="0.5s" fill="freeze" calcMode="discrete"/>
</rect></clipPath>
</defs>
<style>
.f{{visibility:hidden;animation:a {PERIOD}s steps(1,end) infinite}}
@keyframes a{{0%{{visibility:visible}}{100 / FRAMES:.4f}%{{visibility:hidden}}}}
.art text{{font-family:{MONO};font-size:{FS:.2f}px;fill:url(#cu);white-space:pre}}
.ui{{font-family:{MONO}}}
.cur{{animation:b 1.05s steps(1,end) infinite}}
@keyframes b{{50%{{opacity:0}}}}
@media (prefers-reduced-motion: reduce){{.f{{animation:none}}.f0{{visibility:visible}}.cur{{animation:none}}}}
</style>''')
# window
o(f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="#0b0d12" stroke="#2a2f3a"/>')
o(f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="url(#glow)"/>')
o(f'<path d="M15 1h{W-30}a14 14 0 0 1 14 14v21H1V15A14 14 0 0 1 15 1z" fill="#151922"/>')
o(f'<line x1="1" y1="36" x2="{W-1}" y2="36" stroke="#2a2f3a"/>')
for i, c in enumerate(("#ff5f57", "#febc2e", "#28c840")):
    o(f'<circle cx="{22 + i * 20}" cy="18.5" r="6" fill="{c}"/>')
o(f'<text class="ui" x="{W/2}" y="23" text-anchor="middle" font-size="12.5" fill="#8b93a7">dukotah@copperbay: ~/render --3d --ascii</text>')
# frames
o('<g class="art">')
for i, fr in enumerate(frames):
    o(f'<g class="f f{i}" style="animation-delay:{i * PERIOD / FRAMES:.4f}s">')
    for r, line in enumerate(fr):
        if not line.strip():
            continue
        line = line.ljust(COLS)
        o(f'<text x="{X0:.1f}" y="{TOP + (r + 0.8) * LH:.1f}" xml:space="preserve" textLength="{ART_W:.1f}" lengthAdjust="spacing">{escape(line)}</text>')
    o('</g>')
o('</g>')
o(f'<rect x="1" y="37" width="{W-2}" height="{H-38}" fill="url(#scan)"/>')
# prompt + typed tagline
o(f'<line x1="{X0}" y1="{TAG_Y - 24}" x2="{X0 + ART_W}" y2="{TAG_Y - 24}" stroke="#2a2f3a" stroke-dasharray="2 4"/>')
o(f'<g class="ui" font-size="15" clip-path="url(#type)"><text x="{X0}" y="{TAG_Y}" xml:space="preserve" textLength="{TAG_W:.1f}" lengthAdjust="spacing"><tspan fill="#28c840">❯</tspan><tspan fill="#c9d1d9">  {escape(TAG)}</tspan></text></g>')
o(f'<rect class="cur" x="{X0 + 6:.1f}" y="{TAG_Y - 14}" width="9" height="18" fill="#e8894a"><animate attributeName="x" values="{CUR_VALUES}" dur="2.6s" begin="0.5s" fill="freeze" calcMode="discrete"/></rect>')
o(f'<text class="ui" x="{X0}" y="{TAG_Y + 26}" font-size="12.5" fill="#5c6477">// founder @ copper bay tech  ·  sonoma county, ca  ·  open source: nsa · usgs · nasa · national labs</text>')
o('</svg>')

open("banner.svg", "w").write("\n".join(out))
print(H, len("\n".join(out)))
