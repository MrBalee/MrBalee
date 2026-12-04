"""Builds the SVG images in ../assets. Edit the data below, then run:

    python3 tools/build_assets.py

Needs fontTools and brotli (pip install fonttools brotli): the hero embeds subsets of
the portfolio's fonts (Instrument Sans, Instrument Serif, IBM Plex Mono, all SIL OFL)
so it renders the same everywhere.
"""
import base64
import io
import random
import re
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "tools" / "src"
OUT = ROOT / "assets"

# ---------------------------------------------------------------- data

NAME = "Muhammad Iqbal"
HANDLE = "codewithbale"
ROLE = "AI Engineer"
# Same taglines and timing as the portfolio hero (EncryptedLines in src/app/page.tsx).
LINES = [
    "Hello fellas! I'm here to help you.",
    "I craft digital experiences.",
    "I turn ideas into working solutions.",
    "Let's grow your business together.",
]
GLYPHS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789!@#$%^&*()_+-={}[];:<>?/"
REVEAL_MS = 42
HOLD_MS = 2400
ABOUT = "I build apps your team can keep running after I hand them over."
LOCATION = "Indonesia"

PROJECTS = [
    {
        "slug": "dyp",
        "n": "01",
        "title": "Dashboard Kesra PT. DYP",
        "desc": ["An employee portal for family protection", "claims and supporting document management."],
        "tags": ["Next.js", "Dashboard"],
        "image": "dyp.jpg",
    },
    {
        "slug": "halal-properti",
        "n": "02",
        "title": "Halal Properti",
        "desc": ["Sharia property sales in Pekanbaru: pick an open lot", "from an interactive siteplan. No bank, no interest."],
        "tags": ["Next.js", "Siteplan"],
        "image": "halal-properti.jpg",
    },
    {
        "slug": "nomad-archive",
        "n": "03",
        "title": "Nomad Archive",
        "desc": ["A digital archive for stories, places,", "and visual memories."],
        "tags": ["React", "Motion"],
    },
    {
        "slug": "ruang-rasa",
        "n": "04",
        "title": "Ruang Rasa",
        "desc": ["Warm editorial identity and web presence", "for a local culinary brand."],
        "tags": ["UI/UX", "Branding"],
    },
]

STACK = [
    ("TypeScript", "typescript.svg"),
    ("Next.js", "nextjs.svg"),
    ("React", None),
    ("Supabase", "supabase.svg"),
    ("PostgreSQL", "postgresql.svg"),
    ("Vercel", "vercel.svg"),
    ("Figma", None),
    ("Design Systems", None),
]

# Colors from the portfolio site (warm monochrome + stabilo highlight).
THEMES = {
    "dark": dict(bg="#0b0b0a", surface="#141413", surface2="#1c1c1a", text="#ecebe6", text2="#a8a7a0",
                 text3="#8a8982", line="#262624", line2="#3b3b38", mark="#c4f25e", markink="#0b0b0a"),
    "light": dict(bg="#f3f1ec", surface="#fbfaf7", surface2="#e9e6df", text="#161614", text2="#55534d",
                  text3="#686660", line="#dcd8cf", line2="#c2bdb2", mark="#b9ee4a", markink="#161614"),
}

SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
SERIF = "'Iowan Old Style', 'Palatino Linotype', Palatino, Georgia, serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

# ---------------------------------------------------------------- helpers


def b64(name, mime):
    return f"data:{mime};base64," + base64.b64encode((SRC / name).read_bytes()).decode()


def svg(w, h, label, body):
    label = escape(label)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-label="{label}"><title>{label}</title>{body}</svg>\n')


def write(name, content):
    (OUT / name).write_text(content, encoding="utf-8")


def icon(file, x, y, size, color):
    raw = (SRC / file).read_text()
    vb = re.search(r'viewBox="([^"]+)"', raw).group(1)
    inner = re.sub(r"^.*?<svg[^>]*>|</svg>\s*$", "", raw, flags=re.S)
    inner = re.sub(r"<title>.*?</title>", "", inner)
    inner = re.sub(r'fill="[^"]*"', "", inner)
    return (f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="{vb}" fill="{color}">{inner}</svg>')


def font_face(family, file, chars, wght=None):
    from fontTools.ttLib import TTFont
    from fontTools.subset import Subsetter, Options
    font = TTFont(SRC / "fonts" / file)
    if wght and "fvar" in font:
        from fontTools.varLib.instancer import instantiateVariableFont
        font = instantiateVariableFont(font, {"wght": wght})
    opts = Options()
    opts.flavor = "woff2"
    opts.layout_features = ["kern", "liga"]
    sub = Subsetter(opts)
    sub.populate(text="".join(sorted(set(chars))))
    sub.subset(font)
    font.flavor = "woff2"
    buf = io.BytesIO()
    font.save(buf)
    data = base64.b64encode(buf.getvalue()).decode()
    return f"@font-face{{font-family:'{family}';src:url(data:font/woff2;base64,{data}) format('woff2')}}"


def text_w(s, size):
    # rough width estimate for system sans
    return len(s) * size * 0.56


# ---------------------------------------------------------------- hero


def encrypted_lines(t, x, y, family=MONO, size=17):
    """Frame-by-frame copy of the portfolio's decrypting tagline, driven by CSS only
    (GitHub shows SVGs as images, so no JavaScript runs)."""
    rnd = random.Random(7)
    frames = []  # (decrypted, encrypted, duration_ms)
    for line in LINES:
        frames.append(("", "", REVEAL_MS))
        for n in range(1, len(line) + 1):
            noise = "".join(c if c == " " else rnd.choice(GLYPHS) for c in line[n:])
            frames.append((line[:n], noise, REVEAL_MS if n < len(line) else HOLD_MS + REVEAL_MS))
    total = sum(d for *_, d in frames)
    css = [f"  .tl text{{opacity:0;animation:{total}ms step-end infinite}} .tl .still{{animation:none}}"]
    els, start = [], 0
    for i, (dec, enc, d) in enumerate(frames):
        a, b = start / total * 100, (start + d) / total * 100
        start += d
        if not dec and not enc:
            continue
        css.append(f"  @keyframes t{i}{{0%{{opacity:0}}{a:.3f}%{{opacity:1}}{b:.3f}%{{opacity:0}}}} .tl .t{i}{{animation-name:t{i}}}")
        els.append(f'<text class="t{i}" x="{x}" y="{y}"><tspan fill="{t["text"]}">{escape(dec)}</tspan>'
                   f'<tspan fill="{t["text3"]}">{escape(enc)}</tspan></text>')
    css.append("  @media (prefers-reduced-motion:reduce){.tl text{animation:none!important} .tl .still{opacity:1}}")
    still = f'<text class="still" x="{x}" y="{y}" fill="{t["text"]}">{escape(LINES[0])}</text>'
    group = (f'<g class="tl" font-family="{family}" font-size="{size}" style="white-space:pre" aria-hidden="true">'
             + still + "".join(els) + "</g>")
    css_text = "\n".join(css).replace("{", "{{").replace("}", "}}")
    return group, css_text.replace("{{", "{").replace("}}", "}")


def hero(t):
    # Proportions measured from the portfolio's hero <h1> (globals.css: .hero h1, .hello,
    # .role-lead, mark, em), expressed in units of the h1 font size F.
    w, h = 1000, 440
    F, x0, top = 76, 56, 136
    status_y = top - 38
    hs, hm, hf = "'H Sans', " + SANS, "'H Mono', " + MONO, "'H Serif', " + SERIF
    photo = b64("portrait.jpg", "image/jpeg")
    mono_chars = GLYPHS + "".join(LINES) + f"@{HANDLE}"
    fonts = (font_face("H Sans", "InstrumentSans.woff2", "Hello, I'm Your", wght=500)
             + font_face("H Sans Text", "InstrumentSans.woff2", "Available for work", wght=400)
             + font_face("H Serif", "InstrumentSerif-Italic.woff2", "Iqbal" + ROLE)
             + font_face("H Mono", "IBMPlexMono-Regular.woff2", mono_chars))
    lines, line_css = encrypted_lines(t, x0 + 1, top + round(2.569 * F), family=hm, size=16)

    hello_y = top + 0.559 * F
    role_y = top + 1.637 * F
    mark_x, mark_w = x0 + 1.349 * F, 4.450 * F
    mark_top, mark_h = top + 0.667 * F, 1.223 * F
    bg_h = mark_h * 0.82
    bg_y = mark_top + (mark_h - bg_h) * 0.62
    em = 1.1 * F
    # 100deg CSS gradient: direction vector (sin 100°, -cos 100°)
    import math
    dx, dy = math.sin(math.radians(100)), -math.cos(math.radians(100))
    cx, cy = mark_x + mark_w / 2, bg_y + bg_h / 2
    half = (abs(mark_w * dx) + abs(bg_h * dy)) / 2
    gx1, gy1, gx2, gy2 = cx - dx * half, cy - dy * half, cx + dx * half, cy + dy * half
    L = 2 * half
    s1, s2 = 0.08 * em / L, 0.14 * em / L
    r1, r2, r3, r4 = 0.12 * em, 0.30 * em, 0.16 * em, 0.26 * em  # tl, tr, br, bl
    mx, my, mw, mh = mark_x, mark_top, mark_w, mark_h
    clip = (f"M{mx + r1},{my} H{mx + mw - r2} Q{mx + mw},{my} {mx + mw},{my + r2} V{my + mh - r3} "
            f"Q{mx + mw},{my + mh} {mx + mw - r3},{my + mh} H{mx + r4} Q{mx},{my + mh} {mx},{my + mh - r4} "
            f"V{my + r1} Q{mx},{my} {mx + r1},{my} Z")
    body = f"""
<style>
  {fonts}
  .float{{animation:f 6s ease-in-out infinite;transform-box:view-box;transform-origin:826px 205px}}
  @keyframes f{{0%,100%{{transform:translateY(0) rotate(-.6deg)}}50%{{transform:translateY(-9px) rotate(.6deg)}}}}
{line_css}
  @media (prefers-reduced-motion:reduce){{.float{{animation:none}}}}
</style>
<defs><clipPath id="ph"><rect x="700" y="48" width="252" height="315" rx="18"/></clipPath>
<clipPath id="mk"><path d="{clip}"/></clipPath>
<linearGradient id="hl" gradientUnits="userSpaceOnUse" x1="{gx1:.2f}" y1="{gy1:.2f}" x2="{gx2:.2f}" y2="{gy2:.2f}">
<stop offset="{s1:.4f}" stop-color="{t["mark"]}" stop-opacity="0"/><stop offset="{s2:.4f}" stop-color="{t["mark"]}"/>
<stop offset="{1 - s2:.4f}" stop-color="{t["mark"]}"/><stop offset="{1 - s1:.4f}" stop-color="{t["mark"]}" stop-opacity="0"/></linearGradient>
<pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="1" fill="{t["line2"]}"/></pattern></defs>
<rect width="{w}" height="{h}" rx="24" fill="{t["bg"]}"/>
<rect width="{w}" height="{h}" rx="24" fill="url(#dots)" opacity=".55"/>
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="23.5" fill="none" stroke="{t["line"]}"/>

<circle cx="{x0 + 4}" cy="{status_y - 5}" r="3.5" fill="{t["text2"]}"/>
<text x="{x0 + 18}" y="{status_y}" font-family="'H Sans Text', {SANS}" font-size="15" fill="{t["text2"]}">Available for work</text>

<text x="{x0}" y="{hello_y:.1f}" font-family="{hs}" font-size="{0.6 * F}" font-weight="500" fill="{t["text"]}" letter-spacing="{-0.04 * 0.6 * F:.2f}">Hello, I'm <tspan font-family="{hf}" font-size="{0.672 * F:.1f}" font-weight="400" letter-spacing="{-0.01 * 0.672 * F:.2f}" fill="{t["text2"]}">Iqbal</tspan></text>
<text x="{x0}" y="{role_y:.1f}" font-family="{hs}" font-size="{0.6 * F}" font-weight="500" fill="{t["text"]}" letter-spacing="{-0.04 * 0.6 * F:.2f}">Your</text>
<rect x="{mx}" y="{bg_y:.1f}" width="{mw}" height="{bg_h:.1f}" fill="url(#hl)" clip-path="url(#mk)"/>
<text x="{x0 + 1.449 * F:.1f}" y="{role_y:.1f}" font-family="{hf}" font-size="{em:.1f}" letter-spacing="{-0.02 * em:.2f}" fill="#121210">{ROLE}</text>
{lines}

<text x="944" y="404" text-anchor="end" font-family="{hm}" font-size="13" fill="{t["text3"]}">@{HANDLE}</text>

<g class="float">
<rect x="696" y="44" width="260" height="323" rx="21" fill="{t["surface"]}" stroke="{t["line2"]}"/>
<image href="{photo}" x="700" y="48" width="252" height="315" preserveAspectRatio="xMidYMid slice" clip-path="url(#ph)"/>
</g>
"""
    return svg(w, h, f"{NAME}. Your {ROLE}. {' '.join(LINES)}", body)


# ---------------------------------------------------------------- section heading


def heading(t, index, label, title, em, w=1000, h=120):
    body = f"""
<rect width="{w}" height="{h}" fill="{t["bg"]}" rx="18"/>
<text x="24" y="42" font-family="{MONO}" font-size="13" fill="{t["text3"]}">{index} — {escape(label)}</text>
<line x1="24" y1="58" x2="{w - 24}" y2="58" stroke="{t["line"]}"/>
<text x="24" y="100" font-family="{SANS}" font-size="32" font-weight="600" fill="{t["text"]}" letter-spacing="-.6">{escape(title)} <tspan font-family="{SERIF}" font-style="italic" font-weight="400">{escape(em)}</tspan></text>
"""
    return svg(w, h, f"{label}. {title} {em}", body)


# ---------------------------------------------------------------- project cards


def card(t, p):
    w, h = 500, 330
    if p.get("image"):
        img = b64(p["image"], "image/jpeg")
        cover = (f'<clipPath id="c-{p["slug"]}"><rect x="14" y="14" width="{w - 28}" height="170" rx="12"/></clipPath>'
                 f'<image href="{img}" x="14" y="14" width="{w - 28}" height="170" preserveAspectRatio="xMidYMin slice" clip-path="url(#c-{p["slug"]})"/>'
                 f'<rect x="14.5" y="14.5" width="{w - 29}" height="169" rx="11.5" fill="none" stroke="{t["line"]}"/>')
    else:
        cover = (f'<rect x="14" y="14" width="{w - 28}" height="170" rx="12" fill="{t["surface2"]}"/>'
                 f'<text x="34" y="62" font-family="{MONO}" font-size="14" fill="{t["text3"]}">{p["n"]}</text>'
                 f'<text x="34" y="160" font-family="{SERIF}" font-style="italic" font-size="40" fill="{t["text"]}">{escape(p["title"])}</text>')
    tags, x = "", 24
    for tag in p["tags"]:
        tw = text_w(tag, 12) + 22
        tags += (f'<rect x="{x}" y="288" width="{tw}" height="24" rx="12" fill="none" stroke="{t["line2"]}"/>'
                 f'<text x="{x + tw / 2}" y="304" text-anchor="middle" font-family="{MONO}" font-size="12" fill="{t["text2"]}">{escape(tag)}</text>')
        x += tw + 8
    desc = "".join(f'<text x="24" y="{252 + i * 20}" font-family="{SANS}" font-size="14" fill="{t["text2"]}">{escape(l)}</text>'
                   for i, l in enumerate(p["desc"]))
    body = f"""
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="18" fill="{t["surface"]}" stroke="{t["line"]}"/>
{cover}
<text x="24" y="222" font-family="{SANS}" font-size="20" font-weight="600" fill="{t["text"]}">{escape(p["title"])}</text>
<text x="{w - 24}" y="222" text-anchor="end" font-family="{SANS}" font-size="18" fill="{t["text3"]}">↗</text>
{desc}
{tags}
"""
    return svg(w, h, f"{p['title']}: {' '.join(p['desc'])}", body)


# ---------------------------------------------------------------- stack


def stack(t):
    w, h = 1000, 230
    chips, x, y = "", 24, 130
    for name, file in STACK:
        has = file is not None
        cw = text_w(name, 15) + (58 if has else 36)
        if x + cw > w - 24:
            x, y = 24, y + 54
        chips += f'<rect x="{x}" y="{y}" width="{cw}" height="42" rx="21" fill="{t["surface"]}" stroke="{t["line"]}"/>'
        tx = x + 18
        if has:
            chips += icon(file, x + 16, y + 12, 18, t["text"])
            tx = x + 42
        chips += f'<text x="{tx}" y="{y + 26}" font-family="{SANS}" font-size="15" fill="{t["text"]}">{escape(name)}</text>'
        x += cw + 10
    h = y + 66
    body = f"""
<rect width="{w}" height="{h}" fill="{t["bg"]}" rx="18"/>
<text x="24" y="42" font-family="{MONO}" font-size="13" fill="{t["text3"]}">02 — Tech stack</text>
<line x1="24" y1="58" x2="{w - 24}" y2="58" stroke="{t["line"]}"/>
<text x="24" y="100" font-family="{SANS}" font-size="32" font-weight="600" fill="{t["text"]}" letter-spacing="-.6">Tools I <tspan font-family="{SERIF}" font-style="italic" font-weight="400">build with</tspan></text>
{chips}
"""
    return svg(w, h, "Tech stack: " + ", ".join(n for n, _ in STACK), body)


# ---------------------------------------------------------------- contact


def contact(t):
    w, h = 1000, 200
    body = f"""
<rect width="{w}" height="{h}" rx="24" fill="{t["text"]}"/>
<text x="48" y="92" font-family="{SANS}" font-size="38" font-weight="600" fill="{t["bg"]}" letter-spacing="-.8">Have a project or <tspan font-family="{SERIF}" font-style="italic" font-weight="400">a role in mind?</tspan></text>
<text x="48" y="138" font-family="{SANS}" font-size="16" fill="{t["bg"]}" opacity=".7">{escape(ABOUT)}</text>
<rect x="736" y="112" width="216" height="48" rx="24" fill="{t["mark"]}"/>
<text x="844" y="142" text-anchor="middle" font-family="{SANS}" font-size="15" font-weight="600" fill="{t["markink"]}">Book a consultation ↗</text>
"""
    return svg(w, h, "Have a project or a role in mind? Book a consultation.", body)


# ---------------------------------------------------------------- buttons


def button(label, file=None):
    t = THEMES["dark"]
    w = text_w(label, 14) + (60 if file else 40)
    ic = icon(file, 18, 11, 16, t["text"]) if file else ""
    tx = 42 if file else 20
    body = (f'<rect x=".5" y=".5" width="{w - 1}" height="39" rx="20" fill="{t["surface"]}" stroke="{t["line2"]}"/>{ic}'
            f'<text x="{tx}" y="25" font-family="{SANS}" font-size="14" font-weight="500" fill="{t["text"]}">{escape(label)}</text>')
    return svg(round(w), 40, label, body)


def main():
    OUT.mkdir(exist_ok=True)
    for mode, t in THEMES.items():
        write(f"hero-intro-{mode}.svg", hero(t))
        write(f"work-{mode}.svg", heading(t, "01", "Selected work", "Things I’ve", "designed & shipped"))
        write(f"stack-{mode}.svg", stack(t))
        write(f"contact-{mode}.svg", contact(t))
        for p in PROJECTS:
            write(f"project-{p['slug']}-{mode}.svg", card(t, p))
    write("button-cal.svg", button("Book a call ↗"))
    print("built", len(list(OUT.glob("*.svg"))), "files")


if __name__ == "__main__":
    main()
