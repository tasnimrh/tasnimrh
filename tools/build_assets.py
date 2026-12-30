"""Builds the header and buttons for the profile README.

Run:  pip install fonttools uharfbuzz brotli  &&  python tools/build_assets.py

GitHub shows README SVGs through an <img> tag, which cannot load web fonts, so every
piece of text is converted to vector outlines.
"""
import os
import urllib.request

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, ".cache")
OUT = os.path.join(HERE, "..", "assets")
os.makedirs(CACHE, exist_ok=True)
os.makedirs(OUT, exist_ok=True)

# Outfit (SIL Open Font License), the typeface of the site. Fetched once and cached, not
# committed, since only its outlines end up in the SVGs.
GF = "https://raw.githubusercontent.com/google/fonts/main/ofl/"
FONT_URLS = {
    "Outfit.ttf": GF + "outfit/Outfit%5Bwght%5D.ttf",
}
for _name, _url in FONT_URLS.items():
    _path = os.path.join(CACHE, _name)
    if not os.path.exists(_path):
        urllib.request.urlretrieve(_url, _path)

W = 880  # close to the README column width on desktop, so type renders near 1:1

INK, MUTED, RULE, GREEN, GOLD = "#14181D", "#56606B", "#DDE2E7", "#0F7B63", "#8F6200"
THEMES = {"light": dict(ink=INK, muted=MUTED, rule=RULE, soft="#F6F8FA")}


class Face:
    """One static instance of a variable font, shaped with HarfBuzz."""

    def __init__(self, key, file, **axes):
        self.key = key
        path = os.path.join(CACHE, key + ".ttf")
        tt = TTFont(os.path.join(CACHE, file))
        if axes:
            tt = instancer.instantiateVariableFont(tt, axes)
        tt.save(path)
        self.tt = TTFont(path)
        self.gs = self.tt.getGlyphSet()
        self.upm = self.tt["head"].unitsPerEm
        self.hb = hb.Font(hb.Face(hb.Blob.from_file_path(path)))

    def shape(self, text):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hb, buf, {"kern": True, "liga": True})
        return [(i.codepoint, p.x_advance, p.x_offset, p.y_offset)
                for i, p in zip(buf.glyph_infos, buf.glyph_positions)]


FACES = {
    "D": Face("D", "Outfit.ttf", wght=200),   # name, matches the site
    "T": Face("T", "Outfit.ttf", wght=300),   # header tagline and figures
    "H": Face("H", "Outfit.ttf", wght=400),   # titles
    "L": Face("L", "Outfit.ttf", wght=300),   # prose
    "S": Face("S", "Outfit.ttf", wght=500),   # prose, strong
    "M": Face("M", "Outfit.ttf", wght=400),   # data and labels
    "N": Face("N", "Outfit.ttf", wght=400),   # data, strong
}


class Svg:
    def __init__(self, h, theme, title, desc, css=""):
        self.w = W
        self.h, self.t, self.theme = h, THEMES[theme], theme
        self.title, self.desc, self.css = title, desc, css
        self.defs, self.used, self.body = [], set(), []

    def c(self, name):
        return self.t.get(name, name)

    def width(self, face, text, size, track=0.0):
        f = FACES[face]
        s = size / f.upm
        return sum(a for _, a, _, _ in f.shape(text)) * s + track * size * len(text)

    def text(self, face, text, x, y, size, color="ink", anchor="start", track=0.0, cls=None):
        f = FACES[face]
        s = size / f.upm
        if anchor != "start":
            w = self.width(face, text, size, track)
            x -= w if anchor == "end" else w / 2
        pen_x, uses = 0.0, []
        for gid, adv, xo, yo in f.shape(text):
            gname = f.tt.getGlyphName(gid)
            ref = f"{f.key}{gid}"
            if ref not in self.used:
                pen = SVGPathPen(f.gs, ntos=lambda v: str(int(round(v))))
                f.gs[gname].draw(pen)
                self.used.add(ref)
                self.defs.append(f'<path id="{ref}" d="{pen.getCommands()}"/>')
            if gname != "space":
                uses.append(f'<use href="#{ref}" x="{pen_x + xo:.0f}"' + (f' y="{yo}"' if yo else "") + "/>")
            pen_x += adv + track * f.upm
        k = f' class="{cls}"' if cls else ""
        self.body.append(f'<g{k} fill="{self.c(color)}" transform="translate({x:.1f} {y:.1f}) '
                         f'scale({s:.5f} {-s:.5f})">' + "".join(uses) + "</g>")
        return pen_x * s

    def raw(self, s):
        self.body.append(s)

    def line(self, x1, y1, x2, y2, color="rule", w=1, dash=None, cls=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        k = f' class="{cls}"' if cls else ""
        self.raw(f'<path{k} d="M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}" stroke="{self.c(color)}" '
                 f'stroke-width="{w}" fill="none" stroke-linecap="round"{d}/>')

    def rect(self, x, y, w, h, r=0, fill="soft", stroke=None, dash=None, cls=None):
        st = f' stroke="{self.c(stroke)}"' if stroke else ""
        da = f' stroke-dasharray="{dash}"' if dash else ""
        k = f' class="{cls}"' if cls else ""
        self.raw(f'<rect{k} x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" '
                 f'fill="{self.c(fill)}"{st}{da}/>')

    def dot(self, cx, cy, r, color, hollow=False, cls=None):
        k = f' class="{cls}"' if cls else ""
        if hollow:
            self.raw(f'<circle{k} cx="{cx:.1f}" cy="{cy:.1f}" r="{r - 0.6:.2f}" fill="none" '
                     f'stroke="{self.c(color)}" stroke-width="1.2"/>')
        else:
            self.raw(f'<circle{k} cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.2f}" fill="{self.c(color)}"/>')

    def save(self, name):
        style = (f"<style>{self.css}@media (prefers-reduced-motion:reduce)"
                 f"{{*{{animation:none!important}}}}</style>") if self.css else ""
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" '
               f'height="{self.h}" role="img" aria-labelledby="t d"><title id="t">{self.title}</title>'
               f'<desc id="d">{self.desc}</desc>{style}<defs>{"".join(self.defs)}</defs>'
               f'{"".join(self.body)}</svg>')
        with open(os.path.join(OUT, name), "w") as fh:
            fh.write(svg)
        return len(svg)


PHRASES = ["data pipelines", "machine learning models", "AI agents", "financial forecasts"]


def header(small=False):
    """Name, one sentence whose middle changes, and four facts. Type only, light in both GitHub themes.

    The small version is served to phones, where the wide one would shrink too far to read.
    """
    h, n, each = 340 if small else 300, len(PHRASES), 2.6
    width, left, size = (440, 26, 25) if small else (W, 40, 32)
    total = n * each
    a, b = 100 / n, 100 * .35 / total
    css = (f"@keyframes c{{0%{{opacity:0;transform:translateY(9px)}}{b:.1f}%,{a - b:.1f}%{{opacity:1;transform:none}}"
           f"{a:.1f}%,100%{{opacity:0;transform:translateY(-9px)}}}}"
           f".p{{opacity:0;animation:c {total}s ease-out infinite}}"
           f"@keyframes u{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}"
           f".u{{transform-box:fill-box;transform-origin:left;animation:u {each}s linear infinite}}"
           "@media(prefers-reduced-motion:reduce){.p,.u{animation:none}.p0{opacity:1}}")
    s = Svg(h, "light", "Tasnim Hassan",
            "Tasnim Hassan. I build data pipelines, machine learning models, AI agents and financial forecasts, with a "
            "finance professional's eye. 120 million pound plus revenue portfolio reported on at Informa. Nearly four "
            "years in London finance. 6 data and AI projects. McGill MMA, GPA 4.0, graduating 2027.", css)
    s.w = width
    s.raw(f'<rect x=".5" y=".5" width="{width - 1}" height="{h - 1}" rx="16" fill="#FFFFFF" stroke="{RULE}"/>')
    s.text("D", "Tasnim Hassan", left - 2, 64 if small else 82, 46 if small else 58, track=-0.01)
    y1, y2 = (106, 146) if small else (136, 186)
    lead = s.text("T", "I build", left, y1, size, track=-0.015)
    for i, phrase in enumerate(PHRASES):
        s.raw(f'<g class="p p{i}" style="animation-delay:{i * each:.1f}s">')
        s.text("H", phrase, left + lead + size * .28, y1, size, GREEN, track=-0.015)
        s.raw("</g>")
    s.raw(f'<rect class="u" x="{left + lead + size * .28:.0f}" y="{y1 + 11}" width="{270 if small else 340}" height="2" rx="1" fill="{GREEN}"/>')
    s.text("T", "with a finance professional\u2019s eye.", left, y2, size, track=-0.015)
    y, per = (172, 2) if small else (216, 4)
    cw = (width - 2 * left + 4) / per
    s.line(left, y, width - left, y, "rule", 1)
    facts = [("\u00a3120M+", "revenue portfolio reported on", GOLD), ("London", "nearly four years in finance", GOLD),
             ("6", "data and AI projects", GREEN), ("McGill", "MMA, GPA 4.0, 2027", GREEN)]
    for i, (v, t, col) in enumerate(facts):
        x, yy = left + (i % per) * cw, y + (i // per) * 74
        s.text("T", v, x, yy + 38, 27, col, track=-0.02)
        s.text("H", t, x, yy + 60, 13, "muted")
    return s.save("header-small.svg" if small else "header.svg")


def button(name, text, primary=False):
    probe = Svg(44, "light", text, text)
    w = round(probe.width("H", text, 16)) + 40
    s = Svg(44, "light", text, text)
    s.raw(f'<rect x=".5" y=".5" width="{w - 1}" height="43" rx="10" fill="{GREEN if primary else "#FFFFFF"}" '
          f'stroke="{GREEN if primary else RULE}"/>')
    s.text("H", text, 20, 27.5, 16, "#FFFFFF" if primary else INK)
    s.w = w
    return s.save(f"button-{name}.svg")


if __name__ == "__main__":
    print("header", header(), header(small=True), "bytes")
    button("portfolio", "Explore my portfolio", True)
    button("resume", "Resume")
    button("linkedin", "LinkedIn")
    button("email", "Email me")
