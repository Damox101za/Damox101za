#!/usr/bin/env python3
"""Build the profile README and its UI cards from profile.toml.

Usage:  python3 .github/scripts/profile_cards.py [repo_root]

Writes dark and light SVGs into assets/ and regenerates README.md.
Only the standard library is used (Python 3.11+ for tomllib).
"""
import math
import random
import sys
import tomllib
from pathlib import Path
from urllib.parse import quote
from xml.sax.saxutils import escape

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[2])
CFG = tomllib.loads((ROOT / "profile.toml").read_text(encoding="utf-8"))
ASSETS = ROOT / "assets"

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,monospace"
WIDTH = 830

# GitHub Primer colours, so the cards blend in with both GitHub themes.
THEMES = {
    "dark": dict(card="#161b22", subtle="#0d1117", border="#30363d", text="#e6edf3", muted="#7d8590",
                 link="#4493f8", chip_bg="#388bfd1a", chip="#4493f8", btn="#21262d", btn_border="#363b42",
                 yellow="#d29922", yellow_bg="#bb800926"),
    "light": dict(card="#ffffff", subtle="#f6f8fa", border="#d0d7de", text="#1f2328", muted="#59636e",
                  link="#0969da", chip_bg="#ddf4ff", chip="#0969da", btn="#f6f8fa", btn_border="#d1d9e0",
                  yellow="#9a6700", yellow_bg="#fff8c5"),
}
STATUS = {  # (dark fg, dark bg, light fg, light bg)
    "green": ("#3fb950", "#2ea04326", "#1a7f37", "#dafbe1"),
    "yellow": ("#d29922", "#bb800926", "#9a6700", "#fff8c5"),
    "blue": ("#4493f8", "#388bfd26", "#0969da", "#ddf4ff"),
    "purple": ("#ab7df8", "#ab7df826", "#8250df", "#fbefff"),
    "red": ("#f85149", "#f8514926", "#d1242f", "#ffebe9"),
}
LANG_COLORS = {"javascript": "#f1e05a", "typescript": "#3178c6", "python": "#3572A5", "java": "#b07219",
               "c#": "#178600", "go": "#00ADD8", "rust": "#dea584", "html": "#e34c26", "css": "#663399",
               "shell": "#89e051", "powershell": "#012456"}


def esc(s):
    return escape(str(s), {'"': "&quot;"})


def tw(s, size, mono=False):
    """Approximate rendered text width."""
    return len(s) * size * (0.6 if mono else 0.58)


def svg(w, h, body, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{esc(label)}">\n<title>{esc(label)}</title>\n'
            f'<style>text{{font-family:{SANS}}}.m{{font-family:{MONO}}}'
            '@keyframes pulse{0%,100%{opacity:1}50%{opacity:.3}}.pulse{animation:pulse 2s ease-in-out infinite}'
            '@keyframes drift{to{transform:translateX(-200px)}}'
            '@keyframes twinkle{0%,100%{opacity:.25}50%{opacity:1}}</style>\n'
            f'{body}\n</svg>\n')


# ── Icons (16×16) ────────────────────────────────────────────────────────────
def icon(name, color):
    f, s = f'fill="{color}"', f'fill="none" stroke="{color}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"'
    return {
        "mail": f'<path {f} d="M1.75 2h12.5c.966 0 1.75.784 1.75 1.75v8.5A1.75 1.75 0 0 1 14.25 14H1.75A1.75 1.75 0 0 1 0 12.25v-8.5C0 2.784.784 2 1.75 2ZM1.5 12.251c0 .138.112.25.25.25h12.5a.25.25 0 0 0 .25-.25V5.809L8.38 9.397a.75.75 0 0 1-.76 0L1.5 5.809v6.442Zm13-8.181v-.32a.25.25 0 0 0-.25-.25H1.75a.25.25 0 0 0-.25.25v.32L8 7.88Z"/>',
        "globe": f'<circle cx="8" cy="8" r="6.75" {s}/><ellipse cx="8" cy="8" rx="2.9" ry="6.75" {s}/><path d="M1.5 8h13" {s}/>',
        "link": f'<path d="M6.5 9.5a3 3 0 0 0 4.2 0l2.6-2.6a3 3 0 0 0-4.2-4.2l-.9.9M9.5 6.5a3 3 0 0 0-4.2 0L2.7 9.1a3 3 0 0 0 4.2 4.2l.9-.9" {s}/>',
        "person": f'<circle cx="8" cy="5" r="3" {s}/><path d="M2.5 14.5a5.5 5.5 0 0 1 11 0" {s}/>',
        "briefcase": f'<rect x="1.25" y="4.25" width="13.5" height="9.5" rx="1.5" {s}/><path d="M5.5 4.25v-1.5a1 1 0 0 1 1-1h3a1 1 0 0 1 1 1v1.5M1.25 8.5h13.5" {s}/>',
        "phone": f'<rect x="3.75" y="0.75" width="8.5" height="14.5" rx="1.75" {s}/><path d="M7 12.5h2" {s}/>',
        "github": f'<path {f} d="M8 0c4.42 0 8 3.58 8 8a8.013 8.013 0 0 1-5.45 7.59c-.4.08-.55-.17-.55-.38 0-.27.01-1.13.01-2.2 0-.75-.25-1.23-.54-1.48 1.78-.2 3.65-.88 3.65-3.95 0-.88-.31-1.59-.82-2.15.08-.2.36-1.02-.08-2.12 0 0-.67-.22-2.2.82-.64-.18-1.32-.27-2-.27-.68 0-1.36.09-2 .27-1.53-1.03-2.2-.82-2.2-.82-.44 1.1-.16 1.92-.08 2.12-.51.56-.82 1.28-.82 2.15 0 3.06 1.86 3.75 3.64 3.95-.23.2-.44.55-.51 1.07-.46.21-1.61.55-2.33-.66-.15-.24-.6-.83-1.23-.82-.67.01-.27.38.01.53.34.19.73.9.82 1.13.16.45.68 1.31 2.69.94 0 .67.01 1.3.01 1.49 0 .21-.15.45-.55.38A7.995 7.995 0 0 1 0 8c0-4.42 3.58-8 8-8Z"/>',
        "linkedin": f'<rect x="0.5" y="0.5" width="15" height="15" rx="3" {f}/><text x="8" y="12" font-size="10" font-weight="700" fill="#ffffff" text-anchor="middle">in</text>',
    }.get(name, f'<circle cx="8" cy="8" r="6" {s}/>')


# ── Cover art ────────────────────────────────────────────────────────────────
def art(style, w, h, a1, a2, seed, animate):
    rnd = random.Random(seed)
    out = []
    if style == "circuit":
        step = 20
        for i in range(16):
            x, y = rnd.randrange(0, w, step), rnd.randrange(step, h, step)
            pts = [(x, y)]
            for _ in range(rnd.randint(4, 9)):
                d = rnd.choice([(1, 0), (1, 0), (1, 1), (1, -1), (0, 1), (0, -1)])
                n = rnd.randint(1, 4)
                x, y = x + d[0] * step * n, max(step // 2, min(h - step // 2, y + d[1] * step * n))
                pts.append((x, y))
            col = a1 if i % 2 else a2
            d = "M" + " L".join(f"{px} {py}" for px, py in pts)
            out.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-opacity=".55" stroke-width="2" stroke-linejoin="round"/>')
            for px, py in (pts[0], pts[-1]):
                out.append(f'<circle cx="{px}" cy="{py}" r="3.5" fill="{col}"/>')
            if animate:
                dur = rnd.uniform(3, 7)
                out.append(f'<circle r="3" fill="#ffffff"><animateMotion dur="{dur:.1f}s" repeatCount="indefinite" '
                           f'begin="{rnd.uniform(0, 3):.1f}s" path="{d}"/></circle>')
    elif style == "waves":
        for i in range(5):
            amp, period, base = rnd.randint(8, 22), 200, h * (0.35 + i * 0.13)
            d = f"M-200 {h} L-200 {base:.0f} " + " ".join(
                f"L{x} {base + amp * math.sin(2 * math.pi * x / period + i):.1f}" for x in range(-200, w + 201, 10)) + f" L{w + 200} {h} Z"
            col = a1 if i % 2 else a2
            anim = f' style="animation:drift {6 + i * 2}s linear infinite"' if animate else ""
            out.append(f'<path d="{d}" fill="{col}" fill-opacity="{0.14 + i * 0.06:.2f}"{anim}/>')
    elif style == "constellation":
        pts = [(rnd.uniform(0, w), rnd.uniform(0, h)) for _ in range(46)]
        for i, (x1, y1) in enumerate(pts):
            for x2, y2 in pts[i + 1:]:
                if math.hypot(x1 - x2, y1 - y2) < 95:
                    out.append(f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="{a2}" stroke-opacity=".35"/>')
        for x, y in pts:
            r = rnd.uniform(1.5, 3.5)
            anim = f' style="animation:twinkle {rnd.uniform(2, 5):.1f}s ease-in-out {rnd.uniform(0, 3):.1f}s infinite"' if animate else ""
            out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="{a1}"{anim}/>')
    elif style == "grid":
        cell = 22
        for gx in range(0, w, cell):
            for gy in range(0, h, cell):
                if rnd.random() < 0.45:
                    col = a1 if rnd.random() < 0.5 else a2
                    anim = (f' style="animation:twinkle {rnd.uniform(2, 6):.1f}s ease-in-out {rnd.uniform(0, 4):.1f}s infinite"'
                            if animate and rnd.random() < 0.3 else "")
                    out.append(f'<rect x="{gx + 3}" y="{gy + 3}" width="{cell - 6}" height="{cell - 6}" rx="3" '
                               f'fill="{col}" fill-opacity="{rnd.uniform(.15, .7):.2f}"{anim}/>')
    return "\n".join(out)


# ── Cards ────────────────────────────────────────────────────────────────────
def chip(x, y, label, t):
    w = tw(label, 12) + 22
    return (f'<rect x="{x:.0f}" y="{y}" width="{w:.0f}" height="24" rx="12" fill="{t["chip_bg"]}"/>'
            f'<text x="{x + w / 2:.0f}" y="{y + 16}" font-size="12" font-weight="500" fill="{t["chip"]}" '
            f'text-anchor="middle">{esc(label)}</text>'), w


def header(t, mode):
    p, st, th, ar, tags = CFG["profile"], CFG.get("status", {}), CFG["theme"], CFG.get("art", {}), CFG.get("tags", {})
    a1, a2 = th["accent"], th["accent2"]
    style = ar.get("style", "none")
    cover_h = 112 if style != "none" else 0
    av_cy = cover_h + 8 if cover_h else 64
    top = av_cy + 64  # first line of text

    # lay out tags to know the height
    items, rows, x = tags.get("items", []), 1, 24
    for label in items:
        w = tw(label, 12) + 22
        if x + w > WIDTH - 24:
            rows, x = rows + 1, 24
        x += w + 8
    tags_top = top + 84
    H = tags_top + (54 + rows * 32 if items else 0)

    b = [f'<defs><clipPath id="card"><rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{H - 1}" rx="12"/></clipPath>'
         f'<linearGradient id="av" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{a1}"/><stop offset="1" stop-color="{a2}"/></linearGradient>'
         f'<linearGradient id="cv" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{a1}" stop-opacity=".35"/>'
         f'<stop offset="1" stop-color="{a2}" stop-opacity=".2"/></linearGradient></defs>',
         f'<rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{H - 1}" rx="12" fill="{t["card"]}"/>']
    if cover_h:
        b.append(f'<g clip-path="url(#card)"><rect width="{WIDTH}" height="{cover_h}" fill="{t["subtle"]}"/>'
                 f'<rect width="{WIDTH}" height="{cover_h}" fill="url(#cv)"/>'
                 f'<svg width="{WIDTH}" height="{cover_h}" overflow="hidden">{art(style, WIDTH, cover_h, a1, a2, ar.get("seed", 1), ar.get("animate", True))}</svg></g>'
                 f'<line x1="0" y1="{cover_h + 0.5}" x2="{WIDTH}" y2="{cover_h + 0.5}" stroke="{t["border"]}"/>')
    b.append(f'<rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{H - 1}" rx="12" fill="none" stroke="{t["border"]}"/>')
    # avatar
    b.append(f'<circle cx="76" cy="{av_cy}" r="50" fill="{t["card"]}"/>'
             f'<circle cx="76" cy="{av_cy}" r="45" fill="url(#av)"/>'
             f'<text x="76" y="{av_cy + 11}" font-size="30" font-weight="600" fill="#ffffff" text-anchor="middle">{esc(p.get("initials", ""))}</text>')
    # status pill
    if st.get("show", False) and st.get("text"):
        fg_d, bg_d, fg_l, bg_l = STATUS.get(st.get("color", "green"), STATUS["green"])
        fg, bg = (fg_d, bg_d) if mode == "dark" else (fg_l, bg_l)
        sw = tw(st["text"], 12) + 36
        sx = WIDTH - 24 - sw
        sy = cover_h + 16 if cover_h else 20
        b.append(f'<rect x="{sx:.0f}" y="{sy}" width="{sw:.0f}" height="28" rx="14" fill="{bg}" stroke="{fg}" stroke-opacity=".45"/>'
                 f'<circle class="pulse" cx="{sx + 16:.0f}" cy="{sy + 14}" r="4" fill="{fg}"/>'
                 f'<text x="{sx + 28:.0f}" y="{sy + 18}" font-size="12" font-weight="500" fill="{fg}">{esc(st["text"])}</text>')
    # name, role, meta
    b.append(f'<text x="24" y="{top + 18}" font-size="26" font-weight="600" fill="{t["text"]}">{esc(p["name"])}</text>'
             f'<text x="24" y="{top + 44}" font-size="16" fill="{t["muted"]}">{esc(p.get("role", ""))}</text>')
    mx, my = 24, top + 68
    for key, ic in (("location", "M8 1a5 5 0 0 1 5 5c0 3.3-3.6 7.2-4.6 8.2a.6.6 0 0 1-.8 0C6.6 13.2 3 9.3 3 6a5 5 0 0 1 5-5zm0 3a2 2 0 1 0 0 4 2 2 0 0 0 0-4z"),
                    ("education", "M8 1.5l8 4-8 4-8-4zM3 7.5v3.2c0 1.4 2.2 2.8 5 2.8s5-1.4 5-2.8V7.5L8 10z")):
        if p.get(key):
            b.append(f'<path transform="translate({mx} {my - 12})" d="{ic}" fill="{t["muted"]}"/>'
                     f'<text x="{mx + 22}" y="{my}" font-size="13" fill="{t["muted"]}">{esc(p[key])}</text>')
            mx += 22 + len(p[key]) * 13 * 0.5 + 24
    # tags
    if items:
        b.append(f'<line x1="24" y1="{tags_top + 0.5}" x2="{WIDTH - 24}" y2="{tags_top + 0.5}" stroke="{t["border"]}"/>'
                 f'<text x="24" y="{tags_top + 26}" font-size="12" font-weight="600" fill="{t["muted"]}" letter-spacing=".5">{esc(tags.get("title", ""))}</text>')
        x, y = 24, tags_top + 40
        for label in items:
            w = tw(label, 12) + 22
            if x + w > WIDTH - 24:
                x, y = 24, y + 32
            c, w = chip(x, y, label, t)
            b.append(c)
            x += w + 8
    return svg(WIDTH, H, "\n".join(b), f'{p["name"]}, {p.get("role", "")}')


def button(btn, t, mode):
    label = btn["label"]
    primary = btn.get("style") == "primary"
    w, H = int(tw(label, 14) + 56), 40
    if primary:
        fill, stroke, fg = CFG["theme"]["accent"], "#ffffff26", "#ffffff"
    else:
        fill, stroke, fg = t["btn"], t["btn_border"], t["text"]
    b = [f'<rect x="0.5" y="0.5" width="{w - 1}" height="{H - 1}" rx="20" fill="{fill}" stroke="{stroke}"/>',
         f'<g transform="translate(16 12)">{icon(btn.get("icon", "link"), fg if primary else t["muted"])}</g>',
         f'<text x="40" y="25" font-size="14" font-weight="600" fill="{fg}">{esc(label)}</text>']
    return svg(w, H, "\n".join(b), label)


REPO_ICON = ("M2 2.5A2.5 2.5 0 0 1 4.5 0h8.75a.75.75 0 0 1 .75.75v12.5a.75.75 0 0 1-.75.75h-2.5a.75.75 0 0 1 0-1.5h1.75v-2h-8"
             "a1 1 0 0 0-.714 1.7.75.75 0 1 1-1.072 1.05A2.495 2.495 0 0 1 2 11.5Zm10.5-1h-8a1 1 0 0 0-1 1v6.708A2.486 2.486 0 0 1"
             " 4.5 9h8ZM5 12.25a.25.25 0 0 1 .25-.25h3.5a.25.25 0 0 1 .25.25v3.25a.25.25 0 0 1-.4.2l-1.45-1.087a.249.249 0 0 0-.3 0"
             "L5.4 15.7a.25.25 0 0 1-.4-.2Z")


def wrap(text, limit):
    lines, cur = [], ""
    for word in text.split():
        if cur and len(cur) + len(word) + 1 > limit:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}".strip()
    return lines + [cur]


def repo_card(item, t):
    W, H = 410, 128
    name, lang = item["name"], item.get("language", "")
    b = [f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="8" fill="{t["card"]}" stroke="{t["border"]}"/>',
         f'<path transform="translate(18 20)" d="{REPO_ICON}" fill="{t["muted"]}"/>',
         f'<text x="42" y="33" font-size="15" font-weight="600" fill="{t["link"]}">{esc(name)}</text>']
    px = 42 + tw(name, 15) + 10
    b.append(f'<rect x="{px:.0f}" y="19.5" width="50" height="20" rx="10" fill="none" stroke="{t["border"]}"/>'
             f'<text x="{px + 25:.0f}" y="33" font-size="11" font-weight="500" fill="{t["muted"]}" text-anchor="middle">Public</text>')
    for i, ln in enumerate(wrap(item.get("description", ""), 52)[:2]):
        b.append(f'<text x="18" y="{62 + i * 19}" font-size="13" fill="{t["muted"]}">{esc(ln)}</text>')
    if lang:
        b.append(f'<circle cx="24" cy="106" r="6" fill="{LANG_COLORS.get(lang.lower(), "#8b949e")}"/>'
                 f'<text x="36" y="110.5" font-size="12" fill="{t["muted"]}">{esc(lang)}</text>')
    return svg(W, H, "\n".join(b), f'{name}: {item.get("description", "")}')


def building(t):
    sec = CFG["building"]
    items, row_h = sec.get("items", []), 56
    H = 52 + row_h * len(items)
    b = [f'<rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{H - 1}" rx="8" fill="{t["card"]}" stroke="{t["border"]}"/>',
         f'<path d="M0.5 8.5a8 8 0 0 1 8-8h{WIDTH - 17}a8 8 0 0 1 8 8v43h-{WIDTH - 1}z" fill="{t["subtle"]}"/>',
         f'<line x1="0.5" y1="51.5" x2="{WIDTH - 0.5}" y2="51.5" stroke="{t["border"]}"/>',
         f'<circle cx="26" cy="26" r="7" fill="none" stroke="{t["yellow"]}" stroke-width="2"/><circle cx="26" cy="26" r="2.5" fill="{t["yellow"]}"/>',
         f'<text x="44" y="31" font-size="14" font-weight="600" fill="{t["text"]}">{esc(sec.get("title", ""))}</text>',
         f'<text x="{WIDTH - 20}" y="31" font-size="13" fill="{t["muted"]}" text-anchor="end">{len(items)} in progress</text>']
    for i, it in enumerate(items):
        y = 52 + i * row_h
        if i:
            b.append(f'<line x1="0.5" y1="{y + 0.5}" x2="{WIDTH - 0.5}" y2="{y + 0.5}" stroke="{t["border"]}"/>')
        b.append(f'<circle class="pulse" cx="26" cy="{y + 28}" r="5" fill="{t["yellow"]}" style="animation-delay:{i * .5}s"/>'
                 f'<text x="44" y="{y + 25}" font-size="14" font-weight="600" fill="{t["text"]}">{esc(it["title"])}</text>'
                 f'<text x="44" y="{y + 44}" font-size="12" fill="{t["muted"]}">{esc(it.get("description", ""))}</text>')
        stack = it.get("stack", "")
        if stack:
            sw = tw(stack, 12, mono=True) + 20
            b.append(f'<rect x="{WIDTH - 116 - sw:.0f}" y="{y + 16}" width="{sw:.0f}" height="24" rx="6" fill="{t["subtle"]}" stroke="{t["border"]}"/>'
                     f'<text x="{WIDTH - 116 - sw / 2:.0f}" y="{y + 32}" font-size="12" fill="{t["muted"]}" text-anchor="middle" class="m">{esc(stack)}</text>')
        b.append(f'<rect x="{WIDTH - 106}" y="{y + 16}" width="86" height="24" rx="12" fill="{t["yellow_bg"]}"/>'
                 f'<text x="{WIDTH - 63}" y="{y + 32}" font-size="12" font-weight="500" fill="{t["yellow"]}" text-anchor="middle">In progress</text>')
    return svg(WIDTH, H, "\n".join(b), sec.get("title", "") + ": " + "; ".join(i["title"] for i in items))


# ── README ───────────────────────────────────────────────────────────────────
def pic(name, alt, attrs):
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/{name}-dark.svg" />'
            f'<source media="(prefers-color-scheme: light)" srcset="assets/{name}-light.svg" />'
            f'<img src="assets/{name}-dark.svg" {attrs} alt="{esc(alt)}" /></picture>')


def main():
    ASSETS.mkdir(exist_ok=True)
    for old in ASSETS.glob("*.svg"):  # start clean so removed items don't linger
        old.unlink()
    files = {}
    for mode, t in THEMES.items():
        files[f"header-{mode}"] = header(t, mode)
        for i, btn in enumerate(CFG.get("buttons", [])):
            files[f"btn-{i + 1}-{mode}"] = button(btn, t, mode)
        for i, item in enumerate(CFG.get("projects", {}).get("items", [])):
            files[f"repo-{i + 1}-{mode}"] = repo_card(item, t)
        if CFG.get("building", {}).get("show", False):
            files[f"building-{mode}"] = building(t)
    for name, content in files.items():
        (ASSETS / f"{name}.svg").write_text(content, encoding="utf-8")

    p = CFG["profile"]
    md = ["<!-- Generated from profile.toml by .github/scripts/profile_cards.py. Edit profile.toml, not this file. -->",
          ""]
    head = pic("header", f'{p["name"]}, {p.get("role", "")}', 'width="100%"')
    md += [f'<a href="{esc(p["link"])}">{head}</a>' if p.get("link") else head, ""]
    buttons = CFG.get("buttons", [])
    if buttons:
        md += ["<p>"] + [f'  <a href="{esc(b["url"])}">{pic(f"btn-{i + 1}", b["label"], "height=\"40\"")}</a>'
                         for i, b in enumerate(buttons)] + ["</p>", ""]
    projects = CFG.get("projects", {})
    if projects.get("items"):
        md += [f'### {projects.get("title", "Projects")}', "", "<p>"]
        md += [f'  <a href="{esc(it["url"])}">{pic(f"repo-{i + 1}", it["name"] + ": " + it.get("description", ""), "width=\"49%\"")}</a>'
               for i, it in enumerate(projects["items"])]
        md += ["</p>", ""]
    if CFG.get("building", {}).get("show", False):
        md += [pic("building", CFG["building"].get("title", ""), 'width="100%"'), ""]
    tech = CFG.get("tech", {})
    if tech.get("show", False) and tech.get("icons"):
        md += [f'### {tech.get("title", "Tech stack")}', "",
               f'<img src="https://skillicons.dev/icons?i={",".join(tech["icons"])}&theme=dark" alt="{esc(", ".join(tech["icons"]))}" />', ""]
    ai = CFG.get("ai", {})
    if ai.get("show", False) and ai.get("items"):
        md += [f'### {ai.get("title", "AI tools")}', ""]
        if ai.get("text"):
            md += [esc(ai["text"]), ""]
        md += ["<p>"]
        for it in ai["items"]:
            label = quote(it["name"].replace("-", "--").replace("_", "__"))
            src = (f'https://img.shields.io/badge/{label}-{it.get("color", "555555").lstrip("#")}'
                   f'?style=for-the-badge&logo={quote(it.get("logo", ""))}&logoColor=white')
            md.append(f'  <img src="{esc(src)}" alt="{esc(it["name"])}" />')
        md += ["</p>", ""]
    footer_quote = CFG.get("footer", {}).get("quote")
    if footer_quote:
        md += [f"<sub><i>\"{esc(footer_quote)}\"</i></sub>", ""]
    (ROOT / "README.md").write_text("\n".join(md), encoding="utf-8")
    print(f"Wrote README.md and {len(files)} SVGs to {ASSETS}")


if __name__ == "__main__":
    main()
