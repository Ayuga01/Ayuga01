"""Builds the profile README graphics into ../assets, in light and dark versions.

    pip install fonttools uharfbuzz
    python tools/build.py

Text is drawn as outlines (Archivo, SIL Open Font License) because GitHub
images cannot load web fonts. All motion stops for prefers-reduced-motion.
"""
import io
import math
import random
from functools import lru_cache
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

HERE = Path(__file__).parent
OUT = HERE.parent / "assets"
W = 840

THEMES = {
    "light": dict(ink="#1f2328", mute="#59636e", line="#c4cbd3", base="#a9b2bc",
                  panel="#f6f8fa", accent="#e4511b"),
    "dark": dict(ink="#f0f6fc", mute="#9ba3ad", line="#3d444d", base="#59626d",
                 panel="#151b23", accent="#ff7038"),
}
STYLES = {"display": (850, 118), "bold": (700, 100), "text": (500, 100)}


# ---------- text as outlines ----------
@lru_cache
def face(style):
    wght, wdth = STYLES[style]
    font = instantiateVariableFont(TTFont(HERE / "Archivo.ttf"), {"wght": wght, "wdth": wdth})
    buf = io.BytesIO()
    font.save(buf)
    return font, font.getGlyphSet(), hb.Font(hb.Face(buf.getvalue()))


def shape(s, size, style):
    font, _, hbf = face(style)
    buf = hb.Buffer()
    buf.add_str(s)
    buf.guess_segment_properties()
    hb.shape(hbf, buf)
    names, k = font.getGlyphOrder(), size / 1000
    x, glyphs = 0, []
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        glyphs.append((names[info.codepoint], x + pos.x_offset * k))
        x += pos.x_advance * k
    return glyphs, x


def text(x, y, s, size, fill, style="text", anchor="start", extra=""):
    glyphs, width = shape(s, size, style)
    x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
    pen = SVGPathPen(face(style)[1], ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    k = size / 1000
    for name, gx in glyphs:
        face(style)[1][name].draw(TransformPen(pen, (k, 0, 0, -k, x + gx, y)))
    return f'<path fill="{fill}" {extra} d="{pen.getCommands()}"/>'


def svg(name, theme, h, title, body, css="", w=W):
    css += "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
    (OUT / f"{name}-{theme}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img"><title>{title}</title><style>{css}</style>{"".join(body)}</svg>\n')


# ---------- greedy search on a proximity graph (used by the hero) ----------
def build_graph(rng, box, n, gap):
    x0, y0, x1, y1 = box
    pts = []
    for _ in range(20000):
        p = (rng.uniform(x0, x1), rng.uniform(y0, y1))
        if all(math.dist(p, q) >= gap for q in pts):
            pts.append(p)
        if len(pts) == n:
            break
    # Relative neighbourhood graph plus each point's 3 nearest neighbours.
    edges = set()
    for i, p in enumerate(pts):
        near = sorted((j for j in range(len(pts)) if j != i), key=lambda j: math.dist(p, pts[j]))
        edges |= {(min(i, j), max(i, j)) for j in near[:3]}
        for j in near:
            d = math.dist(p, pts[j])
            if all(max(math.dist(p, r), math.dist(pts[j], r)) >= d
                   for k, r in enumerate(pts) if k not in (i, j)):
                edges.add((min(i, j), max(i, j)))
    return pts, edges


def greedy(pts, adj, start, q):
    path = [start]
    while True:
        best = min(adj[path[-1]], key=lambda j: math.dist(pts[j], q))
        if math.dist(pts[best], q) >= math.dist(pts[path[-1]], q):
            return path
        path.append(best)


def find_routes(pts, adj, box):
    """Three searches that take 6+ hops and end at the true nearest point."""
    rng, routes, x0, y0, x1, y1 = random.Random(4), [], *box
    for _ in range(20000):
        q = (rng.uniform(x0 + 12, x1 - 12), rng.uniform(y0 + 12, y1 - 12))
        start = rng.randrange(len(pts))
        path = greedy(pts, adj, start, q)
        nearest = min(range(len(pts)), key=lambda j: math.dist(pts[j], q))
        clear = 13 < math.dist(pts[nearest], q) and all(math.dist(q, r[0]) > 110 for r in routes)
        if len(path) >= 7 and path[-1] == nearest and clear:
            routes.append((q, path))
            if len(routes) == 3:
                return routes
    raise SystemExit("no routes found; change the seed")


# ---------- buttons ----------
def buttons(theme):
    t = THEMES[theme]
    for name, label in (("portfolio", "Portfolio"), ("linkedin", "LinkedIn"), ("email", "Email")):
        w, main = round(shape(label, 19, "bold")[1] + 44), name == "portfolio"
        fill, stroke, ink = (("#ff6a30", "#ff6a30", "#1c0d06") if main else ("none", t["line"], t["ink"]))
        svg(f"btn-{name}", theme, 44, label, [
            f'<rect x="1" y="1" width="{w-2}" height="42" rx="21" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>',
            text(w / 2, 28.5, label, 19, ink, "bold", "middle")], w=w)


# ---------- before / after ----------
def results(theme):
    t, b, x0, full, rh = THEMES[theme], [], 330, 400, 98
    rows = [("LLM evaluation run", "AirDawg Labs, 5 calls in parallel", 175, 60, "~175 s", "~60 s"),
            ("Vector search query", "VectorDB, 98.8% recall@10", 7, 0.3, "~7 ms", "~0.3 ms"),
            ("Article generation", "BlogAgent, sections in parallel", 99.8, 72, "99.8 s", "72.0 s")]
    css = "@keyframes s{from{transform:scaleX(var(--k))}to{transform:scaleX(1)}}@keyframes o{from{opacity:0}}"
    for i, (name, sub, before, after, lb, la) in enumerate(rows):
        y, w = i * rh, full * after / before
        if i:
            b.append(f'<path d="M0 {y-7}H{W}" stroke="{t["line"]}" stroke-opacity=".6"/>')
        b.append(text(0, y + 38, name, 26, t["ink"], "bold"))
        b.append(text(0, y + 64, sub, 19, t["mute"]))
        b.append(f'<rect x="{x0}" y="{y+16}" width="{full}" height="22" rx="4" fill="{t["base"]}"/>')
        b.append(text(x0 + full + 12, y + 34, lb, 22, t["mute"]))
        b.append(f'<rect x="{x0}" y="{y+44}" width="{w:.1f}" height="22" rx="4" fill="{t["accent"]}" '
                 f'style="--k:{full/w:.3f};transform-origin:{x0}px 0;animation:s 1.4s {0.5+i*0.35:.2f}s cubic-bezier(.6,0,.2,1) both"/>')
        b.append(text(x0 + w + 12, y + 63, la, 24, t["ink"], "bold",
                      extra=f'style="animation:o .4s {1.8+i*0.35:.2f}s both"'))
    svg("results", theme, rh * 3 - 14, "Before and after: LLM evaluation run 175 to 60 seconds, "
        "vector search query 7 to 0.3 milliseconds, article generation 99.8 to 72 seconds", b, css)


# ---------- VectorDB: latency bars that grow at one shared speed ----------
def vectordb(theme):
    t, b, x0, unit = THEMES[theme], [], 170, 34
    css = ""  # the -6s delay starts the loop on its finished frame
    for i, (name, ms, lab, rec) in enumerate([("HNSW", .3, "~0.3 ms", "98.8% recall"),
                                              ("Brute force", 7, "~7 ms", "exact"), ("KD-tree", 12, "~12 ms", "exact")]):
        y, w, stop = 14 + i * 58, ms * unit, ms * 4  # 0.4 s per ms on a 10 s loop
        b.append(text(0, y + 26, name, 24, t["ink"], "bold"))
        b.append(f'<rect x="{x0}" y="{y+4}" width="{w:.1f}" height="28" rx="4" fill="{t["accent"] if i == 0 else t["base"]}" '
                 f'style="transform-origin:{x0}px 0;animation:g{i} 10s -6s linear infinite both"/>')
        vw = shape(lab, 24, "bold")[1]
        b.append(f'<g style="animation:l{i} 10s -6s linear infinite both">' + text(x0 + w + 12, y + 26, lab, 24, t["ink"], "bold")
                 + text(x0 + w + 22 + vw, y + 26, rec, 19, t["mute"]) + "</g>")
        css += (f"@keyframes g{i}{{0%{{transform:scaleX(0)}}{stop:.1f}%,100%{{transform:scaleX(1)}}}}"
                f"@keyframes l{i}{{0%,{stop:.1f}%{{opacity:0}}{stop+2:.1f}%,100%{{opacity:1}}}}")
    svg("vectordb", theme, 184, "Average query time over 100,000 vectors: HNSW 0.3 ms, brute force 7 ms, KD-tree 12 ms", b, css)


# ---------- BlogAgent: the LangGraph flow ----------
def blogagent(theme):
    t, h, mid, b, over = THEMES[theme], 220, 118, [], []
    C = 7  # loop length in seconds
    css = (f".e{{stroke-dasharray:.22 2;stroke-dashoffset:.23;animation:e {C}s linear infinite both}}"
           "@keyframes e{0%{stroke-dashoffset:.23}11%,100%{stroke-dashoffset:-1.01}}"
           f".n{{animation:n {C}s linear infinite both}}@keyframes n{{0%{{opacity:0}}2%,14%{{opacity:1}}24%,100%{{opacity:0}}}}")

    def node(x, y, w, hh, label, at):
        r = f'<rect x="{x}" y="{y-hh/2}" width="{w}" height="{hh}" rx="8" '
        b.append(r + f'fill="{t["panel"]}" stroke="{t["line"]}" stroke-width="1.6"/>')
        over.append(r + f'class="n" opacity="0" style="animation-delay:{at}s" fill="none" stroke="{t["accent"]}" stroke-width="3"/>')
        over.append(text(x + w / 2, y + 6.5, label, 20, t["ink"], "bold", "middle"))

    def edge(d, at):
        b.append(f'<path d="{d}" fill="none" stroke="{t["base"]}" stroke-width="2"/>')
        over.append(f'<path class="e" style="animation-delay:{at}s" pathLength="1" d="{d}" fill="none" '
                    f'stroke="{t["accent"]}" stroke-width="4" stroke-linecap="butt"/>')

    edge(f"M93 {mid}H143", .3)
    edge(f"M273 {mid}H323", 1.3)
    b.append(f'<path d="M47 {mid-26}V44Q47 30 61 30H380Q394 30 394 44V{mid-26}" fill="none" stroke="{t["base"]}" '
             'stroke-width="2" stroke-dasharray="5 6"/>')
    b.append(text(220, 20, "no research needed", 18, t["mute"], anchor="middle"))
    node(1, mid, 92, 52, "Router", 0)
    node(143, mid, 130, 52, "Researcher", 1)
    node(323, mid, 142, 52, "Orchestrator", 2)
    for i, (y, dur) in enumerate(zip((40, 92, 144, 196), (1.5, 1.1, 1.7, 1.3))):
        edge(f"M465 {mid}C492 {mid} 492 {y} 525 {y}", 2.3)
        edge(f"M651 {y}C684 {y} 684 {mid} 715 {mid}", 4.8)
        node(525, y, 126, 38, "Worker", 3)
        a, z = 3 / C * 100, (3 + dur) / C * 100
        over.append(f'<rect x="533" y="{y+12}" width="110" height="3.5" rx="1.75" fill="{t["accent"]}" '
                    f'style="transform-origin:533px 0;animation:w{i} {C}s linear infinite both"/>')
        css += f"@keyframes w{i}{{0%,{a:.1f}%{{transform:scaleX(0)}}{z:.1f}%,96%{{transform:scaleX(1);opacity:1}}100%{{transform:scaleX(1);opacity:0}}}}"
    node(715, mid, 124, 52, "Reducer", 5.5)
    svg("blogagent", theme, h, "BlogAgent flow: router, optional researcher, orchestrator, parallel workers, reducer", b + over, css)


# ---------- Ragcipe: photo, two rankings, fused result ----------
def ragcipe(theme):
    t, h, b = THEMES[theme], 250, []
    bm25 = ["Shakshuka", "Carrot soup", "Frittata"]
    dense = ["Frittata", "Shakshuka", "Fried rice"]
    score = {}
    for ranking in (bm25, dense):  # same fusion as the app: weight 0.5, k = 60
        for rank, name in enumerate(ranking, 1):
            score[name] = score.get(name, 0) + .5 / (60 + rank)
    fused = sorted(score, key=score.get, reverse=True)[:3]
    css = ""
    seq = [0]

    def step(at, inner):
        i = seq[0] = seq[0] + 1
        a = at / 9 * 100
        nonlocal css
        css += f"@keyframes i{i}{{0%,{a:.1f}%{{opacity:0}}{a+4:.1f}%,96%{{opacity:1}}100%{{opacity:0}}}}"
        b.append(f'<g style="animation:i{i} 9s -5.5s linear infinite both">{inner}</g>')

    # photo
    b.append(f'<rect x="1" y="1" width="250" height="{h-2}" rx="10" fill="#e9d8bd"/>')
    b.append('<circle cx="70" cy="86" r="35" fill="#d63a2b"/><path d="M70 60l-14-8M70 60l14-9M70 60l-3-15M70 60l-17 4M70 60l18 3" '
             'stroke="#3f7a35" stroke-width="6" stroke-linecap="round"/><ellipse cx="57" cy="80" rx="6" ry="10" fill="#fff" opacity=".35"/>')
    b.append('<ellipse cx="182" cy="83" rx="30" ry="38" fill="#fffaf0"/><ellipse cx="172" cy="70" rx="8" ry="13" fill="#fff"/>'
             '<path d="M206 60a30 38 0 0 1-38 57a34 40 0 0 0 38-57z" fill="#d9c7a6" opacity=".7"/>')
    b.append('<path d="M46 190Q120 168 186 176Q198 180 190 192Q124 212 50 200Q40 196 46 190z" fill="#f07f1f"/>'
             '<path d="M188 182q16-16 30-14M190 184q18-4 32 2M188 187q14 8 26 16" stroke="#3f7a35" stroke-width="6" stroke-linecap="round" fill="none"/>'
             '<path d="M90 184l5 11M126 179l4 10M156 179l3 8" stroke="#c45f0c" stroke-width="3" stroke-linecap="round"/>')
    for at, x, y, w, hh, lab in ((.4, 28, 38, 84, 90, "tomato"), (.9, 144, 38, 76, 90, "egg"), (1.4, 32, 160, 196, 52, "carrot")):
        lw = shape(lab, 18, "bold")[1] + 14
        step(at, f'<rect x="{x}" y="{y}" width="{w}" height="{hh}" rx="3" fill="none" stroke="#1c0d06" stroke-width="3"/>'
                 f'<rect x="{x-1.5}" y="{y-24}" width="{lw:.1f}" height="25" rx="3" fill="#1c0d06"/>'
                 + text(x + 5.5, y - 5, lab, 18, "#fff", "bold"))

    def ranking(x, y, w, title, names, at, hot=False):
        b.append(text(x, y, title, 19, t["mute"]))
        for i, n in enumerate(names):
            yy = y + 11 + i * (46 if hot else 28)
            size, hh = (24, 40) if hot else (18, 25)
            top = hot and i == 0
            step(at + i * .25, f'<rect x="{x}" y="{yy}" width="{w}" height="{hh}" rx="5" fill="{"#ff6a30" if top else t["panel"]}" '
                 f'stroke="{"#ff6a30" if top else t["line"]}" stroke-width="1.4"/>'
                 + text(x + 10, yy + hh / 2 + size * .345, n, size, "#1c0d06" if top else t["ink"], "bold" if hot else "text"))

    ranking(306, 19, 170, "Keyword (BM25)", bm25, 2.2)
    ranking(306, 147, 170, "Meaning (pgvector)", dense, 2.2)
    for y in (71, 199):
        b.append(f'<path d="M476 {y}C530 {y} 520 126 572 126" fill="none" stroke="{t["base"]}" stroke-width="2"/>')
    b.append(f'<path d="M251 125H278M278 125C294 125 286 71 306 71M278 125C294 125 286 199 306 199" fill="none" stroke="{t["base"]}" stroke-width="2"/>')
    b.append(f'<path d="M566 119l9 7-9 7" fill="none" stroke="{t["base"]}" stroke-width="2"/>')
    ranking(590, 60, 248, "Combined ranking", fused, 3.8, hot=True)
    svg("ragcipe", theme, h, "Ragcipe example: ingredients found in a photo, then keyword and vector rankings combined", b, css)


# ---------- hero: two meshed gears come apart and become a search graph ----------
def gear(cx, cy, r, teeth, tooth_at):
    pitch, pts = 2 * math.pi / teeth, []
    for i in range(teeth):
        for off, rr in ((-.30, r - 13), (-.14, r + 11), (.14, r + 11), (.30, r - 13)):
            a = tooth_at + (i + off) * pitch
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


def match(src, dst, rng):
    """Pair each gear corner with a graph point, keeping the total flight short."""
    order = list(range(len(dst)))
    cost = lambda i, j: math.dist(src[i], dst[j]) ** 2
    for _ in range(60000):
        a, b = rng.randrange(len(src)), rng.randrange(len(src))
        if cost(a, order[b]) + cost(b, order[a]) < cost(a, order[a]) + cost(b, order[b]):
            order[a], order[b] = order[b], order[a]
    return order


def banner(theme):
    h, ink, bg, box = 380, "#1c0d06", "#ff6a30", (464, 32, 812, 348)
    # 12 and 8 teeth, so the small gear turns 1.5 times as fast the other way.
    ca, cb, ang = (570, 145), (570 + 175 * math.cos(.7), 145 + 175 * math.sin(.7)), .7
    ga = gear(*ca, 105, 12, ang)
    gb = gear(*cb, 70, 8, ang + math.pi + math.pi / 8)
    corners = ga + gb
    pts, edges = build_graph(random.Random(3), box, len(corners), 27)
    adj = {i: set() for i in range(len(pts))}
    for a, c in edges:
        adj[a].add(c)
        adj[c].add(a)
    order = match(corners, pts, random.Random(1))
    b = [f'<rect width="{W}" height="{h}" rx="14" fill="{bg}"/>']
    d = "".join(f"M{pts[i][0]:.1f} {pts[i][1]:.1f}L{pts[j][0]:.1f} {pts[j][1]:.1f}" for i, j in sorted(edges))
    b.append(f'<path class="edges" d="{d}" stroke="{ink}" stroke-opacity=".34" stroke-width="1.4" fill="none"/>')
    for n, (q, path) in enumerate(find_routes(pts, adj, box)[:2]):
        d = "M" + "L".join(f"{pts[i][0]:.1f} {pts[i][1]:.1f}" for i in path)
        ex, ey = pts[path[-1]]
        b.append(f'<g class="run{n}" opacity="{1 - n}"><path class="route{n}" pathLength="1" d="{d}" fill="none" stroke="#fff" '
                 'stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/>'
                 f'<circle class="found{n}" cx="{ex:.1f}" cy="{ey:.1f}" r="13" fill="none" stroke="#fff" stroke-width="3.5"/>'
                 f'<path d="M{q[0]-7:.1f} {q[1]:.1f}h14M{q[0]:.1f} {q[1]-7:.1f}v14" stroke="{ink}" stroke-width="4" stroke-linecap="round"/></g>')
    for k, (c, r, ps, hub) in enumerate(((ca, 105, ga, 60), (cb, 70, gb, 34))):
        spin = f'class="spin{k}" style="transform-origin:{c[0]:.1f}px {c[1]:.1f}px"'
        d = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in ps) + "Z"
        d += f"M{c[0]+hub:.1f} {c[1]:.1f}a{hub} {hub} 0 1 0 -{2*hub} 0a{hub} {hub} 0 1 0 {2*hub} 0Z"
        spokes = "".join(f"M{c[0]:.1f} {c[1]:.1f}L{c[0]+(hub+4)*math.cos(a):.1f} {c[1]+(hub+4)*math.sin(a):.1f}"
                         for a in (ang + n * math.pi / 2 for n in range(4)))
        b.append(f'<g class="body" opacity="0"><g {spin}><path d="{d}" fill="{ink}" fill-rule="evenodd"/>'
                 f'<path d="{spokes}" stroke="{ink}" stroke-width="{12 if k == 0 else 9}"/>'
                 f'<circle cx="{c[0]:.1f}" cy="{c[1]:.1f}" r="{hub*.34:.1f}" fill="{ink}"/></g></g>')
        b.append(f"<g {spin}>")
        for n, (x, y) in enumerate(ps):
            i = order[n + (0 if k == 0 else len(ga))]
            b.append(f'<circle class="d d{n % 3}" style="--x:{x-pts[i][0]:.1f}px;--y:{y-pts[i][1]:.1f}px" '
                     f'cx="{pts[i][0]:.1f}" cy="{pts[i][1]:.1f}" r="4.8" fill="{ink}"/>')
        b.append("</g>")
    # name: letters rise into place once
    b.append('<clipPath id="r0"><path d="M0 34h460v122h-460z"/></clipPath><clipPath id="r1"><path d="M0 150h460v100h-460z"/></clipPath>')
    n = 0
    for row, (word, y) in enumerate((("Ayush", 128), ("Gupta", 222))):
        glyphs, _ = shape(word, 106, "display")
        b.append(f'<g clip-path="url(#r{row})">')
        for ch, (_, gx) in zip(word, glyphs):
            b.append(text(36 + gx, y, ch, 106, ink, "display", extra=f'class="up" style="animation-delay:{n*.06:.2f}s"'))
            n += 1
        b.append("</g>")
    b.append(text(40, 292, "Mechanical engineer by degree,", 27, ink, "bold", extra='class="t0"'))
    b.append(text(40, 326, "AI engineer by choice.", 27, ink, "bold", extra='class="t1"'))
    L = "14s infinite both"
    css = f"""
.up{{animation:up .8s cubic-bezier(.2,.9,.25,1) both}}@keyframes up{{from{{transform:translateY(125px)}}}}
.spin0{{animation:s0 {L} cubic-bezier(.45,0,.55,1)}}.spin1{{animation:s1 {L} cubic-bezier(.45,0,.55,1)}}
@keyframes s0{{0%{{transform:rotate(-120deg)}}32%,100%{{transform:rotate(0)}}}}
@keyframes s1{{0%{{transform:rotate(180deg)}}32%,100%{{transform:rotate(0)}}}}
.body{{animation:body {L} linear}}@keyframes body{{0%,31.5%{{opacity:1}}35%,95.5%{{opacity:0}}99%,100%{{opacity:1}}}}
.edges{{animation:ed {L} linear}}@keyframes ed{{0%,46%{{opacity:0}}51%,84%{{opacity:1}}87%,100%{{opacity:0}}}}
.d0{{animation:d0 {L} cubic-bezier(.7,0,.2,1)}}.d1{{animation:d1 {L} cubic-bezier(.7,0,.2,1)}}.d2{{animation:d2 {L} cubic-bezier(.7,0,.2,1)}}
.t0{{animation:t0 {L} linear}}.t1{{animation:t1 {L} linear}}
@keyframes t0{{0%,33%{{opacity:1}}40%,88%{{opacity:.6}}95%,100%{{opacity:1}}}}
@keyframes t1{{0%,33%{{opacity:.6}}40%,88%{{opacity:1}}95%,100%{{opacity:.6}}}}
"""
    away, home = "transform:translate(var(--x),var(--y))", "transform:none;opacity:1"
    for i, o in enumerate((0, 1.4, 2.8)):
        css += f"@keyframes d{i}{{0%,31.4%{{{away};opacity:0}}31.5%,{32+o}%{{{away};opacity:1}}{42+o}%,{86+o}%{{{home}}}{95+o/2}%,98.9%{{{away};opacity:1}}99%,100%{{{away};opacity:0}}}}"
    for i, s in enumerate((51, 68.5)):
        css += (f".run{i}{{animation:run{i} {L} linear}}.route{i}{{stroke-dasharray:1;animation:route{i} {L} linear}}"
                f".found{i}{{transform-box:fill-box;transform-origin:center;animation:found{i} {L} linear}}"
                f"@keyframes run{i}{{0%,{s}%{{opacity:0}}{s+1}%,{s+14.5}%{{opacity:1}}{s+16.5}%,100%{{opacity:0}}}}"
                f"@keyframes route{i}{{0%,{s+1}%{{stroke-dashoffset:1}}{s+9}%,100%{{stroke-dashoffset:0}}}}"
                f"@keyframes found{i}{{0%,{s+9}%{{opacity:0;transform:scale(.2)}}{s+11}%,100%{{opacity:1;transform:none}}}}")
    svg("banner", theme, h, "Ayush Gupta. Mechanical engineer by degree, AI engineer by choice.", b, css)


# ---------- journey: a gear rolls through the years ----------
def journey(theme):
    t, h, mid, b = THEMES[theme], 320, 162, []
    stops = [("2022", "Mechanical degree", "B.Tech at KNIT"),
             ("2024", "First apps", "Weather app, expense tracker"),
             ("2025", "First ML models", "and Amazon ML Summer School"),
             ("Nov 2025", "Infosys Springboard", "Forecasting APIs, MCP server"),
             ("Apr 2026", "Vector database", "from scratch, in C++"),
             ("Jul 2026", "AirDawg Labs", "Testing what LLMs say")]
    xs = [60 + 144 * i for i in range(6)]
    d = f"M{xs[0]} {mid}" + "".join(
        f"C{x+48} {mid+(48 if i % 2 == 0 else -48)} {x+96} {mid+(48 if i % 2 == 0 else -48)} {x+144} {mid}" for i, x in enumerate(xs[:-1]))
    b.append(f'<path d="{d}" fill="none" stroke="{t["line"]}" stroke-width="5" stroke-linecap="round"/>')
    b.append(f'<path class="go" d="{d}" pathLength="100" fill="none" stroke="{t["accent"]}" stroke-width="5" stroke-linecap="round"/>')
    css = ".go{stroke-dasharray:100 200;animation:go 15s infinite both}"
    # travel 1.4 s, rest 0.9 s
    kd = kg = kr = ""
    for i in range(6):
        arrive, leave = (2.3 * i) / 15 * 100, (2.3 * i + .9) / 15 * 100
        if i == 5:
            leave = 97
        ease = "animation-timing-function:cubic-bezier(.5,0,.3,1)"
        kd += f"{arrive:.2f}%{{stroke-dashoffset:{100-20*i}}}{leave:.2f}%{{stroke-dashoffset:{100-20*i};{ease}}}"
        kg += f"{arrive:.2f}%{{offset-distance:{20*i}%}}{leave:.2f}%{{offset-distance:{20*i}%;{ease}}}"
        kr += f"{arrive:.2f}%{{transform:rotate({540*i}deg)}}{leave:.2f}%{{transform:rotate({540*i}deg);{ease}}}"
        up = i % 2 == 0
        date, title, sub = stops[i]
        x, anchor = (0, "start") if i == 0 else (W, "end") if i == 5 else (xs[i], "middle")
        y = 46 if up else 236
        on = "" if i == 0 else f"0%,{arrive-.6:.1f}%{{transform:scale(0)}}{arrive+1:.1f}%{{transform:scale(1.35)}}{arrive+3:.1f}%,"
        css += f"@keyframes p{i}{{{on}97%{{transform:scale(1)}}100%{{transform:scale({1 if i == 0 else 0})}}}}"
        b.append(f'<path d="M{xs[i]} {mid + (-14 if up else 14)}V{y+58 if up else y-22}" stroke="{t["line"]}" stroke-width="2"/>')
        b.append(f'<circle cx="{xs[i]}" cy="{mid}" r="10" fill="{t["base"]}"/>'
                 f'<circle cx="{xs[i]}" cy="{mid}" r="10" fill="{t["accent"]}" style="transform-origin:{xs[i]}px {mid}px;animation:p{i} 15s infinite both"/>')
        b.append(text(x, y, date, 18, t["mute"], anchor=anchor))
        b.append(text(x, y + 25, title, 23, t["ink"], "bold", anchor))
        b.append(text(x, y + 48, sub, 18, t["mute"], anchor=anchor))
    css += f"@keyframes go{{{kd}100%{{stroke-dashoffset:100}}}}@keyframes mv{{{kg}100%{{offset-distance:0%}}}}@keyframes ro{{{kr}100%{{transform:rotate(0)}}}}"
    css += "@keyframes bl{0%,95%{opacity:1}97%{opacity:0}99.9%{opacity:0}100%{opacity:1}}"
    small = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in gear_small())
    b.append(f'<g style="offset-path:path(\'{d}\');offset-rotate:0deg;offset-distance:100%;animation:mv 15s infinite both,bl 15s linear infinite both">'
             f'<g style="animation:ro 15s infinite both"><path d="{small}Z" fill="{t["ink"]}"/>'
             f'<circle r="6" fill="{"#fff" if theme == "light" else "#0d1117"}"/></g></g>')
    svg("journey", theme, h, "Timeline: " + "; ".join(f"{a} {x} {y}" for a, x, y in stops), b, css)


def gear_small():
    pts, pitch = [], 2 * math.pi / 9
    for i in range(9):
        for off, r in ((-.30, 15), (-.15, 24), (.15, 24), (.30, 15)):
            pts.append((r * math.cos((i + off) * pitch), r * math.sin((i + off) * pitch)))
    return pts


# ---------- game ----------
def game(theme):
    t, h, b = THEMES[theme], 132, [f'<rect x="1" y="1" width="{W-2}" height="130" rx="14" fill="{THEMES[theme]["panel"]}" stroke="{THEMES[theme]["line"]}" stroke-width="1.5"/>']
    b.append(text(28, 66, "Spot the", 42, t["ink"], "display"))
    x = 28 + shape("Spot the ", 42, "display")[1]
    for i, (ch, (_, gx)) in enumerate(zip("hallucination", shape("hallucination", 42, "display")[0])):
        b.append(text(x + gx, 66, ch, 42, t["accent"], "display", extra=f'class="w" style="animation-delay:{-2.4 + i*.13:.2f}s"'))
    b.append(text(29, 102, "Three claims about me. One is made up.", 22, t["mute"]))
    for i, cx in enumerate((664, 726, 788)):
        b.append(f'<g class="c" style="transform-origin:{cx}px 66px;animation-delay:{i*.35-3:.2f}s"><rect x="{cx-23}" y="32" width="46" height="66" rx="8" '
                 f'fill="{("#ffd8c8", "#ff9a70", "#ff6a30")[i]}"/>' + text(cx, 80, "?", 42, "#1c0d06", "display", "middle") + "</g>")
    css = (".w{animation:w 2.4s ease-in-out infinite both}@keyframes w{0%,60%,100%{transform:none}25%{transform:translateY(-9px) rotate(.6deg)}}"
           ".c{animation:c 3s ease-in-out infinite both}@keyframes c{0%,50%,100%{transform:none}12%{transform:translateY(-10px) rotate(-7deg)}28%{transform:translateY(0) rotate(5deg)}}")
    svg("game", theme, h, "Spot the hallucination. Three claims about me. One is made up.", b, css)
    for name, label, col, icon in (("true", "True", ("#1a7f37", "#3fb950"), "M-8 0l6 7L9-7"), ("false", "Made up", ("#cf222e", "#f85149"), "M-7-7L7 7M7-7L-7 7")):
        col = col[theme == "dark"]
        w = round(shape(label, 27, "display")[1] + 84)
        svg(f"verdict-{name}", theme, 60, label, [
            f'<g class="s"><rect x="6" y="6" width="{w-12}" height="48" rx="8" fill="none" stroke="{col}" stroke-width="4"/>'
            f'<g transform="translate(32 30)"><path class="k" pathLength="1" d="{icon}" fill="none" stroke="{col}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></g>'
            + text(54, 39.5, label, 27, col, "display") + "</g>"],
            ".s{transform-box:fill-box;transform-origin:center;animation:s 5s infinite both}.k{stroke-dasharray:1;animation:k 5s infinite both}"
            "@keyframes s{0%{transform:scale(.7) rotate(-7deg)}6%{transform:scale(1.02) rotate(.6deg)}10%,100%{transform:none}}"
            "@keyframes k{0%,8%{stroke-dashoffset:1}18%,100%{stroke-dashoffset:0}}", w=w)


# ---------- principles ----------
def principles(theme):
    t, h, b, cw = THEMES[theme], 226, [], 264
    ink, acc, line, base = t["ink"], t["accent"], t["line"], t["base"]
    for i, (l1, l2) in enumerate((("Split before", "you prompt"), ("Retrieve before", "you trust"), ("Measure before", "you ship"))):
        x = i * 288
        b.append(f'<rect x="{x+1}" y="1" width="{cw-2}" height="{h-2}" rx="14" fill="{t["panel"]}" stroke="{line}" stroke-width="1.5"/>')
        b.append(text(x + 22, 176, l1, 27, ink, "bold") + text(x + 22, 206, l2, 27, ink, "bold"))
    # split: one block becomes four
    for n, (dx, dy) in enumerate(((-46, -23), (46, -23), (-46, 23), (46, 23))):
        b.append(f'<rect class="sp" style="--x:{-dx*.62:.1f}px;--y:{-dy*.35:.1f}px" x="{132+dx-34}" y="{78+dy-16}" width="68" height="32" rx="5" fill="{acc if n == 0 else base}"/>')
    # retrieve: a lens reads a page and lands on the line that supports the claim
    b.append(f'<rect x="{288+72}" y="26" width="120" height="108" rx="8" fill="none" stroke="{base}" stroke-width="3"/>')
    for n, w in enumerate((88, 70, 82, 60)):
        b.append(f'<rect x="{288+88}" y="{44+n*21}" width="{w}" height="8" rx="4" fill="{base}"/>')
    b.append(f'<rect class="hit" x="{288+88}" y="86" width="82" height="8" rx="4" fill="{acc}"/>')
    b.append(f'<g class="lens"><circle cx="{288+150}" cy="90" r="23" fill="{acc}" fill-opacity=".14" stroke="{ink}" stroke-width="5"/>'
             f'<path d="M{288+167} 107l18 18" stroke="{ink}" stroke-width="8" stroke-linecap="round"/></g>')
    # measure: a gauge that has to pass its mark
    gx, gy = 576 + 132, 122
    b.append(f'<path d="M{gx-78} {gy}A78 78 0 0 1 {gx+78} {gy}" fill="none" stroke="{base}" stroke-width="13" stroke-linecap="round"/>')
    b.append(f'<path class="ga" pathLength="1" d="M{gx-78} {gy}A78 78 0 0 1 {gx+78} {gy}" fill="none" stroke="{acc}" stroke-width="13" stroke-dasharray="1 2" stroke-dashoffset=".2"/>')
    b.append(f'<path class="ne" style="transform-origin:{gx}px {gy}px;transform:rotate(144deg)" d="M{gx} {gy}h-58" stroke="{ink}" stroke-width="6" stroke-linecap="round"/><circle cx="{gx}" cy="{gy}" r="9" fill="{ink}"/>')
    a = math.pi * .3
    b.append(f'<path d="M{gx+64*math.cos(a):.1f} {gy-64*math.sin(a):.1f}L{gx+94*math.cos(a):.1f} {gy-94*math.sin(a):.1f}" stroke="{ink}" stroke-width="4"/>')
    css = """
.sp{animation:sp 4.5s cubic-bezier(.7,0,.2,1) infinite both}@keyframes sp{0%,14%{transform:translate(var(--x),var(--y))}36%,80%{transform:none}100%{transform:translate(var(--x),var(--y))}}
.lens{animation:lens 6s cubic-bezier(.6,0,.3,1) infinite both}@keyframes lens{0%{transform:translate(-44px,-44px)}20%{transform:translate(8px,-42px)}40%{transform:translate(-40px,-20px)}58%,88%{transform:none}100%{transform:translate(-44px,-44px)}}
.hit{animation:hit 6s linear infinite both}@keyframes hit{0%,56%{opacity:0}62%,90%{opacity:1}96%,100%{opacity:0}}
.ne{animation:ne 5s cubic-bezier(.5,0,.3,1) infinite both}@keyframes ne{0%{transform:rotate(10deg)}22%,40%{transform:rotate(80deg)}62%,90%{transform:rotate(144deg)}100%{transform:rotate(10deg)}}
.ga{animation:ga 5s cubic-bezier(.5,0,.3,1) infinite both}@keyframes ga{0%{stroke-dashoffset:.944}22%,40%{stroke-dashoffset:.556}62%,90%{stroke-dashoffset:.2}100%{stroke-dashoffset:.944}}
"""
    svg("principles", theme, h, "How I work: split before you prompt, retrieve before you trust, measure before you ship", b, css)


# ---------- project cards ----------
def cards(theme):
    t, w, h = THEMES[theme], 272, 248
    ink, acc, base = t["ink"], t["accent"], t["base"]

    def card(name, title, lines, scene, css):
        body = [f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="14" fill="{t["panel"]}" stroke="{t["line"]}" stroke-width="1.5"/>', scene,
                text(20, 176, title, 27, ink, "bold")]
        body += [text(20, 202 + 22 * i, s, 18, t["mute"]) for i, s in enumerate(lines)]
        svg(f"card-{name}", theme, h, f"{title}: {' '.join(lines)}", body, css, w=w)

    # VectorDB: a query jumps to its nearest points
    pts = [(48, 48), (86, 104), (112, 40), (134, 84), (176, 56), (168, 116), (214, 92), (228, 42), (60, 124)]
    s = "".join(f'<circle cx="{x}" cy="{y}" r="7" fill="{base}"/>' for x, y in pts)
    s += "".join(f'<path class="l" pathLength="1" d="M150 78L{x} {y}" stroke="{acc}" stroke-width="3.5"/><circle class="n" cx="{x}" cy="{y}" r="9" fill="{acc}"/>' for x, y in (pts[3], pts[4], pts[5]))
    s += f'<circle class="r" cx="150" cy="78" r="46" fill="none" stroke="{acc}" stroke-width="3"/><path d="M142 78h16M150 70v16" stroke="{ink}" stroke-width="5" stroke-linecap="round"/>'
    card("vectordb", "VectorDB", ("Finds similar things fast.", "Built from scratch in C++."), s,
         ".r{transform-box:fill-box;transform-origin:center;animation:r 4s ease-out infinite both}@keyframes r{0%{transform:scale(.1);opacity:1}35%{transform:scale(1);opacity:1}60%,100%{transform:scale(1.15);opacity:0}}"
         ".l{stroke-dasharray:1;animation:l 4s infinite both}@keyframes l{0%,20%{stroke-dashoffset:1;opacity:1}40%,85%{stroke-dashoffset:0;opacity:1}95%,100%{stroke-dashoffset:0;opacity:0}}"
         ".n{animation:n 4s infinite both}@keyframes n{0%,34%{opacity:0}40%,85%{opacity:1}95%,100%{opacity:0}}")
    # BlogAgent: four pens write at once
    s, css = "", ""
    for i, wd in enumerate((196, 168, 208, 150)):
        y = 38 + i * 27
        s += f'<rect x="32" y="{y}" width="208" height="11" rx="5.5" fill="{base}" fill-opacity=".4"/>'
        s += f'<rect x="32" y="{y}" width="{wd}" height="11" rx="5.5" fill="{acc}" style="transform-origin:32px 0;animation:b{i} 5s infinite both"/>'
        s += f'<circle cx="32" cy="{y+5.5}" r="9" fill="{ink}" style="animation:c{i} 5s infinite both"/>'
        e = 42 + (7, 0, 12, 4)[i]
        ease = "animation-timing-function:cubic-bezier(.4,0,.4,1)"
        css += (f"@keyframes b{i}{{0%{{transform:scaleX(.04);{ease}}}{e}%,88%{{transform:none;opacity:1}}96%{{transform:none;opacity:0}}100%{{transform:scaleX(.04);opacity:0}}}}"
                f"@keyframes c{i}{{0%{{transform:none;opacity:1;{ease}}}{e}%{{transform:translateX({wd}px);opacity:1}}{e+5}%,100%{{transform:translateX({wd}px);opacity:0}}}}")
    card("blogagent", "BlogAgent", ("AI agents that research and", "write an article together."), s, css)
    # Ragcipe: ingredients hop into a pan
    s = ('<g class="h" style="animation-delay:-3s"><circle cx="92" cy="48" r="19" fill="#d63a2b"/><path d="M92 33l-9-5M92 33l9-6M92 33v-9" stroke="#3f7a35" stroke-width="4" stroke-linecap="round"/></g>'
         '<g class="h" style="animation-delay:-2.75s"><ellipse cx="136" cy="46" rx="16" ry="21" fill="#fff6e6" stroke="#d9c7a6" stroke-width="2"/></g>'
         '<g class="h" style="animation-delay:-2.5s"><path d="M166 62Q172 44 186 30l12 9Q190 54 172 66Q164 68 166 62z" fill="#f07f1f"/><path d="M192 34q2-9 9-12M193 34q8-5 14-3" stroke="#3f7a35" stroke-width="4" stroke-linecap="round" fill="none"/></g>')
    s += f'<path d="M66 96h140v14q0 24-24 24h-92q-24 0-24-24z" fill="{ink}"/><path d="M204 106h48" stroke="{ink}" stroke-width="11" stroke-linecap="round"/><path d="M80 114h64" stroke="{acc}" stroke-width="6" stroke-linecap="round"/>'
    card("ragcipe", "Ragcipe", ("Photo of your ingredients in,", "recipe out."), s,
         ".h{animation:h 3s infinite both}@keyframes h{0%,30%,100%{transform:none}12%{transform:translateY(-12px)}55%{transform:translateY(-10px);animation-timing-function:ease-in}72%{transform:translateY(58px);opacity:1}73%{transform:translateY(58px);opacity:0}74%{transform:translateY(-30px);opacity:0}90%{transform:none;opacity:1}}")


# ---------- toolbox ----------
def toolbox(theme):
    t, h, b, css = THEMES[theme], 124, [], ""
    rows = [["Python", "C++", "SQL", "LangGraph", "LangChain", "MCP", "RAG", "OpenAI", "Gemini", "Hugging Face", "Ragas", "LangSmith"],
            ["FastAPI", "Django", "PostgreSQL", "pgvector", "Supabase", "Pinecone", "ChromaDB", "Docker", "React", "TensorFlow", "Keras", "scikit-learn", "Linux", "Git"]]
    b.append(f'<defs><linearGradient id="f"><stop offset="0" stop-color="#000"/><stop offset=".07" stop-color="#fff"/><stop offset=".93" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
             f'<mask id="m" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{h}"><rect width="{W}" height="{h}" fill="url(#f)"/></mask></defs><g mask="url(#m)">')
    for r, names in enumerate(rows):
        x, y, chips = 0, 4 + r * 62, ""
        for i, n in enumerate(names):
            w, hot = shape(n, 22, "bold")[1] + 40, (i + r) % 5 == 0
            chips += (f'<rect x="{x+1:.1f}" y="{y}" width="{w:.1f}" height="50" rx="25" fill="{"#ff6a30" if hot else t["panel"]}" stroke="{"#ff6a30" if hot else t["line"]}" stroke-width="1.6"/>'
                      + text(x + 1 + w / 2, y + 33, n, 22, "#1c0d06" if hot else t["ink"], "bold", "middle"))
            x += w + 12
        a, z = ("0", f"-{x:.1f}px") if r == 0 else (f"-{x:.1f}px", "0")
        css += f"@keyframes r{r}{{from{{transform:translateX({a})}}to{{transform:translateX({z})}}}}"
        b.append(f'<g style="animation:r{r} {x/42:.0f}s linear infinite"><g id="k{r}">{chips}</g><use href="#k{r}" x="{x:.1f}"/></g>')
    b.append("</g>")
    svg("toolbox", theme, h, "Tools: " + ", ".join(sum(rows, [])), b, css)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for theme in THEMES:
        for draw in (banner, buttons, journey, game, principles, cards, toolbox, results, vectordb, blogagent, ragcipe):
            draw(theme)
    print(*(f"{p.stat().st_size // 1024:4d} KB  {p.name}" for p in sorted(OUT.glob("*.svg"))), sep="\n")
