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


# ---------- banner: greedy search on a proximity graph ----------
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


def banner(theme):
    h, ink, bg = 320, "#1c0d06", "#ff6a30"
    box = (452, 26, 814, 294)
    LEAD = 2.6  # start mid-loop so the first frame already shows a finished search
    pts, edges = build_graph(random.Random(11), box, 74, 27)
    adj = {i: set() for i in range(len(pts))}
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    b = [f'<rect width="{W}" height="{h}" rx="14" fill="{bg}"/>']
    d = "".join(f"M{pts[i][0]:.1f} {pts[i][1]:.1f}L{pts[j][0]:.1f} {pts[j][1]:.1f}" for i, j in sorted(edges))
    b.append(f'<path d="{d}" stroke="{ink}" stroke-opacity=".32" stroke-width="1.4" fill="none"/>')
    b += [f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.6" fill="{ink}"/>' for x, y in pts]
    for n, (q, path) in enumerate(find_routes(pts, adj, box)):
        delay, off = f"animation-delay:{n * 4 - LEAD}s", "" if n == 0 else ' opacity="0"'
        d = "M" + "L".join(f"{pts[i][0]:.1f} {pts[i][1]:.1f}" for i in path)
        ex, ey = pts[path[-1]]
        b.append(f'<g class="run" style="{delay}"{off}>')
        b.append(f'<path class="route" style="{delay}" pathLength="1" d="{d}" fill="none" stroke="#fff" '
                 'stroke-width="4.5" stroke-linejoin="round" stroke-linecap="round"/>')
        for s, i in enumerate(path):
            t = n * 4 - LEAD + 0.5 + 1.7 * s / (len(path) - 1)
            b.append(f'<circle class="hop" style="animation-delay:{t:.2f}s" cx="{pts[i][0]:.1f}" '
                     f'cy="{pts[i][1]:.1f}" r="6.4" fill="#fff"/>')
        b.append(f'<circle class="found" style="{delay}" cx="{ex:.1f}" cy="{ey:.1f}" r="12" fill="none" '
                 'stroke="#fff" stroke-width="3"/>')
        b.append(f'<path d="M{q[0]-7:.1f} {q[1]:.1f}h14M{q[0]:.1f} {q[1]-7:.1f}v14" stroke="{ink}" '
                 'stroke-width="4" stroke-linecap="round"/></g>')
    b.append(text(36, 112, "Ayush", 104, ink, "display"))
    b.append(text(36, 202, "Gupta", 104, ink, "display"))
    b.append(text(40, 260, "AI engineer working on LLM", 26, ink, "bold"))
    b.append(text(40, 291, "evaluation, agents and search", 26, ink, "bold"))
    css = """
.run{animation:run 12s linear infinite both}
.route{stroke-dasharray:1;animation:route 12s linear infinite both}
.hop{animation:hop 12s linear infinite both}
.found{transform-box:fill-box;transform-origin:center;animation:found 12s linear infinite both}
@keyframes run{0%{opacity:0}2%{opacity:1}30%{opacity:1}33%,100%{opacity:0}}
@keyframes route{0%,4.2%{stroke-dashoffset:1}18.4%,100%{stroke-dashoffset:0}}
@keyframes hop{0%{opacity:0}1%,27%{opacity:1}28%,100%{opacity:0}}
@keyframes found{0%,18.4%{opacity:0;transform:scale(.3)}21%,100%{opacity:1;transform:scale(1)}}
"""
    svg("banner", theme, h, "Ayush Gupta, AI engineer working on LLM evaluation, agents and search", b, css)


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


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for theme in THEMES:
        for draw in (banner, buttons, results, vectordb, blogagent, ragcipe):
            draw(theme)
    print(*(f"{p.stat().st_size // 1024:4d} KB  {p.name}" for p in sorted(OUT.glob("*.svg"))), sep="\n")
