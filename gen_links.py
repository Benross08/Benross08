"""Génère les SVG du README : bloc whoami et une ligne cliquable par lien,
dans le style de benross.ch (fond noir, monospace, accent rouge).
Usage : python3 gen_links.py  (écrit dans ./svg/)"""
import os

W = 960
BG = "#0a0a0a"
FG = "#f0f0f0"
MUTED = "#8f8f8f"
ACC = "#e63946"
MONO = "ui-monospace,SFMono-Regular,'JetBrains Mono',Menlo,Consolas,'Liberation Mono',monospace"

LINKS = [
    # (fichier, numéro, nom, méta, url, accent, badge)
    ("01-site", "01", "benross.ch", "mon site", "https://benross.ch", False, None),
    ("02-grade", "02", "Grade", "grade.benross.ch", "https://grade.benross.ch", True, None),
    ("03-food", "03", "Food", "food.benross.ch", "https://food.benross.ch", False, None),
    ("04-atlas", "04", "Atlas", "atlas.benross.ch", "https://atlas.benross.ch", False, None),
    ("05-toolkit", "05", "Toolkit", "toolkit.benross.ch", "https://toolkit.benross.ch", False, "NOUVEAU"),
    ("06-instagram", "06", "Instagram", "sw._.ben", "https://www.instagram.com/sw._.ben/", False, None),
    ("07-discord", "07", "Discord", "redox3447", None, False, None),
]


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def svg(h, body, label):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" '
        f'role="img" aria-label="{esc(label)}"><title>{esc(label)}</title>'
        f"<style>text{{font-family:{MONO}}}.cur{{animation:b 1.1s steps(1,end) infinite}}"
        f"@keyframes b{{50%{{opacity:0}}}}@media (prefers-reduced-motion:reduce){{.cur{{animation:none}}}}</style>"
        f'<rect width="{W}" height="{h}" rx="14" fill="{BG}"/>{body}</svg>'
    )


def row(num, name, meta, accent, badge, is_link):
    h = 72
    y = h / 2 + 1
    name_fs, meta_fs = 26, 14
    x_num, x_name = 32, 84
    name_w = len(name) * name_fs * 0.6
    parts = [
        f'<text x="{x_num}" y="{y}" font-size="13" fill="{MUTED}" dominant-baseline="middle">{num}</text>',
        f'<text x="{x_name}" y="{y}" font-size="{name_fs}" font-weight="300" letter-spacing="-0.5" '
        f'fill="{ACC if accent else FG}" dominant-baseline="middle">{esc(name)}</text>',
    ]
    end = x_name + name_w
    if badge:
        bw = len(badge) * 10 * 0.6 + 14
        bx = end + 14
        parts.append(
            f'<rect x="{bx}" y="{y - 10}" width="{bw}" height="20" rx="3" fill="none" stroke="{ACC}"/>'
            f'<text x="{bx + bw / 2}" y="{y + 1}" font-size="10" letter-spacing="1.2" fill="{ACC}" '
            f'text-anchor="middle" dominant-baseline="middle">{badge}</text>'
        )
        end = bx + bw
    arrow_x = W - 32
    meta_end = arrow_x - (26 if is_link else 0)
    meta_w = len(meta) * meta_fs * 0.6
    parts.append(
        f'<text x="{meta_end}" y="{y}" font-size="{meta_fs}" fill="{MUTED}" text-anchor="end" '
        f'dominant-baseline="middle">{esc(meta)}</text>'
    )
    if is_link:
        parts.append(
            f'<text x="{arrow_x}" y="{y}" font-size="18" fill="{ACC}" text-anchor="end" '
            f'dominant-baseline="middle">↗</text>'
        )
    # pointillés entre le nom et la méta
    lx1, lx2 = end + 22, meta_end - meta_w - 22
    if lx2 - lx1 > 30:
        parts.append(
            f'<line x1="{lx1:.0f}" y1="{y + 6}" x2="{lx2:.0f}" y2="{y + 6}" stroke="{FG}" '
            f'stroke-opacity=".25" stroke-dasharray="1 6" stroke-linecap="round" stroke-width="1.6"/>'
        )
    return h, "".join(parts)


def whoami():
    h = 120
    body = (
        f'<circle cx="30" cy="26" r="5" fill="{ACC}"/><circle cx="48" cy="26" r="5" fill="#3a3a3a"/>'
        f'<circle cx="66" cy="26" r="5" fill="#3a3a3a"/>'
        f'<text x="{W - 28}" y="27" font-size="11" letter-spacing="2.5" fill="{MUTED}" text-anchor="end" '
        f'dominant-baseline="middle">~/BENROSS</text>'
        f'<text x="28" y="60" font-size="15" fill="{MUTED}" dominant-baseline="middle">'
        f'<tspan fill="{ACC}">$</tspan> whoami</text>'
        f'<text x="28" y="88" font-size="15" fill="{FG}" dominant-baseline="middle">'
        f'Benjamin Rossetti <tspan fill="{MUTED}">·</tspan> alias <tspan font-weight="600">Benross</tspan> '
        f'<tspan fill="{MUTED}">·</tspan> informaticien <tspan fill="{MUTED}">·</tspan> Lausanne, Suisse'
        f'<tspan class="cur" fill="{ACC}"> _</tspan></text>'
    )
    return h, body


def head():
    h = 58
    body = (
        f'<text x="32" y="{h / 2 + 1}" font-size="12" letter-spacing="3.4" fill="{MUTED}" '
        f'dominant-baseline="middle">LIENS <tspan fill="{ACC}">—</tspan> {len(LINKS):02d}</text>'
        f'<text x="{W - 32}" y="{h / 2 + 1}" font-size="13" fill="{MUTED}" text-anchor="end" '
        f'dominant-baseline="middle"><tspan fill="{ACC}">$</tspan> ls ~/liens</text>'
    )
    return h, body


os.makedirs("svg", exist_ok=True)
h, b = whoami()
open("svg/whoami.svg", "w").write(svg(h, b, "whoami : Benjamin Rossetti, alias Benross, informaticien à Lausanne, Suisse"))
h, b = head()
open("svg/liens.svg", "w").write(svg(h, b, "Liens"))
for fname, num, name, meta, url, accent, badge in LINKS:
    h, b = row(num, name, meta, accent, badge, url is not None)
    open(f"svg/{fname}.svg", "w").write(svg(h, b, f"{num} {name} : {meta}"))
print("ok :", sorted(os.listdir("svg")))
