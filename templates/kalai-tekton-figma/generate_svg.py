#!/usr/bin/env python3
"""Generate Figma-importable SVG templates for Kalai Tekton.
Every element sits in a named group (Figma uses the id as the layer name), text stays <text> so it imports
as editable text layers, and image slots are plain rectangles to fill with photos in Figma."""
import math, sys, os
from xml.sax.saxutils import escape

OUT = sys.argv[1]
DARK, LIGHT, ACC = "#0F0F0F", "#F0F0F0", "#3A3A3A"  # measured from santalarch.com; ACC = accent slot, set your brand colour here
FONT = "Inter Tight"
W = 1440
COL = [16 + i * (1408 + 16) / 12 for i in range(12)]  # 12-col grid, 16px gutters
def colx(i): return round(COL[i])

class SVG:
    def __init__(s): s.o = []; s.ids = {}
    def uid(s, n):
        n = n.replace(" ", "-").replace("/", "-").replace("&", "and").replace("'", "")
        c = s.ids.get(n, 0); s.ids[n] = c + 1
        return n if c == 0 else f"{n}-{c+1}"
    def g(s, name, extra=""): s.o.append(f'<g id="{s.uid(name)}" {extra}>')
    def end(s): s.o.append("</g>")
    def rect(s, x, y, w, h, fill="none", name=None, stroke=None, sw=1, op=None, rx=0):
        a = f' id="{s.uid(name)}"' if name else ""
        st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
        o = f' fill-opacity="{op}"' if op is not None else ""
        r = f' rx="{rx}"' if rx else ""
        s.o.append(f'<rect{a} x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}"{o}{st}{r}/>')
    def line(s, x1, y1, x2, y2, c, op=1, sw=1):
        s.o.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-opacity="{op}" stroke-width="{sw}"/>')
    def path(s, d, c, op=1, sw=1, fill="none", fop=None, name=None):
        a = f' id="{s.uid(name)}"' if name else ""
        f = f' fill-opacity="{fop}"' if fop is not None else ""
        s.o.append(f'<path{a} d="{d}" fill="{fill}"{f} stroke="{c}" stroke-opacity="{op}" stroke-width="{sw}"/>')
    def circle(s, x, y, r, fill, name=None):
        a = f' id="{s.uid(name)}"' if name else ""
        s.o.append(f'<circle{a} cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}"/>')
    def text(s, x, y, txt, size, fill, weight=400, ls=None, op=1, name=None, anchor="start", lh=None, upper=False):
        lines = txt.split("\n")
        if upper: lines = [l.upper() for l in lines]
        ls = -0.02 * size if ls is None else ls
        lh = lh or round(size * 1.15, 1)
        nm = s.uid(name or ("Text " + lines[0][:24]))
        a = f' text-anchor="{anchor}"' if anchor != "start" else ""
        o = f' fill-opacity="{op}"' if op != 1 else ""
        spans = "".join(f'<tspan x="{x:.1f}" y="{y + i*lh:.1f}">{escape(l)}</tspan>' for i, l in enumerate(lines))
        s.o.append(f'<text id="{nm}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" letter-spacing="{ls:.2f}" fill="{fill}"{o}{a}>{spans}</text>')
    def image(s, x, y, w, h, name, fg):
        """Image slot: a filled rectangle plus a small caption. Replace the rectangle's fill with a photo in Figma."""
        s.g(name)
        s.rect(x, y, w, h, fill=fg, op=0.08, name="Image-fill (replace with photo)")
        s.line(x, y, x + w, y + h, fg, 0.12); s.line(x + w, y, x, y + h, fg, 0.12)
        s.text(x + 12, y + 22, "Image  " + f"{int(w)} x {int(h)}", 10, fg, 500, op=0.5, name="Image-label")
        s.end()

def header(s, y, fg, active=0, prog=0.45):
    s.g("Header (sticky)")
    s.text(16, y + 14, "+", 18, fg, 500, name="Logo-mark")
    s.text(42, y + 13, "Kalai Tekton", 12, fg, 500, name="Logo-name")
    items = ["Philosophy", "Works", "Services", "Process", "Studio", "Contact"]
    xs = [colx(2), colx(5), colx(7), colx(9), colx(10), colx(11)]
    for i, (t, x) in enumerate(zip(items, xs)):
        s.text(x, y + 13, t, 12, fg, 500, name="Nav " + t)
        s.line(x, y + 22, x, y + 28, fg, 0.6)
    s.line(16, y + 28, W - 16, y + 28, fg, 0.15)
    a = xs[active]; nxt = xs[active + 1] if active + 1 < len(xs) else W - 16
    s.line(a, y + 28, a + (nxt - a) * prog, y + 28, fg, 1, 1.5)
    s.end()

def grid_lines(s, y0, h, fg, op=0.06):
    s.g("Column-lines")
    for x in (colx(2), colx(5), colx(7), colx(9)):
        s.line(x, y0, x, y0 + h, fg, op)
    s.end()

# ---------- 3D helpers for the line drawings ----------
def proj(p, cx, cy, f):
    x, y, z = p
    return (cx + f * x / -z, cy - f * y / -z)

def cube_edges(c, a):
    x, y, z = c; h = a / 2
    v = [(x+dx*h, y+dy*h, z+dz*h) for dx in (-1, 1) for dy in (-1, 1) for dz in (-1, 1)]
    E = [(0,1),(2,3),(4,5),(6,7),(0,2),(1,3),(4,6),(5,7),(0,4),(1,5),(2,6),(3,7)]
    return [(v[i], v[j]) for i, j in E]

def rot(p, ry, rx=0.0):
    x, y, z = p
    x, z = x*math.cos(ry) + z*math.sin(ry), -x*math.sin(ry) + z*math.cos(ry)
    y, z = y*math.cos(rx) - z*math.sin(rx), y*math.sin(rx) + z*math.cos(rx)
    return (x, y, z)

# ---------- sections ----------
def hero(s, y0):
    s.g("01 Hero"); s.rect(0, y0, W, 900, LIGHT, name="Background")
    s.text(10, y0 + 190, "KALAI TEKTON", 233, DARK, 500, ls=-233*0.06, name="Wordmark")
    header(s, y0 + 214, DARK, 0, 0)
    s.g("Intro")
    s.text(colx(2), y0 + 330, "Kalai\nTamil, art and skill", 12, DARK, 500, lh=15, name="Meaning Kalai")
    s.text(colx(5), y0 + 330, "Tekton\nGreek, builder", 12, DARK, 500, lh=15, name="Meaning Tekton")
    s.text(colx(7), y0 + 560, "Architecture and\ndesign studio where\ncraft meets\nconstruction.", 50, DARK, 400, lh=50, name="Statement")
    s.text(colx(2), y0 + 590, "Drawn with intent.\nBuilt with care.", 12, DARK, 500, lh=15, op=0.6, name="Tagline")
    s.text(16, y0 + 874, "Scroll to discover", 12, DARK, 500, name="Scroll-cue")
    s.end(); s.end()

def philosophy(s, y0):
    H = 900
    s.g("02 Philosophy (3D cube flythrough)"); s.rect(0, y0, W, H, DARK, name="Background")
    s.o.append(f'<clipPath id="clip-cubes"><rect x="0" y="{y0}" width="{W}" height="{H}"/></clipPath>')
    s.g("Cube-grid (line drawing)", f'clip-path="url(#clip-cubes)"')
    cx, cy, f = 720, y0 + 450, 620
    buckets = {}
    for zi in range(1, 12):
        for xi in range(-4, 5):
            for yi in range(-2, 3):
                if xi == 0 and yi == 0: continue
                c = (xi * 6.0, yi * 6.0, -zi * 7.0 - 2)
                op = max(0.04, 0.32 - zi * 0.025)
                for a, b in cube_edges(c, 4):
                    if a[2] > -1 or b[2] > -1: continue
                    (x1, y1), (x2, y2) = proj(a, cx, cy, f), proj(b, cx, cy, f)
                    buckets.setdefault(round(op, 2), []).append(f"M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}")
    for op, segs in sorted(buckets.items()):
        s.path("".join(segs), LIGHT, op, 0.8, name=f"Cube-lines depth {op}")
    s.end()
    s.g("Word-cloud (floating in depth)")
    words = [("Proportion", 120, 150, 50, .25), ("Light", 520, 120, 33, .3), ("Material", 1010, 170, 50, .3),
             ("Climate", 60, 420, 33, .25), ("கலை", 980, 330, 50, .35), ("Detail", 1180, 470, 33, .3),
             ("Structure", 190, 640, 50, .35), ("Rhythm", 880, 720, 33, .25), ("τέκτων", 1080, 820, 50, .2),
             ("Shelter", 440, 820, 33, .2)]
    for t, x, y, sz, op in words:
        s.text(x, y0 + y, t, sz, LIGHT, 400, op=op, name="Word " + t)
    s.text(380, y0 + 470, "Craft", 98, LIGHT, 400, ls=-98*.05, name="Key-word 1")
    s.text(600, y0 + 560, "Meets", 98, LIGHT, 400, ls=-98*.05, op=.55, name="Key-word 2")
    s.text(560, y0 + 650, "Construction", 98, LIGHT, 400, ls=-98*.05, name="Key-word 3")
    s.end()
    header(s, y0 + 12, LIGHT, 0, 0.2); s.end()

def statements(s, y0):
    H = 900
    s.g("03 Statements (over coffered facade)"); s.rect(0, y0, W, H, "#1A1A19", name="Background")
    s.g("Coffered-facade (line drawing)")
    vx, vy = 720, y0 + 450; size, gap = 120, 8
    for r in range(8):
        for c in range(12):
            x = c * (size + gap) - 40; y = y0 + r * (size + gap) - 60
            s.rect(x, y, size, size, "none", stroke=LIGHT, sw=0.8)
            # inner coffer pulled toward the vanishing point
            k = 0.28; ix = x + size * .22 + (vx - (x + size/2)) * .04; iy = y + size * .22 + (vy - (y + size/2)) * .04
            iw = size * .56
            s.path(f"M{x:.1f} {y:.1f}L{ix:.1f} {iy:.1f}M{x+size:.1f} {y:.1f}L{ix+iw:.1f} {iy:.1f}"
                   f"M{x:.1f} {y+size:.1f}L{ix:.1f} {iy+iw:.1f}M{x+size:.1f} {y+size:.1f}L{ix+iw:.1f} {iy+iw:.1f}"
                   f"M{ix:.1f} {iy:.1f}h{iw:.1f}v{iw:.1f}h{-iw:.1f}Z", LIGHT, 0.5, 0.7, fill=DARK, fop=0.55)
    s.o.append(f'<rect x="0" y="{y0}" width="{W}" height="{H}" fill="{DARK}" fill-opacity="0.45"/>')
    s.end()
    s.g("Statement")
    s.text(colx(2), y0 + 640, "Crafted", 98, LIGHT, 400, ls=-98*.05, name="Statement-word")
    s.text(colx(7), y0 + 560, "Every line is drawn with intent. We design spaces\nthat carry the care of a hand-made object.", 16, LIGHT, 400, lh=20.5, name="Statement-text")
    s.text(colx(7), y0 + 520, "01 / 03", 10, LIGHT, 500, op=.5, name="Counter")
    s.text(colx(2), y0 + 700, "Next: Grounded, Lasting", 10, LIGHT, 500, op=.4, name="Next-hint")
    s.end(); s.end()

def approach(s, y0):
    H = 900
    s.g("04 Approach"); s.rect(0, y0, W, H, LIGHT, name="Background")
    s.text(16, y0 + 560, "WE", 234, DARK, 400, ls=-234*.06, name="WE")
    s.text(colx(5), y0 + 470, "Our approach", 10, DARK, 500, name="Label")
    s.line(colx(4), y0 + 466, colx(7) - 16, y0 + 466, DARK, .2)
    s.g("Verb-stack")
    for i, (t, op) in enumerate([("LISTEN", .15), ("DRAW", 1), ("SHAPE", .15), ("BUILD", .15)]):
        s.text(colx(7), y0 + 230 + i * 170, t, 170, DARK, 400, ls=-170*.06, op=op, name="Verb " + t.title())
    s.end()
    s.text(colx(2), y0 + 820, "Art gives a building its reason. Engineering lets it stand.\nWe treat design and construction as one discipline.", 16, DARK, 400, lh=20.5, name="Approach-text")
    s.end()

def layers(s, y0):
    H = 1000
    s.g("05 Principles (exploded facade, 3D)"); s.rect(0, y0, W, H, LIGHT, name="Background")
    s.g("Principles-list")
    items = [("A", "Purpose before form", "We start with how a space will be used and lived in.\nProportion, light and movement follow from that brief."),
             ("B", "Structure as foundation", "Engineers sit at the table from day one, so the design\nyou approve is the design that gets built."),
             ("C", "Honest materials", "Stone, lime, timber and brick, chosen for climate,\nmaintenance and how they feel underfoot."),
             ("D", "Detail as discipline", "Joints, edges and tolerances are drawn, checked and\nchecked again on site.")]
    for i, (k, t, d) in enumerate(items):
        yy = y0 + 200 + i * 170; op = 1 if i == 0 else .35
        s.text(16, yy, k, 12, DARK, 500, op=op, name=f"Principle {k} key")
        s.text(colx(1), yy + 22, t, 33, DARK, 400, op=op, name=f"Principle {k} title")
        if i == 0: s.text(colx(1), yy + 54, d, 12, DARK, 500, lh=15, op=.6, name=f"Principle {k} text")
        s.line(16, yy + 100, colx(5), yy + 100, DARK, .12)
    s.end()
    # exploded wall assembly
    s.g("Exploded-facade (line drawing)")
    cx, cy, f = 930, y0 + 520, 1400
    def P(p): q = rot(p, -0.62, 0.12); return proj((q[0], q[1], q[2] - 32), cx, cy, f)
    hw, hh = 3.0, 6.8
    names = ["01 Jaali screen", "02 Frame", "03 Glazing", "04 Structure"]
    for li in reversed(range(4)):
        z = -li * 3.4
        s.g("Layer " + names[li])
        corners = [P((-hw, -hh, z)), P((hw, -hh, z)), P((hw, hh, z)), P((-hw, hh, z))]
        d = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in corners) + "Z"
        if li == 0:
            s.path(d, DARK, .9, 1, fill=ACC, fop=.9, name="Screen-panel")
            # jaali: diamond lattice cut-outs
            for r in range(13):
                for c in range(6):
                    px, py = -hw + .5 + c * 1.0, -hh + .55 + r * 1.0
                    if px > hw - .3 or py > hh - .3: continue
                    pts = [P((px, py - .38, z)), P((px + .38, py, z)), P((px, py + .38, z)), P((px - .38, py, z))]
                    s.path("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "Z", DARK, .4, .5, fill=LIGHT)
        elif li == 1:
            s.path(d, DARK, .9, 1.2)
            for yy in (-hh + 4.5, -hh + 9.0):
                a, b = P((-hw, yy, z)), P((hw, yy, z)); s.line(*a, *b, DARK, .8, 1)
            a, b = P((0, -hh, z)), P((0, hh, z)); s.line(*a, *b, DARK, .8, 1)
        elif li == 2:
            s.path(d, DARK, .5, .8, fill="#9FB4B8", fop=.25)
            a, b = P((-hw + .6, hh - 1, z)), P((-hw + 2.2, hh - 2.6, z)); s.line(*a, *b, DARK, .3, .8)
        else:
            for x in (-hw + .3, hw - .3):
                for a, b in cube_edges((0, 0, 0), 1):
                    pass
                a1, b1 = P((x, -hh, z)), P((x, hh, z)); s.line(*a1, *b1, DARK, .9, 2.2)
            for yy in (-hh, 0, hh):
                a, b = P((-hw, yy, z)), P((hw, yy, z)); s.line(*a, *b, DARK, .9, 2.2)
        lx, ly = P((hw, hh, z))
        s.line(lx, ly, lx + 60, ly - 30, DARK, .4)
        s.text(lx + 64, ly - 32, names[li], 10, DARK, 500, name="Callout")
        s.end()
    s.end(); s.end()

def plate(s, x, y, w, h, seed, name):
    """Placeholder image: a quiet elevation line drawing inside the image slot."""
    s.image(x, y, w, h, name, LIGHT)
    import random; R = random.Random(seed)
    floors = R.randint(1, 4); bw = w * R.uniform(.45, .7); bx = x + (w - bw) / 2; fh = h * .11; gy = y + h * .82
    s.g("Elevation-sketch")
    s.line(x + 12, gy, x + w - 12, gy, LIGHT, .3)
    top = gy - floors * fh
    s.rect(bx, top, bw, floors * fh, "none", stroke=LIGHT, sw=.8)
    for fl in range(1, floors): s.line(bx, gy - fl * fh, bx + bw, gy - fl * fh, LIGHT, .2)
    if R.random() < .5:
        s.path(f"M{bx-10:.1f} {top:.1f}L{bx+bw/2:.1f} {top-fh*.8:.1f}L{bx+bw+10:.1f} {top:.1f}", LIGHT, .5, .8)
    else:
        s.line(bx - 14, top, bx + bw + 14, top, LIGHT, .5, 1.5)
    n = R.randint(3, 6)
    for fl in range(floors):
        for k in range(n):
            wx = bx + bw * (k + .3) / n; s.rect(wx, gy - (fl + 1) * fh + fh * .25, bw / n * .4, fh * .5, "none", stroke=LIGHT, sw=.5)
    s.end()

def works(s, y0):
    H = 1900
    s.g("06 Works"); s.rect(0, y0, W, H, DARK, name="Background")
    s.text(16, y0 + 150, "Selected works", 98, LIGHT, 400, ls=-98*.05, name="Title")
    s.text(colx(9), y0 + 120, "Sample entries shown until real\nproject photography is added.", 12, LIGHT, 500, lh=15, op=.5, name="Note")
    data = [("Courtyard House", "Residence · 2026"), ("Laterite Pavilion", "Public · 2026"), ("Twin-Roof Villa", "Residence · 2025"),
            ("Studio Loft", "Interior · 2025"), ("Riverside Clinic", "Healthcare · 2025"), ("Granite Steps", "Landscape · 2025"),
            ("Terrace Apartments", "Multi-unit · 2024"), ("Weavers' Hall", "Cultural · 2024"), ("Shop House", "Retail · 2024")]
    cw = (W - 32 - 32) / 3; heights = [[380, 300, 420], [520, 360, 260], [300, 440, 340]]; offs = [220, 300, 250]
    for c in range(3):
        yy = y0 + offs[c]
        for r in range(3):
            i = c * 3 + r; h = heights[c][r]; t, m = data[i]
            s.g(f"Project {i+1:02d} {t}")
            plate(s, 16 + c * (cw + 16), yy, cw, h, i * 7 + 3, "Photo")
            s.text(16 + c * (cw + 16), yy + h + 22, t, 16, LIGHT, 400, name="Project-name")
            s.text(16 + c * (cw + 16) + cw, yy + h + 22, m, 10, LIGHT, 500, op=.5, anchor="end", name="Project-meta")
            s.end(); yy += h + 56
    s.g("Load-more button")
    s.rect(W/2 - 70, y0 + H - 90, 140, 40, "none", stroke=LIGHT, sw=1)
    s.text(W/2, y0 + H - 65, "Load more", 12, LIGHT, 500, anchor="middle", name="Label")
    s.end(); s.end()

def services(s, y0):
    H = 900
    s.g("07 Services"); s.rect(0, y0, W, H, DARK, name="Background")
    s.text(16, y0 + 110, "WE DO", 12, LIGHT, 500, name="Label")
    s.g("Service-tabs")
    x = 16
    for i, t in enumerate(["Architecture", "Interiors", "Construction", "Renovation", "Consulting"]):
        s.text(x, y0 + 220, t, 50, LIGHT, 400, ls=-1.5, op=1 if i == 0 else .3, name="Tab " + t)
        x += len(t) * 21 + 48
    s.line(16, y0 + 240, 16 + 12 * 21, y0 + 240, ACC if ACC != "#3A3A3A" else LIGHT, 1, 2)
    s.end()
    s.g("Active-service")
    s.text(16, y0 + 340, "01 / 05", 10, LIGHT, 500, op=.5, name="Counter")
    s.text(16, y0 + 380, "Homes, villas and mid-scale buildings\ndesigned around climate, site and\nthe way you live.", 33, LIGHT, 400, lh=36, name="Description")
    s.text(16, y0 + 560, "Site study and massing\nPlanning and approval drawings\nStructural coordination\nConstruction drawings", 16, LIGHT, 400, lh=26, op=.7, name="Scope-list")
    plate(s, colx(7), y0 + 300, W - 16 - colx(7), 540, 91, "Service-photo")
    s.end(); s.end()

def process(s, y0):
    H = 1100
    s.g("08 Process"); s.rect(0, y0, W, H, DARK, name="Background")
    s.text(16, y0 + 420, "Every project moves through six\nclearly defined stages. Each one ends\nwith drawings and decisions, so you\nalways know where things stand.", 12, LIGHT, 500, lh=15, name="Intro")
    stages = ["Brief & Site", "Concept Design", "Design Development", "Approvals & Costing", "Construction", "Handover & Care"]
    for i, t in enumerate(stages):
        yy = y0 + 140 + i * 150; act = i == 2
        s.g(f"Stage {i+1:02d} {t}")
        s.text(colx(7), yy, f"{i+1:02d}", 10, LIGHT, 500, op=.5, name="Number")
        s.text(colx(7), yy + 40, t, 33, LIGHT, 400, op=1 if act else .3, name="Title")
        if act: s.text(colx(7), yy + 74, "Plans, sections and materials are resolved with the\nstructural and services engineers in the room.", 12, LIGHT, 500, lh=15, op=.6, name="Text")
        s.line(colx(7), yy + 110, W - 16, yy + 110, LIGHT, .08)
        s.end()
    s.end()

def studio(s, y0):
    H = 1100
    s.g("09 Studio"); s.rect(0, y0, W, H, DARK, name="Background")
    s.text(16, y0 + 380, "Working", 98, LIGHT, 400, ls=-98*.05, name="Title")
    s.text(16, y0 + 430, "Rooted in Tamil Nadu, working widely.\nLocations are placeholders until confirmed.", 12, LIGHT, 500, lh=15, op=.5, name="Note")
    s.g("Location-network")
    cx, cy, rx, ry = 1040, y0 + 330, 330, 150
    s.path(f"M{cx-rx} {cy}a{rx} {ry} 0 1 0 {2*rx} 0a{rx} {ry} 0 1 0 {-2*rx} 0", LIGHT, .08, 1)
    s.path(f"M{cx-rx*.55} {cy}a{rx*.55} {ry*.55} 0 1 0 {2*rx*.55} 0a{rx*.55} {ry*.55} 0 1 0 {-2*rx*.55} 0", LIGHT, .06, 1)
    locs = [("Coimbatore", 200, .8), ("Madurai", 240, .6), ("Bengaluru", 300, .9), ("Kochi", 160, .7), ("Puducherry", 20, .5),
            ("Hyderabad", 330, .55), ("Dubai", 110, 1.0), ("Singapore", 60, .95), ("London", 280, 1.0)]
    for t, ang, r in locs:
        a = math.radians(ang); x = cx + math.cos(a) * rx * r; y = cy + math.sin(a) * ry * r
        s.line(cx, cy, x, y, LIGHT, .25, .8); s.circle(x, y, 2, LIGHT)
        s.text(x + 6, y - 6, t, 10 if r < .9 else 12, LIGHT, 500, op=.8, name="Place " + t)
    s.circle(cx, cy, 4, ACC, name="Home-studio dot"); s.text(cx + 10, cy + 18, "Chennai", 16, LIGHT, 500, name="Place Chennai")
    s.end()
    s.g("Team")
    team = [("Shaddy", "Founder & Architect"), ("Team member", "Lead Architect"), ("Team member", "Interior Design"), ("Team member", "Site & Delivery")]
    for i, (n, r) in enumerate(team):
        yy = y0 + 700 + i * 80
        s.line(16, yy, W - 16, yy, LIGHT, .1)
        s.text(16, yy + 46, n, 33, LIGHT, 400, name="Name")
        s.text(colx(7), yy + 42, r, 12, LIGHT, 500, op=.6, name="Role")
    s.end(); s.end()

def contact(s, y0):
    H = 1000
    s.g("10 Contact"); s.rect(0, y0, W, H, LIGHT, name="Background")
    s.text(16, y0 + 200, "Let's Talk", 98, DARK, 400, ls=-98*.05, name="Title")
    s.g("Contacts")
    for i, (lbl, v) in enumerate([("New projects", "hello@kalaitekton.com"), ("Careers", "careers@kalaitekton.com"), ("Phone", "+91 00000 00000"), ("Studio", "Address to come")]):
        yy = y0 + 320 + i * 70
        s.text(16, yy, lbl, 10, DARK, 500, op=.5, name="Label " + lbl)
        s.text(16, yy + 26, v, 16, DARK, 400, name="Value " + lbl)
    s.end()
    s.g("Enquiry-form")
    fx = colx(7); fw = W - 16 - fx
    for i, lbl in enumerate(["Name", "Email", "Project type", "Tell us about the site and brief"]):
        yy = y0 + 300 + i * 90; hh = 120 if i == 3 else 50
        s.text(fx, yy, lbl, 10, DARK, 500, op=.6, name="Field label " + lbl)
        s.line(fx, yy + hh, fx + fw, yy + hh, DARK, .3)
    s.rect(fx, y0 + 720, 200, 48, DARK, name="Button")
    s.text(fx + 100, y0 + 749, "Send enquiry", 12, LIGHT, 500, anchor="middle", name="Button label")
    s.end(); s.end()

def footer(s, y0):
    s.g("11 Footer"); s.rect(0, y0, W, 320, LIGHT, name="Background")
    s.line(16, y0, W - 16, y0, DARK, .15)
    s.text(10, y0 + 230, "KALAI TEKTON", 233, DARK, 500, ls=-233*0.06, name="Wordmark")
    s.text(16, y0 + 290, "© 2026 Kalai Tekton", 10, DARK, 500, op=.6, name="Copyright")
    s.text(W - 16, y0 + 290, "Instagram   LinkedIn   Back to top", 10, DARK, 500, op=.6, anchor="end", name="Links")
    s.end()

def page():
    s = SVG(); y = 0
    for fn, h in [(hero, 900), (philosophy, 900), (statements, 900), (approach, 900), (layers, 1000), (works, 1900),
                  (services, 900), (process, 1100), (studio, 1100), (contact, 1000), (footer, 320)]:
        fn(s, y); y += h
    grid_lines(s, 0, y, "#808080", .12)
    return y, s

def styleguide():
    s = SVG(); H = 1320
    s.g("Style guide"); s.rect(0, 0, W, H, LIGHT, name="Background")
    s.text(16, 120, "Style guide (measured from reference)", 50, DARK, 400, name="Title")
    s.g("Colours")
    for i, (n, c, note) in enumerate([("Ink", DARK, "Text, dark sections"), ("Paper", LIGHT, "Page, text on dark"),
                                      ("Accent (yours)", ACC, "Swap for Kalai Tekton colour"), ("Glass", "#9FB4B8", "Drawings only"), ("Ink 40%", "#0F0F0F66", "Secondary text")]):
        x = 16 + i * 280
        s.g("Swatch " + n)
        s.rect(x, 180, 264, 160, c if len(c) == 7 else DARK, name="Chip", stroke=DARK if c == LIGHT else None, op=.4 if len(c) > 7 else None)
        s.text(x, 368, n, 16, DARK, 500, name="Name"); s.text(x, 388, c.upper(), 10, DARK, 500, op=.6, name="Hex")
        s.text(x, 404, note, 10, DARK, 500, op=.6, name="Use")
        s.end()
    s.end()
    s.g("Type scale (Inter Tight)")
    rows = [("Display / Wordmark", 233, 500, "KALAI", -0.06), ("Display XL", 98, 400, "Let's Talk", -.05), ("Heading L", 50, 400, "Craft meets construction", -.03),
            ("Heading M", 33, 400, "Design Development", -.03), ("Body", 16, 400, "Art gives a building its reason. Engineering lets it stand.", -.02),
            ("Small", 12, 500, "Tamil, art and skill", -.02), ("Label", 10, 500, "01 / 05", -.02)]
    y = 460
    for n, sz, wt, sample, ls in rows:
        s.text(16, y + 12, f"{n}  ·  {sz}px / {wt}", 10, DARK, 500, op=.5, name="Spec " + n)
        s.text(colx(3), y + sz * 0.8, sample, sz, DARK, wt, ls=sz*ls, name="Sample " + n)
        y += sz * 0.95 + 30
    s.end()
    s.g("Buttons")
    s.rect(colx(8), 1180, 200, 48, DARK, name="Primary"); s.text(colx(8) + 100, 1209, "Send enquiry", 12, LIGHT, 500, anchor="middle", name="Primary label")
    s.rect(colx(8) + 220, 1180, 140, 48, "none", stroke=DARK, name="Secondary"); s.text(colx(8) + 290, 1209, "Load more", 12, DARK, 500, anchor="middle", name="Secondary label")
    s.end()
    s.text(16, 1280, "Grid: 12 columns, 16px gutters and margins at 1440. Square corners, hairline rules, no shadows.", 12, DARK, 500, op=.6, name="Grid note")
    s.end()
    return H, s

def write(path, w, h, s, title):
    body = "\n".join(s.o)
    open(path, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">\n<title>{title}</title>\n{body}\n</svg>\n')

h, s = page(); write(os.path.join(OUT, "kalai-tekton-desktop-1440.svg"), W, h, s, "Kalai Tekton / Desktop 1440")
h2, s2 = styleguide(); write(os.path.join(OUT, "kalai-tekton-style-guide.svg"), W, h2, s2, "Kalai Tekton / Style guide")
print("page height", h)
