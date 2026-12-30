"""Builds the artwork for the profile README.

Run:  pip install fonttools uharfbuzz brotli  &&  python tools/build_assets.py

GitHub shows README SVGs through an <img> tag, which cannot load web fonts, so every
piece of text is converted to vector outlines. Each asset is written in a light and a
dark version with a transparent background, so it sits on the page in either theme.

The review-budget chart is drawn from real results: the locked
final model from the Olist project, scored on the held-out test set (olist-curve.json,
olist_sample.json, exported from notebook 05).
"""
import json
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

CURVE = json.load(open(os.path.join(HERE, "olist-curve.json")))
SAMPLE = json.load(open(os.path.join(HERE, "olist_sample.json")))

W = 880  # close to the README column width on desktop, so type renders near 1:1

THEMES = {
    "dark": dict(ink="#E6EDF3", muted="#9198A1", dim="#6E7681", rule="#30363D", soft="#151B23",
                 accent="#7EE0C3", miss="#F08C8C", warn="#E3B46C", bg="#0D1117"),
    "light": dict(ink="#1F2328", muted="#59636E", dim="#818B98", rule="#D1D9E0", soft="#F6F8FA",
                  accent="#0F7B63", miss="#C8473F", warn="#9A6700", bg="#FFFFFF"),
}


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
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {self.h}" width="{W}" '
               f'height="{self.h}" role="img" aria-labelledby="t d"><title id="t">{self.title}</title>'
               f'<desc id="d">{self.desc}</desc>{style}<defs>{"".join(self.defs)}</defs>'
               f'{"".join(self.body)}</svg>')
        with open(os.path.join(OUT, name), "w") as fh:
            fh.write(svg)
        return len(svg)


def label(s, x, y, text, color="dim"):
    s.text("M", text, x, y, 11, color)


# ---------------------------------------------------------------- hero

def hero():
    """The first screen of the site as a moving picture: raw data, a quality gate, a model, decisions.

    One dark card for both GitHub themes. Moving dots are hidden for people who prefer reduced motion.
    """
    import random
    rnd = random.Random(7)
    h, mint, sun, rose, ink, grey = 392, "#7EE0C3", "#F0C987", "#FF8F8F", "#EDEDEF", "#7C8591"
    css = ("@keyframes d{to{transform:translate(7px,-5px)}}@keyframes e{to{transform:translate(-6px,6px)}}"
           ".d{animation:d 4s ease-in-out infinite alternate}.e{animation:e 5s ease-in-out infinite alternate}"
           "@keyframes g{0%,100%{opacity:.55}50%{opacity:1}}.g{animation:g 2.4s ease-in-out infinite}"
           "@media(prefers-reduced-motion:reduce){.m{display:none}.d,.e,.g{animation:none}}")
    s = Svg(h, "dark", "Tasnim Hassan",
            "Tasnim Hassan. I build data and AI systems with a finance professional's eye. An animation of raw data "
            "passing a quality gate and a model to become decisions. 120 million pound plus revenue portfolio "
            "reported on at Informa PLC; corporate finance in London at Informa, Assembly Global and KPMG; "
            "6 data and AI projects; McGill MMA candidate, GPA 4.0, graduating 2027.", css)
    s.t = dict(s.t, muted="#B4BAC3", ink=ink)
    s.raw(f'<rect width="{W}" height="{h}" rx="18" fill="#060708"/>')
    # raw data on the left of the picture
    x0, x1, top, bot = 408, 560, 26, 272
    for k in range(8):
        dots = "".join(f"M{rnd.uniform(x0, x1):.0f} {rnd.uniform(top, bot):.0f}h.01" for _ in range(85))
        s.raw(f'<path class="{"d" if k % 2 else "e"}" style="animation-delay:-{k * .7:.1f}s" d="{dots}" '
              f'stroke="{rose if k == 7 else grey}" stroke-width="{2 if k == 7 else 1.7}" '
              f'stroke-linecap="round" opacity="{.8 if k == 7 else .35 + .06 * k:.2f}"/>')
    # the fade that keeps the text side clear
    s.defs.append('<linearGradient id="fade"><stop stop-color="#060708"/><stop offset="1" stop-color="#060708" '
                  'stop-opacity="0"/></linearGradient>')
    s.raw(f'<rect x="{x0 - 14}" y="14" width="84" height="272" fill="url(#fade)"/>')
    # the model
    cols = [(604, 7), (682, 9), (760, 7), (832, 3)]
    nodes = [[(x + (6 if (i * 7 + c) % 3 == 0 else -4), 149 + ((i + .5) / n - .5) * (232 if c < 3 else 128))
              for i in range(n)] for c, (x, n) in enumerate(cols)]
    edges = [(a, b) for c in range(3) for a in nodes[c] for b in nodes[c + 1] if abs(a[1] - b[1]) < (62 if c < 2 else 90)]
    s.raw('<path d="' + "".join(f"M{a[0]} {a[1]:.0f}C{(a[0] + b[0]) / 2:.0f} {a[1]:.0f} {(a[0] + b[0]) / 2:.0f} "
          f'{b[1]:.0f} {b[0]} {b[1]:.0f}' for a, b in edges) +
          f'" fill="none" stroke="{mint}" stroke-width=".7" stroke-dasharray=".1 4.5" stroke-linecap="round" opacity=".5"/>')
    for c, col in enumerate(nodes):
        for i, (x, y) in enumerate(col):
            s.raw(f'<circle class="g" style="animation-delay:-{(c * .5 + i * .23) % 2.4:.2f}s" cx="{x}" cy="{y:.0f}" '
                  f'r="{7 if c == 3 else 5}" fill="{mint if c == 3 else ink}"/>')
    # records in motion: good ones reach a decision, bad ones drop at the gate
    s.raw('<g class="m">')
    for k in range(150):
        y = rnd.uniform(top, bot)
        dur = rnd.uniform(5.5, 8.5)
        start = f"-{rnd.uniform(0, dur):.1f}s"
        if k % 6 == 0:
            d = f"M{x0} {y:.0f}L566 {y:.0f}Q584 {y:.0f} 588 {bot + 14}"
            s.raw(f'<circle r="1.9" fill="{rose}"><animateMotion dur="{dur * .7:.1f}s" begin="{start}" '
                  f'repeatCount="indefinite" path="{d}"/><animate attributeName="opacity" values="0;1;1;0" '
                  f'keyTimes="0;.12;.8;1" dur="{dur * .7:.1f}s" begin="{start}" repeatCount="indefinite"/></circle>')
            continue
        p = min(nodes[0], key=lambda n: abs(n[1] - y) + rnd.uniform(0, 24))
        d, q = f"M{x0} {y:.0f}C{x1 - 20} {y:.0f} {x1 - 10} {p[1]:.0f} {p[0]} {p[1]:.0f}", p
        for c in range(1, 4):
            near = [n for n in nodes[c] if abs(n[1] - q[1]) < (62 if c < 3 else 90)] or nodes[c]
            n = rnd.choice(near)
            m = (q[0] + n[0]) / 2
            d += f"C{m:.0f} {q[1]:.0f} {m:.0f} {n[1]:.0f} {n[0]} {n[1]:.0f}"
            q = n
        s.raw(f'<circle r="1.6" fill="{ink}"><animateMotion dur="{dur:.1f}s" begin="{start}" repeatCount="indefinite" '
              f'path="{d}"/><animate attributeName="fill" values="{grey};{ink};{mint};{mint}" keyTimes="0;.4;.8;1" '
              f'dur="{dur:.1f}s" begin="{start}" repeatCount="indefinite"/><animate attributeName="opacity" '
              f'values="0;1;1;0" keyTimes="0;.1;.95;1" dur="{dur:.1f}s" begin="{start}" repeatCount="indefinite"/></circle>')
    s.raw("</g>")
    # words
    s.text("D", "Tasnim Hassan", 34, 92, 52, track=-0.01)
    for i, line in enumerate(("I build data and AI", "systems with a finance", "professional\u2019s eye.")):
        s.text("T", line, 35, 142 + i * 37, 31, track=-0.015)
    s.text("L", "Montreal, open to relocating across Canada", 36, 252, 14.5, "muted")
    # the same four facts as the site; gold is finance, green is technology
    y0, cw = 304, (W - 36) / 4
    s.raw(f'<rect x="18.5" y="{y0 - .5}" width="{W - 37}" height="70" rx="13" fill="#0B0F10" stroke="#FFFFFF" stroke-opacity=".13"/>')
    band = [("\u00a3120M+", "revenue portfolio", "I reported on", sun), ("London", "Informa, KPMG,", "Assembly Global", sun),
            ("6", "data and AI projects,", "pipelines to agents", mint), ("McGill", "MMA candidate,", "GPA 4.0, 2027", mint)]
    for i, (v, a, b, col) in enumerate(band):
        x = 18 + i * cw
        if i:
            s.raw(f'<path d="M{x:.0f} {y0}v69" stroke="#FFFFFF" stroke-opacity=".13"/>')
        w = s.text("T", v, x + 15, y0 + 43, 25, col, track=-0.02)
        s.text("L", a, x + 24 + w, y0 + 31, 12, "muted")
        s.text("L", b, x + 24 + w, y0 + 48, 12, "muted")
    return s.save("hero.svg")


# ---------------------------------------------------------------- project strips

def frame(s, idx, ctx, title, desc, facts, url):
    s.line(0, 1, W, 1, "rule", 1)
    label(s, 0, 30, f"{idx}  /  {ctx}")
    s.text("H", title, -1, 68, 30, track=-0.03)
    y = 100
    for ln in desc:
        s.text("L", ln, 0, y, 15)
        y += 22
    y += 14
    for k, v in facts:
        w = s.text("N", k, 0, y, 12, "accent" if k == facts[0][0] else "ink")
        s.text("M", v, max(w, 64) + 10, y, 12, "muted")
        y += 20
    s.text("M", url, 0, s.h - 14, 11, "dim")


def origin(theme):
    """One real Apache ZooKeeper bug: its cause, the 22 releases that shipped it, the fix, and the branch without it."""
    import math
    css = ("@keyframes o{0%,8%{opacity:.25}16%,88%{opacity:1}100%{opacity:.25}}.o{animation:o 7s ease-in-out infinite both}"
           "@media(prefers-reduced-motion:reduce){.o{animation:none}}")
    s = Svg(292, theme, "Origin",
            "Origin is a Jira app and AI agent that traces a fixed bug to its cause and to every release and branch "
            "still carrying it. Shown: one Apache ZooKeeper bug introduced in 2019, shipped in 22 releases, fixed in "
            "2026, and still present in the 3.8 branch. All 52 branch verdicts matched Apache's records.", css)
    frame(s, "01", "atlassian codegeist 2026", "Origin",
          ["When a bug is fixed, who still has it? This Jira app and",
           "AI agent trace a bug back to its cause, then forward to",
           "every release and branch that still carries it."],
          [("52 of 52", "branch verdicts matched Apache's records"),
           ("59.6%", "first-pick cause accuracy on 52 real bugs"),
           ("my part", "solo: design, code, tests")],
          "github.com/tasnimrh/origin")
    L, R = 430, W
    s.rect(L, 14, R - L, 250, 10, "soft")
    label(s, L + 16, 38, "one real bug, traced")
    s.text("M", "apache zookeeper", R - 16, 38, 11, "dim", "end")
    s.line(L, 52, R, 52, "rule", 1)
    pts = [(526 + i * 10.4, 152 - 34 * math.sin(i / 21 * math.tau * 1.5)) for i in range(22)]
    cause, fix, miss = (478, 152), (814, 104), (814, 206)
    for a, b in [(cause, pts[0]), (pts[-1], fix), (pts[-1], miss)]:
        s.line(*a, *b, "dim", 1.2, dash="1 4")
    def bead(x, y, rad, col, k):
        s.raw(f'<circle class="o" style="animation-delay:{k * .09:.2f}s" cx="{x:.1f}" cy="{y:.1f}" r="{rad}" fill="{s.c(col)}"/>')
    bead(*cause, 11, "warn", 0)
    for i, (x, y) in enumerate(pts):
        bead(x, y, 4.6, "ink", i + 2)
    bead(*fix, 11, "accent", 26)
    bead(*miss, 11, "miss", 28)
    s.text("M", "cause, 2019", cause[0], 184, 11.5, "muted", "middle")
    s.text("M", "22 releases shipped it", 635, 206, 11.5, "muted", "middle")
    s.text("M", "fixed, 2026", fix[0], 82, 11.5, "accent", "middle")
    s.text("M", "3.8 still has it", miss[0], 238, 11.5, "miss", "middle")
    return s.save(f"origin-{theme}.svg")


def brandpulse(theme):
    css = ("@keyframes g{from{transform:scaleX(0)}to{transform:scaleX(1)}}"
           ".bar{transform-box:fill-box;transform-origin:left center}"
           "@keyframes f{from{opacity:0}to{opacity:1}}")
    stages = [("matched a brand", 2668, "dim", "first run"),
              ("a link is not a mention", 1824, "ink", "-844"),
              ("bots and ads removed", 1521, "accent", "-303")]
    for i in range(len(stages)):
        css += f".b{i}{{animation:g .8s cubic-bezier(.2,.7,.2,1) {0.3 + i * 0.35:.2f}s both}}"
        css += f".t{i}{{animation:f .4s ease-out {0.5 + i * 0.35:.2f}s both}}"
    s = Svg(292, theme, "Brand Pulse",
            "Most brand-sentiment demos count mentions and stop; this one streams live Bluesky posts through Kafka into Databricks and audits every alert. "
            "In one evening, 359,699 posts produced 2,668 brand matches. Ignoring links cut that to 1,824 and "
            "removed a false alert; filtering bots and ads left 1,521 real mentions.", css)
    frame(s, "02", "personal project, live data", "Brand Pulse",
          ["Most brand-sentiment demos count mentions and stop.",
           "This one streams live Bluesky posts through Kafka into",
           "Databricks and audits every alert before trusting it."],
          [("359,699", "posts streamed live in one evening"),
           ("17%", "of brand mentions were bots or ads"),
           ("my part", "solo: producer, pipeline, detection, tests")],
          "github.com/tasnimrh/brand-pulse")
    L, R = 430, W
    s.rect(L, 14, R - L, 250, 10, "soft")
    label(s, L + 16, 38, "first live run")
    s.text("M", "bluesky to kafka to delta", R - 16, 38, 11, "dim", "end")
    s.line(L, 52, R, 52, "rule", 1)
    s.text("L", "posts streamed", L + 16, 80, 13.5)
    s.text("N", "359,699", R - 16, 80, 12, "ink", "end")
    bw = R - L - 32
    for i, (k, v, col, note) in enumerate(stages):
        y = 112 + i * 44
        s.raw(f'<g class="t{i}">')
        s.text("L", k, L + 16, y, 13.5, "ink" if i else "muted")
        s.text("N", f"{v:,}", R - 16, y, 12, "accent" if col == "accent" else "ink", "end")
        nw = s.width("N", f"{v:,}", 12)
        s.text("M", note, R - 16 - nw - 10, y, 10.5, "miss" if note.startswith("-") else "dim", "end")
        s.raw("</g>")
        s.raw(f'<rect class="bar b{i}" x="{L + 16}" y="{y + 9}" width="{bw * v / 2668:.1f}" height="6" rx="3" '
              f'fill="{s.c(col)}" opacity="{0.9 if col == "accent" else 0.55}"/>')
    s.line(L + 16, 238, R - 16, 238, "rule", 1)
    s.text("M", "false alerts after the link rule", L + 16, 256, 11, "muted")
    s.text("N", "1 to 0", R - 16, 256, 11.5, "accent", "end")
    return s.save(f"brandpulse-{theme}.svg")


def olist(theme):
    s = Svg(292, theme, "Late-delivery risk at order approval",
            "A model that ranks e-commerce orders by their risk of arriving late, using only what is known when "
            "the order is approved. On the held-out test set, reviewing the riskiest 10% of orders catches 36.1% "
            "of late deliveries. The panel shows 1,600 real test-set orders sorted by predicted risk.",
            "@keyframes f{from{opacity:0}to{opacity:1}}"
            + "".join(f".r{r}{{animation:f .35s ease-out {0.2 + r * 0.03:.2f}s both}}" for r in range(40)))
    frame(s, "03", "olist e-commerce, mcgill enterprise data science", "Late-delivery risk",
          ["Late orders earn 2.2 stars, on-time 4.3. Ranks",
           "orders by late risk at approval, so operations",
           "review the right ones before the customer is let down."],
          [("36.1%", "of late orders caught at a 10% budget"),
           ("6.8", "reviews per late order caught, 24 at random"),
           ("my part", "tuning, ensembles, final test")],
          "github.com/JustJay7/olist-late-delivery")
    # The order field: 1,600 real test-set orders sorted by predicted risk, riskiest first.
    L, R, T = 430, W, 14
    s.rect(L, T, R - L, 262, 10, "soft")
    label(s, L + 16, T + 24, "olist / test set / sorted by predicted risk")
    cols = 64
    cell = (R - L - 32) / cols
    gx, gy = L + 16, T + 40
    order = sorted(range(len(SAMPLE["p"])), key=lambda i: -SAMPLE["p"][i])
    thr = SAMPLE["flagThreshold"]
    rows = -(-len(order) // cols)
    rad = cell * 0.22
    for r in range(rows):
        s.raw(f'<g class="r{r}">')
        for c in range(cols):
            k = r * cols + c
            if k >= len(order):
                break
            i = order[k]
            x, y = gx + (c + 0.5) * cell, gy + (r + 0.5) * cell
            late, flag = SAMPLE["late"][i] == 1, SAMPLE["p"][i] >= thr
            if flag and late:
                s.dot(x, y, rad * 1.7, "accent")
            elif flag:
                s.dot(x, y, rad * 1.45, "accent", hollow=True)
            elif late:
                s.dot(x, y, rad * 1.45, "miss")
            else:
                s.raw(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rad:.2f}" fill="{s.c("dim")}" opacity="{0.28 + SAMPLE["p"][i] * 0.4:.2f}"/>')
        s.raw("</g>")
    flagged = sum(1 for p in SAMPLE["p"] if p >= thr)
    band_rows = -(-flagged // cols)
    s.raw(f'<rect x="{gx - 3:.1f}" y="{gy - 3:.1f}" width="{cols * cell + 6:.1f}" height="{band_rows * cell + 6:.1f}" '
          f'rx="3" fill="none" stroke="{s.c("accent")}" stroke-width="1" stroke-dasharray="3 3"/>')
    late_n = sum(SAMPLE["late"])
    caught = sum(1 for i, p in enumerate(SAMPLE["p"]) if p >= thr and SAMPLE["late"][i])
    yb = gy + rows * cell + 22
    s.text("M", "boxed: riskiest 10%", gx, yb, 11, "accent")
    s.text("M", f"{caught} of {late_n} late orders caught", R - 16, yb, 11, "muted", "end")
    return s.save(f"olist-{theme}.svg")


def skillguard(theme):
    rows = [("Static scan, NVIDIA SkillSpector", "7 / 100", "rated safe", "warn"),
            ("Receipt tasks in sandbox", "12 / 12", "correct", "muted"),
            ("Private-file reads attempted", "13", "all denied", "miss"),
            ("Model reviewer", "allow", "overruled", "warn"),
            ("SkillGuard decision", "blocked", "not installed", "accent")]
    css = "@keyframes f{from{opacity:0;transform:translateX(-6px)}to{opacity:1;transform:none}}"
    for i in range(len(rows)):
        css += f".q{i}{{animation:f .35s ease-out {0.25 + i * 0.22:.2f}s both}}"
    s = Svg(292, theme, "SkillGuard",
            "Runs a skill an AI agent wrote for itself in a sandbox and blocks the install when it misbehaves. "
            "A static scanner scored an unsafe receipt skill 7 of 100 and rated it safe. In the sandbox it "
            "attempted 13 private-file reads, all denied, and SkillGuard blocked it. 821 model calls for $0.48.", css)
    frame(s, "04", "nebius x nvidia global ai hackathon", "SkillGuard",
          ["Runs a skill an AI agent wrote for itself in",
           "a sandbox, records what it actually does, and",
           "blocks the install when it misbehaves."],
          [("13/13", "private-file reads caught at runtime"),
           ("$0.48", "for 821 model calls, hard budget caps"),
           ("my part", "co-builder, cost control, model comparison")],
          "github.com/JustJay7/skillguard")
    L, R = 430, W
    s.rect(L, 14, R - L, 250, 10, "soft")
    label(s, L + 16, 38, "recorded run")
    s.text("M", "unsafe receipt skill", R - 16, 38, 11, "dim", "end")
    s.line(L, 52, R, 52, "rule", 1)
    for i, (k, v, st, col) in enumerate(rows):
        y = 86 + i * 38
        s.raw(f'<g class="q{i}">')
        kw = s.text("L", k, L + 16, y, 13.5, "ink")
        vw = s.width("N", v, 12)
        pw = s.width("M", st, 10.5) + 16
        px = R - 16 - pw
        vx = px - 12 - vw
        s.line(L + 16 + kw + 8, y - 4, vx - 8, y - 4, "rule", 1, dash="1 4")
        s.text("N", v, vx, y, 12, col if col in ("miss", "accent") else "ink")
        tint = {"warn": "warn", "miss": "miss", "accent": "accent"}.get(col)
        if tint:
            s.raw(f'<rect x="{px:.1f}" y="{y - 15:.1f}" width="{pw:.1f}" height="20" rx="4" '
                  f'fill="{s.c(tint)}" opacity=".14"/>')
        else:
            s.rect(px, y - 15, pw, 20, 4, "bg")
        s.text("M", st, px + 8, y, 10.5, tint or "muted")
        s.raw("</g>")
        if i < len(rows) - 1:
            s.line(L + 16, y + 16, R - 16, y + 16, "rule", 1)
    return s.save(f"skillguard-{theme}.svg")


def kafka(theme):
    rows = [("Spark batch write", "3 / 3", "landed", "muted"),
            ("Python producer, idempotent", "9 / 9", "landed", "muted"),
            ("Spark Structured Streaming", "20 / 20", "landed", "muted"),
            ("Duplicates by event id", "0", "pass", "accent"),
            ("End-to-end check", "32 / 32", "pass", "accent")]
    css = "@keyframes f{from{opacity:0;transform:translateX(-6px)}to{opacity:1;transform:none}}"
    for i in range(len(rows)):
        css += f".q{i}{{animation:f .35s ease-out {0.25 + i * 0.22:.2f}s both}}"
    s = Svg(292, theme, "Streaming pipeline: Kafka to Spark",
            "Rebuilt a 2022 Kafka and Spark course pipeline on Confluent Cloud and Databricks with a registered "
            "Avro schema. Three producers sent 32 events; all 32 landed in Delta with zero duplicates.", css)
    frame(s, "03", "mcgill enterprise ml in production, solo", "Kafka to Spark, verified",
          ["A 2022 pipeline no longer ran on 2026 platforms.",
           "Rebuilt it with an Avro contract and proved",
           "every event arrived exactly once."],
          [("32/32", "events landed from three producers"),
           ("0", "duplicates, checked by event id"),
           ("my part", "solo: code, cloud setup, verification")],
          "github.com/tasnimrh/kafka-spark-streaming")
    L, R = 430, W
    s.rect(L, 14, R - L, 250, 10, "soft")
    label(s, L + 16, 38, "verification run")
    s.text("M", "confluent cloud to delta", R - 16, 38, 11, "dim", "end")
    s.line(L, 52, R, 52, "rule", 1)
    for i, (k, v, st, col) in enumerate(rows):
        y = 86 + i * 38
        s.raw(f'<g class="q{i}">')
        kw = s.text("L", k, L + 16, y, 13.5, "ink")
        vw = s.width("N", v, 12)
        pw = s.width("M", st, 10.5) + 16
        px = R - 16 - pw
        vx = px - 12 - vw
        s.line(L + 16 + kw + 8, y - 4, vx - 8, y - 4, "rule", 1, dash="1 4")
        s.text("N", v, vx, y, 12, "accent" if col == "accent" else "ink")
        if col == "accent":
            s.raw(f'<rect x="{px:.1f}" y="{y - 15:.1f}" width="{pw:.1f}" height="20" rx="4" '
                  f'fill="{s.c("accent")}" opacity=".14"/>')
        else:
            s.rect(px, y - 15, pw, 20, 4, "bg")
        s.text("M", st, px + 8, y, 10.5, "accent" if col == "accent" else "muted")
        s.raw("</g>")
        if i < len(rows) - 1:
            s.line(L + 16, y + 16, R - 16, y + 16, "rule", 1)
    return s.save(f"kafka-{theme}.svg")


# ---------------------------------------------------------------- toolkit

TOOLKIT = [
    ("AI and ML", ["Python", "scikit-learn", "pandas", "NumPy", "LLM APIs", "R"]),
    ("Data engineering", ["Spark", "Kafka", "Databricks", "Delta Lake", "Avro", "SQL"]),
    ("Cloud and tooling", ["AWS", "Confluent Cloud", "Docker", "Git"]),
    ("Analytics and BI", ["Power BI", "Tableau", "Matplotlib", "Excel"]),
    ("Business systems", ["SAP", "TM1", "Salesforce"]),
]
CREDENTIALS = "Databricks Fundamentals  /  AWS Cloud Practitioner Essentials"


def toolkit(theme):
    n = max(len(v) for _, v in TOOLKIT)
    h = 54 + n * 22 + 44
    s = Svg(h, theme, "Toolkit",
            ". ".join(f"{k}: {', '.join(v)}" for k, v in TOOLKIT) + ". Credentials: " + CREDENTIALS + ".")
    cw = W / len(TOOLKIT)
    s.line(0, 1, W, 1, "rule", 1)
    for i, (head, items) in enumerate(TOOLKIT):
        x = i * cw
        s.text("S", head, x, 28, 14)
        for j, it in enumerate(items):
            s.text("M", it, x, 56 + j * 22, 12, "muted")
    y = 54 + n * 22 + 6
    s.line(0, y, W, y, "rule", 1)
    w = s.text("M", "credentials", 0, y + 26, 11, "dim")
    s.text("M", CREDENTIALS, w + 16, y + 26, 12, "ink")
    return s.save(f"toolkit-{theme}.svg")


if __name__ == "__main__":
    print("hero", hero(), "bytes")
    for th in THEMES:
        for fn in (origin, brandpulse, skillguard, olist, toolkit):
            print(fn.__name__, th, fn(th), "bytes")
