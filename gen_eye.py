"""Génère eye.svg : en-tête animé (œil ASCII qui regarde autour de lui et cligne)
pour le README du profil GitHub. Même algorithme que la page d'accueil benross.ch."""
import math, random

W, H = 960, 380
FS = 15
CW = FS * 0.6          # largeur d'un caractère monospace
CH = 17                # hauteur de ligne
COLS = int(W / CW) + 1
ROWS = int(H / CH) + 1
RAMP = " .,:;-=+*#%@"
IRIS = ["-", "\\", "|", "/"]

E = dict(x=695.0, y=H * 0.5, a=235.0)
E["b"] = E["a"] * 0.52
MASK = (28, 70, 430, 320)   # zone du texte à gauche : fond ASCII atténué

ACC = "#e63946"


def eye_layers(gx, gy, open_):
    """Retourne {couche: [lignes]} pour l'œil seul (sclère, iris, reflet)."""
    B = E["b"] * open_
    dx, dy = gx - E["x"], gy - E["y"]
    d = math.hypot(dx, dy) or 1
    m = min(d / (E["a"] * 2), 1)
    px = E["x"] + dx / d * m * E["a"] * 0.45
    py = E["y"] + dy / d * m * E["b"] * 0.42
    ri = E["b"] * 0.74
    rp = ri * (0.34 + 0.16 * min(d / E["a"], 1))
    hlx, hly = px - rp * 0.45, py - rp * 0.5
    hr = max(rp * 0.3, CW * 0.9)
    L = {"s": [], "i": [], "h": []}
    for j in range(ROWS):
        y = j * CH + CH * 0.5
        ry = y - E["y"]
        ary = abs(ry)
        row = {"s": [], "i": [], "h": []}
        for i in range(COLS):
            x = i * CW + CW * 0.5
            c = {"s": " ", "i": " ", "h": " "}
            rx = (x - E["x"]) / E["a"]
            if -1 < rx < 1:
                shape = 1 - rx * rx
                lid = B * shape
                if ary < lid:
                    qx, qy = x - px, y - py
                    qd = math.hypot(qx, qy)
                    if qd < rp:
                        if math.hypot(x - hlx, y - hly) < hr:
                            c["h"] = "@"
                    elif qd < ri:
                        if qd > ri * 0.86:
                            c["i"] = "#"
                        elif qd < rp * 1.3:
                            c["i"] = "*"
                        else:
                            q = round(math.atan2(qy, qx) / (math.pi / 4))
                            c["i"] = IRIS[q % 4]
                    else:
                        e = 1 - ary / lid
                        s = (e ** 0.6) * (shape ** 0.35)
                        c["s"] = RAMP[min(len(RAMP) - 1, 2 + int(s * (len(RAMP) - 2)))]
                elif ary < lid + CH:
                    up = ry < 0
                    slope = 2 * B * rx / E["a"] * (1 if up else -1)
                    c["s"] = ("_" if up else "-") if abs(slope) < 0.28 else ("\\" if slope > 0 else "/")
            for k in row:
                row[k].append(c[k])
        for k in L:
            L[k].append("".join(row[k]))
    return L


def background():
    """Fond ASCII statique : motif doux + rayons autour de l'œil."""
    dim, bright, masked = [], [], []
    for j in range(ROWS):
        y = j * CH + CH * 0.5
        a0, a1, am = [], [], []
        for i in range(COLS):
            x = i * CW + CW * 0.5
            c0 = c1 = cm = " "
            rx = (x - E["x"]) / E["a"]
            inside_eye = -1 < rx < 1 and abs(y - E["y"]) < E["b"] * (1 - rx * rx) + CH
            if not inside_eye:
                base = 0.5 + 0.5 * math.sin(x * 0.011 + 1.3) * math.cos(y * 0.016 - 0.7)
                ex, ey = (x - E["x"]) / (E["a"] * 1.25), (y - E["y"]) / (E["b"] * 2.1)
                ed = math.sqrt(ex * ex + ey * ey)
                halo = (math.exp(-(ed - 1) * 3) if ed > 1 else 1) * 0.3 * \
                       (0.5 + 0.5 * math.sin(math.atan2(ey, ex) * 14))
                masked_ = MASK[0] <= x <= MASK[2] and MASK[1] <= y <= MASK[3]
                v = base * 0.3 + halo
                if v > 0.16:
                    ch = RAMP[min(len(RAMP) - 1, int(v * len(RAMP)))]
                    if masked_:
                        cm = ch
                    elif halo > 0.3:
                        c1 = ch
                    else:
                        c0 = ch
            a0.append(c0); a1.append(c1); am.append(cm)
        dim.append("".join(a0)); bright.append("".join(a1)); masked.append("".join(am))
    return dim, bright, masked


def text_rows(lines, cls):
    out = []
    for j, line in enumerate(lines):
        if not line.strip():
            continue
        # on coupe les espaces de tête pour alléger, en décalant x
        lead = len(line) - len(line.lstrip(" "))
        body = line.rstrip(" ")[lead:]
        x = lead * CW
        out.append(
            f'<text class="{cls}" x="{x:.1f}" y="{j * CH + CH * 0.5:.1f}" '
            f'textLength="{len(body) * CW:.1f}" lengthAdjust="spacingAndGlyphs">{esc(body)}</text>'
        )
    return out


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


# ── Scénario : où regarde l'œil, combien de temps ──
cx, cy = E["x"], E["y"]
far = 520
P = {
    "c": (cx, cy + 40),
    "l": (cx - far, cy + 10),
    "ul": (cx - far * 0.7, cy - 260),
    "u": (cx + 20, cy - 320),
    "ur": (cx + far * 0.8, cy - 240),
    "r": (cx + far, cy + 20),
    "dr": (cx + far * 0.6, cy + 300),
    "dl": (cx - far * 0.6, cy + 280),
}
script = [  # (action, cible ou None, durée en secondes)
    ("hold", "c", 1.4), ("move", "l", 0.35), ("hold", "l", 1.1), ("blink", None, 0.24),
    ("move", "ul", 0.3), ("hold", "ul", 0.8), ("move", "ur", 0.45), ("hold", "ur", 1.0),
    ("move", "r", 0.25), ("hold", "r", 0.9), ("blink", None, 0.24), ("blink", None, 0.24),
    ("move", "dl", 0.5), ("hold", "dl", 0.9), ("move", "u", 0.45), ("hold", "u", 0.8),
    ("move", "dr", 0.4), ("hold", "dr", 0.8), ("move", "c", 0.35), ("hold", "c", 1.0),
]

FRAME_DT = 0.06
steps = []        # liste de (gx, gy, open, durée)
pos = P["c"]
for action, tgt, dur in script:
    if action == "hold":
        steps.append((pos[0], pos[1], 1.0, dur))
    elif action == "move":
        n = max(2, round(dur / FRAME_DT))
        a, b = pos, P[tgt]
        for k in range(1, n + 1):
            t = k / n
            t = t * t * (3 - 2 * t)
            steps.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 1.0, dur / n))
        pos = b
    elif action == "blink":
        for o in (0.55, 0.12, 0.0, 0.12, 0.55):
            steps.append((pos[0], pos[1], o, dur / 5))

TOTAL = sum(s[3] for s in steps)

# frames uniques (quantifiées) + intervalles où chacune est visible
frames, order, t = {}, [], 0.0
for gx, gy, o, dur in steps:
    key = (round(gx / 6), round(gy / 6), round(o, 2))
    if key not in frames:
        frames[key] = {"g": (gx, gy, o), "iv": []}
        order.append(key)
    frames[key]["iv"].append((t, t + dur))
    t += dur

css = [
    f".bm,.b0,.b1,.s,.i,.h{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace;font-size:{FS}px;white-space:pre;dominant-baseline:middle}}",
    ".bm{fill:#f0f0f0;fill-opacity:.06}.b0{fill:#f0f0f0;fill-opacity:.16}.b1{fill:#f0f0f0;fill-opacity:.42}",
    f".s{{fill:#e6e6e6}}.i{{fill:{ACC}}}.h{{fill:#ffffff}}",
    f".f{{opacity:0;animation:{TOTAL:.2f}s steps(1,end) infinite}}",
    ".t{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace}",
    ".cur{animation:bl 1.1s steps(1,end) infinite}@keyframes bl{50%{opacity:0}}",
    "@media (prefers-reduced-motion:reduce){.f,.cur{animation:none}.f0{opacity:1}}",
]
groups = []
for n, key in enumerate(order):
    fr = frames[key]
    kf = ["0%{opacity:0}"]
    for a, b in fr["iv"]:
        kf.append(f"{a / TOTAL * 100:.3f}%{{opacity:1}}")
        kf.append(f"{b / TOTAL * 100:.3f}%{{opacity:0}}")
    kf.append("100%{opacity:0}")
    css.append(f"@keyframes k{n}{{{''.join(kf)}}}.f{n}{{animation-name:k{n}}}")
    L = eye_layers(*fr["g"])
    body = text_rows(L["s"], "s") + text_rows(L["i"], "i") + text_rows(L["h"], "h")
    groups.append(f'<g class="f f{n}">' + "".join(body) + "</g>")

dim, bright, masked = background()
bg = text_rows(masked, "bm") + text_rows(dim, "b0") + text_rows(bright, "b1")

label = f"""
<g class="t">
  <text x="48" y="96" font-size="12" letter-spacing="3.4" fill="#8f8f8f">INFORMATICIEN <tspan fill="{ACC}">—</tspan> SUISSE</text>
  <text x="44" y="164" font-size="58" font-weight="300" letter-spacing="-2.6" fill="#f0f0f0">Benjamin</text>
  <text x="44" y="226" font-size="58" font-weight="400" letter-spacing="-2.6" fill="{ACC}">Rossetti.</text>
  <text x="48" y="270" font-size="14" fill="#8f8f8f">alias <tspan fill="#f0f0f0" font-weight="600">Benross</tspan><tspan class="cur" fill="{ACC}">_</tspan></text>
</g>"""

svg = (
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
    f'aria-label="Benjamin Rossetti, alias Benross : un œil en ASCII qui regarde autour de lui">'
    f"<title>Benjamin Rossetti — Benross</title><style>{''.join(css)}</style>"
    f'<rect width="{W}" height="{H}" rx="16" fill="#0a0a0a"/>'
    f'<g>{"".join(bg)}</g>{"".join(groups)}{label}</svg>'
)
open("eye.svg", "w").write(svg)
print(f"frames uniques: {len(order)}  durée: {TOTAL:.2f}s  taille: {len(svg) / 1024:.0f} Ko")
