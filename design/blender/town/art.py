"""Draws the sheet of single pictures as SVG (kept in work/), renders it with Inkscape and packs it:
  town-b.webp  signs, boards, clock, produce, railings        town-b-e.webp  what glows at night
  python design/blender/run.py design/blender/town/art.py      (the finished pictures are kept: nobody else needs Inkscape)"""
import sys, os, math, random, subprocess, shutil; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paint import *
import layout
INK = os.environ.get("INKSCAPE") or shutil.which("inkscape") or os.path.join(os.environ.get("ProgramFiles", ""), "Inkscape", "bin", "inkscape.com")
R = random.Random(5)
def u(a, b): return a + (b - a) * R.random()
def mixh(a, b, t):
    A, B = hexc(a), hexc(b); c = A + (B - A) * t; return "#%02x%02x%02x" % tuple(int(max(0, min(1, v)) * 255 + .5) for v in c)
def dark(c, k): return mixh(c, "#2a1c2e", k)
def lite(c, k): return mixh(c, "#fff8e4", k)
def rect(x, y, w, h, c, r=0, o=1, extra=""): return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{c}" opacity="{o}" {extra}/>'
def circ(x, y, r, c, o=1, extra=""): return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{c}" opacity="{o}" {extra}/>'
def ell(x, y, rx, ry, c, o=1, rot=0): return f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{c}" opacity="{o}" transform="rotate({rot:.0f} {x:.1f} {y:.1f})"/>'
def path(d, c, o=1, extra=""): return f'<path d="{d}" fill="{c}" opacity="{o}" {extra}/>'
def line(d, c, w, o=1): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" opacity="{o}"/>'
def text(x, y, s, size, c, font, extra=""): return f'<text x="{x}" y="{y}" font-size="{size}" font-family="{font}" text-anchor="middle" fill="{c}" {extra}>{s}</text>'
_id = [0]
def cell(box, body):
    x, y, w, h = box; _id[0] += 1; i = _id[0]
    return f'<clipPath id="clip_{i}"><rect width="{w}" height="{h}"/></clipPath><g transform="translate({x} {y})"><g clip-path="url(#clip_{i})">{body}</g></g>'
def grad(a, b, x2=0, y2=1):
    _id[0] += 1; i = f"grad_{_id[0]}"
    return f'<linearGradient id="{i}" x1="0" y1="0" x2="{x2}" y2="{y2}"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>', f"url(#{i})"
def rgrad(a, b, cx=.5, cy=.5, r=.7):
    _id[0] += 1; i = f"grad_{_id[0]}"
    return f'<radialGradient id="{i}" cx="{cx}" cy="{cy}" r="{r}"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b[:7]}" stop-opacity="{0 if len(b) > 7 else 1}"/></radialGradient>', f"url(#{i})"

# ---------- atlas B ----------
SIGN = {  # board, rim, letters, font, size, little emblem
    "baeckerei": ("#F7E6C1", "#7A451F", "#5B2F12", "Georgia", 34, "brezel"), "cafe": ("#F4E3DC", "#9C3F56", "#8E2F48", "Gabriola", 52, "tasse"),
    "eisdiele": ("#DDF1EE", "#2F8C8A", "#1F6E70", "Segoe Print", 32, "eis"), "friseur": ("#23424B", "#D8B25C", "#F4E6C4", "Candara", 38, "schere"),
    "gasthaus": ("#2C5240", "#D0A743", "#F6E9C6", "Georgia", 34, "krug"), "sandwich": ("#F4C95A", "#2F6B4F", "#24513C", "Candara", 40, "brot"),
    "rathaus": ("#EFE2C4", "#9A7B33", "#4A3417", "Georgia", 37, None), "schule": ("#2E4F6E", "#E9DDBE", "#FFF4D8", "Candara", 41, "buch"),
    "buecherei": ("#6B2F35", "#D9B25F", "#F9E8C2", "Georgia", 34, "buch"), "bahnhof": ("#24508A", "#F3EDDD", "#FFFFFF", "Candara", 39, None),
    "kiosk": ("#D9543F", "#FFF1D2", "#FFF6DF", "Candara", 42, None), "markt": ("#F3E3BD", "#6E4522", "#4F2E12", "Georgia", 28, None),
    "foerster": ("#8A5E35", "#4B3019", "#FBE9C4", "Georgia", 27, None), "muehle": ("#EFE0BC", "#70502D", "#543615", "Georgia", 38, None),
    "bauernhof": ("#A8402F", "#F3E3C4", "#FFF2D6", "Georgia", 29, None), "spielplatz": ("#F6C94F", "#3B7FB5", "#2B5E8A", "Segoe Print", 27, None),
    "sandwichladen": ("#E9D9AE", "#2F5B45", "#24513C", "Candara", 27, "brot"), "biergarten": ("#2C5240", "#C9A24A", "#F3E6C6", "Georgia", 31, "krug"), "blumen": ("#E6E3D2", "#56705C", "#3E5A45", "Gabriola", 47, "blume"),
    "obst": ("#3F5A3E", "#D9C38A", "#F4EBCF", "Georgia", 25, None), "kaese": ("#EBD9A6", "#7A4A2E", "#5A3018", "Georgia", 25, None), "baustelle": ("#EDB32E", "#2B2926", "#1F1D1B", "Candara", 34, None),
    "wald": ("#5E6B45", "#4B3019", "#F6ECCB", "Georgia", 33, None), "verkauf": ("#EFE2C4", "#7A451F", "#8A2F25", "Candara", 35, None),
    # the farm: painted by hand on cream or bare wood
    "eier": ("#EBDDBB", "#8A6A42", "#4A2A12", "Segoe Print", 31, None), "kuh": ("#C9A877", "#6E4F30", "#3E2410", "Segoe Print", 32, None), "schaf": ("#EFE4C8", "#7C6040", "#4A2A12", "Segoe Print", 28, None),
    "obstgarten": ("#CDAF80", "#6E4F30", "#3E2410", "Segoe Print", 27, None), "huehner": ("#E9D8B2", "#8A5A36", "#4A2A12", "Segoe Print", 26, None), "milch": ("#F1E8D2", "#6F5A45", "#4A2A12", "Segoe Print", 29, None), "hofkaese": ("#D8BC8A", "#7A5230", "#3E2410", "Segoe Print", 34, None)}
def emblem(k, x, y, c, c2):
    if k == "brezel": return f'<g transform="translate({x-21} {y-19}) scale(.35)">' + line("M89 69C80 64.6 68 53 60 47C52.8 41.6 47.5 26 38.5 26C28.5 26 21 42 21 60C21 82 37 101 60 101C83 101 99 82 99 60C99 42 91.5 26 81.5 26C72.5 26 67.2 41.6 60 47C52 53 40 64.6 31 69", c, 12) + "</g>"
    if k == "tasse": return path(f"M{x-13} {y-5}h22v8q0 9-11 9t-11-9z", c) + line(f"M{x+9} {y-2}q8 0 7 5t-8 4", c, 3) + line(f"M{x-15} {y+15}h27", c, 3) + line(f"M{x-6} {y-11}q-3-4 0-7M{x+2} {y-11}q-3-4 0-7", c, 2.4)
    if k == "eis": return path(f"M{x-9} {y}l9 20l9-20z", "#D79A4F") + circ(x, y - 6, 10, "#F08BA6") + circ(x - 3, y - 9, 3, "#FFFFFF", .6)
    if k == "schere": return line(f"M{x-9} {y-16}L{x+6} {y+8}M{x+9} {y-16}L{x-6} {y+8}", c, 4) + f'<circle cx="{x-9}" cy="{y+12}" r="5" fill="none" stroke="{c2}" stroke-width="3.4"/><circle cx="{x+9}" cy="{y+12}" r="5" fill="none" stroke="{c2}" stroke-width="3.4"/>'
    if k == "krug": return rect(x - 11, y - 10, 19, 25, "#E9B442", 3) + ell(x - 2, y - 11, 13, 6, "#FFFDF4") + line(f"M{x+9} {y-5}q9 1 8 8t-8 7", "#E9B442", 4)
    if k == "brot": return ell(x, y + 6, 17, 6, "#C98A3A") + rect(x - 17, y - 1, 34, 5, "#5FA04A", 2) + rect(x - 16, y - 5, 32, 4, "#D9543F", 2) + path(f"M{x-17} {y-5}q17-20 34 0z", "#DDA24E")
    if k == "blume": return "".join(ell(x + math.cos(a) * 9, y - 4 + math.sin(a) * 9, 6.4, 4.6, "#B4566C", 1, math.degrees(a)) for a in (i * 1.2566 for i in range(5))) + circ(x, y - 4, 5, "#D9A93A") + line(f"M{x} {y+6}v14M{x} {y+16}q8-1 10-7", c, 2.6)
    if k == "buch": return path(f"M{x} {y-8}q-10-6-18-2v20q9-4 18 2q9-6 18-2v-20q-9-4-18 2z", c) + line(f"M{x} {y-8}v20", c2, 2)
    return ""
def sign(k, label):
    bg, rim, fg, font, size, em = SIGN[k]; w, h = 256, 64; o = ""
    d, g = grad(lite(bg, .22), dark(bg, .10)); o += d + rect(0, 0, w, h, dark(rim, .25)) + rect(2, 2, w - 4, h - 5, rim, 7) + rect(7, 7, w - 14, h - 15, dark(bg, .3), 5) + rect(8, 9, w - 16, h - 17, g, 4)
    for _ in range(7): y = u(11, 52); o += line(f"M{u(10,80):.0f} {y:.0f}h{u(40,150):.0f}", dark(bg, .4), .8, .16)      # wood grain
    o += f'<rect x="12.5" y="13" width="{w-25}" height="{h-25}" rx="3" fill="none" stroke="{rim}" stroke-width="1.4" opacity=".75"/>'
    for x, y in ((6, 6), (w - 6, 6), (6, h - 7), (w - 6, h - 7)): o += circ(x, y, 2, lite(rim, .4))
    cx = 146 if em else 128; ty = {"Gabriola": 45, "Segoe Print": 43}.get(font, 32 + size * .32)
    o += text(cx, ty + 1.6, label, size, dark(bg, .45), font, 'font-weight="bold" opacity=".55"') + text(cx, ty, label, size, fg, font, 'font-weight="bold"')
    if em: o += emblem(em, 40, 31, fg if em != "brezel" else "#C07A2C", rim)
    return o
def curtain(w, h, c, side, n=4, rad=.42, tie=True):
    """A draped curtain on one side: folds as light and dark bands, gathered by a tie."""
    o = ""; s = side; x0 = 0 if s < 0 else w; a = w * rad; m = h * .62
    d = f"M{x0} 0H{x0 - s * a:.0f}Q{x0 - s * a * .85:.0f} {m*.75:.0f} {x0 - s * a * .30:.0f} {m:.0f}Q{x0 - s * a * .62:.0f} {h*.86:.0f} {x0 - s * a * .58:.0f} {h}H{x0}Z" if tie else f"M{x0} 0H{x0 - s * a:.0f}Q{x0 - s * a * .9:.0f} {h*.5:.0f} {x0 - s * a:.0f} {h}H{x0}Z"
    o += path(d, c)
    for i in range(n):
        t = (i + .6) / n; e = x0 - s * a * t; q = x0 - s * a * .28 * t if tie else e
        o += line(f"M{e:.0f} 0Q{e:.0f} {m*.6:.0f} {q:.0f} {m:.0f}" + (f"Q{x0 - s * a * .5 * t:.0f} {h*.85:.0f} {x0 - s * a * .52 * t:.0f} {h}" if tie else f"V{h}"), dark(c, .32), 3.2, .5)
        o += line(f"M{e + s*5:.0f} 0Q{e + s*5:.0f} {m*.6:.0f} {q + s*2:.0f} {m:.0f}", lite(c, .7), 2.4, .55)
    if tie: o += line(f"M{x0} {m-3:.0f}L{x0 - s * a * .34:.0f} {m+1:.0f}", dark(c, .45), 5)
    return o
ROOM = ("#51607A", "#2C3450")
def glassback(w, h, a="#7E97AE", b="#39445F"):
    d, g = grad(a, b, .35, 1); return d + rect(0, 0, w, h, g)
def sheen(w, h, o=.2): return path(f"M{w*.08:.0f} {h}L{w*.50:.0f} 0H{w*.66:.0f}L{w*.24:.0f} {h}Z", "#FFFFFF", o) + path(f"M{w*.32:.0f} {h}L{w*.74:.0f} 0H{w*.79:.0f}L{w*.37:.0f} {h}Z", "#FFFFFF", o * .7)
def plantpot(x, y, s=1, bloom="#E0506A"):
    o = ""
    for i in range(9): a = -math.pi * (.1 + .8 * i / 8); o += ell(x + math.cos(a) * 11 * s, y - 13 * s + math.sin(a) * 12 * s, 8 * s, 4 * s, ("#4F8E49", "#6BAA57", "#3C7540")[i % 3], 1, math.degrees(a))
    for i in range(4): o += circ(x + u(-9, 9) * s, y - u(16, 28) * s, 3.4 * s, bloom)
    return o + path(f"M{x-9*s} {y-11*s}h{18*s}l{-3*s} {12*s}h{-12*s}z", "#C06C43") + rect(x - 10 * s, y - 13 * s, 20 * s, 4 * s, "#D88758", 1)
def window(i):
    w = h = 128; o = glassback(w, h)
    c = ["#F3E4C8", "#D98C86", "#F7F3EA", "#93B7C9", "#E8C987", "#C9D6B2", "#F7F3EA", "#D7B9D3"][i]
    d, g = rgrad("#FFE6A6", "#FFE6A600", .5, .5, .5)
    if i in (0, 1, 4, 6): o += d + circ(64, 60, 58, g, .55)                       # a warm lamp deep in the room
    if i == 0: o += path("M52 40l8-15h12l8 15z", "#F3CE79") + line("M66 40v40", "#4C3B33", 3)
    if i == 1: o += plantpot(66, 122, 1.25)
    if i == 2: o += "".join(rect(20 + k * 15, 74 - (k % 3) * 6, 11, 60, ("#A94F45", "#D8A24A", "#4E7F8C", "#6E5A8C", "#C9BFA4", "#5C8757")[k], 1) for k in range(6)) + rect(12, 122, 104, 6, "#6B4A30")
    if i == 3: o += plantpot(40, 124, .95, "#F3C64B") + plantpot(88, 125, 1.1, "#FFFFFF")
    if i == 4:  # a cat on the sill
        o += path("M50 126q-4-34 12-38q-2-8-1-18l8 8h9l8-8q3 12 0 20q16 8 12 36z", "#4A4048") + circ(69, 88, 2.4, "#F2D24E") + circ(80, 88, 2.4, "#F2D24E") + line("M98 124q14-4 10-20", "#4A4048", 6)
    if i == 5: o += line("M64 0v44", "#3B3036", 2) + path("M44 60q20-26 40 0z", "#E9A94C") + rect(44, 59, 40, 4, "#C9822F", 2)
    if i == 7: o += "".join(line(f"M{64+k*14} 0v{22+abs(k)*7}", "#FFF3D8", 1.4, .8) + circ(64 + k * 14, 25 + abs(k) * 7, 4.5, ("#E8C04F", "#D8574D", "#6BA5C9", "#E8C04F", "#D8574D")[k + 2]) for k in range(-2, 3))
    if i in (2, 6): o += rect(0, 0, w, 60, c, 0, .92) + "".join(line(f"M{4+k*12} 0v60", dark(c, .25), 2, .4) for k in range(11)) + "".join(circ(6 + k * 12.5, 60, 6.5, c, .95) for k in range(10))  # half curtain, scalloped
    else: o += curtain(w, h, c, -1) + curtain(w, h, c, 1) + rect(0, 0, w, 15, dark(c, .08)) + "".join(ell(8 + k * 16, 15, 8, 6, dark(c, .08)) for k in range(8)) + line("M0 15" + "".join(f"q8 9 16 0" for _ in range(8)), dark(c, .3), 1.4, .6)
    return o + sheen(w, h) + rect(0, 0, w, 9, "#1E2238", 0, .28) + rect(0, 0, 6, h, "#1E2238", 0, .2)
def loaf(x, y, w, c="#C98438"):
    o = ell(x, y, w, w * .5, dark(c, .25)) + ell(x, y - 1.5, w * .96, w * .46, c) + ell(x - w * .15, y - w * .2, w * .6, w * .18, lite(c, .4), .7)
    return o + "".join(line(f"M{x + k * w * .42 - 3:.1f} {y - w*.32:.1f}q4 {w*.12:.1f} 5 {w*.36:.1f}", "#F4D9A2", 2.4, .95) for k in (-1, 0, 1))
def bun(x, y, r): return ell(x, y, r, r * .72, "#A9672A") + ell(x, y - 1.4, r * .94, r * .64, "#D9994A") + ell(x - r * .2, y - r * .3, r * .45, r * .2, "#F6D79C", .8)
def pretz(x, y, s, c="#A65E22"): return f'<g transform="translate({x-60*s} {y-62*s}) scale({s})">' + line("M89 69C80 64.6 68 53 60 47C52.8 41.6 47.5 26 38.5 26C28.5 26 21 42 21 60C21 82 37 101 60 101C83 101 99 82 99 60C99 42 91.5 26 81.5 26C72.5 26 67.2 41.6 60 47C52 53 40 64.6 31 69", c, 15) + line("M36 92q22 14 48 0M30 36q8-7 14-1M78 34q8-5 14 4", "#EBB266", 5, .9) + "</g>"
def shop(n):
    w, h = 256, 128; o = glassback(w, h, "#8D8A86", "#443B44"); d, g = rgrad("#FFE2A0", "#FFE2A000", .5, .35, .6); o += d + rect(0, 0, w, h, g, 0, .75)
    shelf = lambda y, c="#8A5B34": rect(0, y, w, 6, c) + rect(0, y, w, 1.8, lite(c, .4)) + rect(0, y + 6, w, 5, "#241A22", 0, .28)
    if n == "brot":
        for i in range(7): o += f'<g transform="rotate({-68+u(-6,6):.0f} {30+i*17} 30)">' + ell(30 + i * 17, 30, 26, 6.5, "#B06C2B") + ell(30 + i * 17, 28.6, 24, 4.4, "#DDA052") + "</g>"
        o += rect(14, 40, 124, 14, "#A97845", 2) + "".join(line(f"M{16+k*8} 41l6 12", "#7A5330", 1.4) for k in range(15))
        o += pretz(172, 32, .42) + pretz(214, 30, .42) + shelf(54)
        for i in range(6): o += loaf(26 + i * 41, 81 - (i % 2) * 1, 18, ("#C98438", "#B26F2C", "#D79A4D")[i % 3])
        o += shelf(90)
        for i in range(13): o += bun(14 + i * 19, 114, 10)
        o += rect(0, 120, w, 8, "#7C4F2C")
    if n == "cafe":
        o += "".join(line(f"M{40+k*58} 0v26", "#2F2A30", 1.6) + path(f"M{28+k*58} 38q12-20 24 0z", "#E2A948") + circ(40 + k * 58, 39, 4, "#FFF3C6") for k in range(4)) + shelf(74)
        for i in range(8): o += path(f"M{14+i*30} 60h15v5q0 8-7.5 8t-7.5-8z", ("#F3EDE2", "#D9778C", "#7FB4B0")[i % 3])
        o += "".join(path(f"M{20+i*56} 120v-22q0-6 22-6t22 6v22z", ("#8A4F3A", "#F2D9DC", "#E7C27A", "#6B3B2E")[i]) + rect(20 + i * 56, 97, 44, 5, ("#F5E6CF", "#D9778C", "#FFF6E0", "#C9546A")[i], 2) + circ(42 + i * 56, 90, 4, "#C9374A") for i in range(4)) + rect(0, 119, w, 9, "#8A5B44")
    if n == "eis":
        cs = ["#F4A9BC", "#F7E3A6", "#7A4B35", "#A9D9B4", "#F5F0E4", "#C9486A", "#F2B14E", "#8FC7E8"]
        for r in range(2):
            for i in range(8): x, y = 18 + i * 31.5, 62 + r * 36; o += rect(x - 14, y + 2, 28, 20, "#C9D3D8", 2) + ell(x, y + 1, 13, 9, dark(cs[(i + r * 3) % 8], .12)) + ell(x - 2, y - 2, 10, 6.5, cs[(i + r * 3) % 8]) + ell(x - 5, y - 5, 4, 2, "#FFFFFF", .6)
        o += "".join(path(f"M{24+i*42} 14l8 26l8-26z", "#D79A4F") + circ(32 + i * 42, 11, 10, cs[i]) for i in range(6)) + rect(0, 122, w, 6, "#6FA9A8")
    if n == "buch":
        for r in range(3):
            x = 6
            while x < 250:
                bw = u(6, 12); bh = u(22, 33); o += rect(x, 40 + r * 40 - bh, bw, bh, R.choice(["#A94F45", "#D8A24A", "#4E7F8C", "#6E5A8C", "#C9BFA4", "#5C8757", "#8C5A3C", "#2F4B66"]), 1) + rect(x + 1.5, 44 + r * 40 - bh, bw - 3, 2, "#F6E7C0", 0, .8); x += bw + (u(6, 20) if R.random() < .1 else .8)
            o += shelf(40 + r * 40)
    if n == "friseur":
        for i in range(3): x = 46 + i * 82; o += ell(x, 48, 27, 36, "#C9A45A") + ell(x, 48, 23, 32, "#BFD6DE") + path(f"M{x-12} 66l22-44", "#FFFFFF", .5, 'stroke="#fff" stroke-width="5"') + rect(x - 20, 96, 40, 32, "#9A3F4C", 8) + rect(x - 16, 78, 32, 30, "#B9505C", 9)
        o += rect(0, 90, w, 4, "#EFE6D4")
    if n == "imbiss":
        o += shelf(44) + "".join(rect(14 + i * 22, 20, 12, 24, ("#C9482F", "#E8B53A", "#5C8E46", "#F0E8D6")[i % 4], 3) + rect(17 + i * 22, 13, 6, 8, "#E9E4D8", 1) for i in range(11))
        for i in range(5): x = 28 + i * 50; o += ell(x, 108, 22, 7, "#B87430") + rect(x - 22, 99, 44, 6, "#6FAF4C", 3) + rect(x - 20, 95, 40, 5, "#D8493B", 2) + rect(x - 21, 91, 42, 4, "#F2CC55", 1) + path(f"M{x-22} 92q22-26 44 0z", "#DDA24E")
        o += rect(0, 116, w, 12, "#7C5A3C")
    if n == "klasse":
        o += rect(40, 18, 120, 62, "#7E5A36", 2) + rect(44, 22, 112, 54, "#2F5B4A", 1) + text(100, 46, "A a  B b", 20, "#F3F0E2", "Segoe Print") + text(100, 69, "der die das", 16, "#F6D98A", "Segoe Print")
        o += circ(206, 40, 21, "#5D9CC4") + path("M190 34q8-14 18-6q-2 12-10 12zM204 50q14-10 18-2q-6 12-14 12z", "#7DB568") + line("M206 61v14M194 76h24", "#8C6A3A", 4) + "".join(rect(10 + i * 62, 100, 50, 7, "#C99A5C", 2) + rect(16 + i * 62, 107, 4, 21, "#6F747C") + rect(50 + i * 62, 107, 4, 21, "#6F747C") for i in range(4))
    if n == "bahn":
        o += rect(18, 20, 90, 60, "#22304A", 3) + "".join(rect(24, 27 + i * 12, 22, 6, "#F6C94F", 1) + rect(50, 27 + i * 12, 40 + (i % 3) * 5, 6, "#F3EDDD", 1) for i in range(4)) + circ(180, 46, 26, "#F6F1E2") + line("M180 46v-16M180 46l12 7", "#22304A", 3.4) + rect(0, 98, w, 30, "#8A5B34") + "".join(line(f"M{k*16} 98v30", "#5F3B20", 2) for k in range(17))
    return o + sheen(w, h, .15) + rect(0, 0, w, 10, "#1E2238", 0, .3)
def produce(n):
    o = rect(0, 0, 128, 128, "#4A3320")
    if n == "salat":
        for _ in range(16):
            x, y = u(0, 128), u(0, 128)
            for r, c in ((26, "#4F8E3A"), (20, "#74B34C"), (13, "#A2D069"), (7, "#D5EC9C")):
                o += path("M" + " ".join(f"{x + math.cos(a/11*6.283)*r*u(.8,1.1):.1f},{y + math.sin(a/11*6.283)*r*u(.8,1.1):.1f}" for a in range(11)) + "Z", c, 1, f'stroke="{dark(c,.25)}" stroke-width="1" stroke-linejoin="round"')
    elif n == "karotte":
        for i in range(34): x, y, a = u(0, 128), i * 4, u(-14, 14); o += f'<g transform="translate({x:.0f} {y:.0f}) rotate({a:.0f})">' + path("M-30-7Q-34 0-30 7Q10 7 32 0Q10-7-30-7Z", "#B9521C") + path("M-30-7Q-34 0-30 5Q10 4 30-1Q10-7-30-7Z", "#F08A32") + line("M-22-5v5M-8-4v5M6-3v4", "#C9641F", 1.2, .8) + line("M-31 0l-10-5M-31 0l-11 0M-31 0l-10 5", "#5FA04A", 3) + "</g>"
    elif n == "brot":
        for i in range(20): o += f'<g transform="rotate({u(-30,30):.0f} {(i%4)*36+10} {(i//4)*27+8})">' + loaf((i % 4) * 36 + 10, (i // 4) * 27 + 8, 20, R.choice(["#C98438", "#B26F2C", "#D79A4D"])) + "</g>"
    elif n == "kaese":
        for i in range(14): x, y = u(0, 128), i * 9.5; o += path(f"M{x-24:.0f} {y+8:.0f}L{x+22:.0f} {y-8:.0f}L{x+26:.0f} {y+10:.0f}L{x-22:.0f} {y+20:.0f}Z", "#D79A2E") + path(f"M{x-24:.0f} {y+8:.0f}L{x+22:.0f} {y-8:.0f}L{x+25:.0f} {y-2:.0f}L{x-22:.0f} {y+12:.0f}Z", "#F9DC7C") + circ(x, y + 9, 3, "#B97C1F") + circ(x + 12, y + 5, 2.2, "#B97C1F")
    else:
        c, c2 = {"apfel": ("#D8423A", "#E9B23F"), "tomate": ("#E0452F", "#E0452F"), "kartoffel": ("#C79A5E", "#B5864B"), "orange": ("#F0962E", "#F0962E")}[n]
        for ring in range(2):
            for i in range(42):
                x, y = (i % 7) * 20 + (i // 7 % 2) * 10 + u(-3, 3) - 2, (i // 7) * 22 + u(-3, 3) + ring * 9; q = c if R.random() < .75 else c2; r = 12.5; sy = .78 if n == "kartoffel" else 1
                a = u(0, 180) if n == "kartoffel" else 0
                o += ell(x, y, r, r * sy, dark(q, .38), 1, a) + ell(x - 1, y - 1.4, r * .88, r * .88 * sy, q, 1, a) + ell(x - 3.5, y - 4.5, r * .36, r * .24, "#FFF6E0", .7, -30)
                if n == "tomate": o += path(f"M{x:.0f} {y-2:.0f}l-5 -3l4 0l1 -4l2 4l4 0l-4 3z", "#4F8E3A")
                if n == "apfel": o += line(f"M{x+1:.0f} {y-4:.0f}q1-4 4-6", "#5A3A22", 1.8)
                if n == "kartoffel": o += circ(x + u(-5, 5), y + u(-4, 4), 1, "#7E5A30")
    return o
def bits(n, w, h):
    if n == "louvre":
        o = rect(0, 0, w, h, "#D9D9D9") + rect(1, 1, w - 2, h - 2, "#F4F4F4", 1)
        for y0, y1 in ((9, 60), (68, 119)):
            o += rect(9, y0, w - 18, y1 - y0, "#6E6E72"); y = y0
            while y < y1 - 3: o += rect(9, y, w - 18, 5.2, "#F0F0F0") + rect(9, y + 3.6, w - 18, 1.8, "#A9A9AC"); y += 6.4
            o += f'<rect x="9" y="{y0}" width="{w-18}" height="{y1-y0}" fill="none" stroke="#8C8C90" stroke-width="1.4"/>'
        return o + line(f"M4 3V{h-3}M3 3H{w-3}", "#FFFFFF", 1.6, .9)
    if n == "heart":
        o = "".join(rect(k * 16, 0, 16, h, ("#EDEDED", "#E2E2E2", "#F2F2F2", "#E6E6E6")[k]) + rect(k * 16, 0, 1.6, h, "#7F7F84") + rect(k * 16 + 2, 0, 1.6, h, "#FFFFFF") for k in range(4))
        for y in (14, 98): o += rect(3, y + 14, w - 6, 3, "#8C8C90", 0, .7) + rect(3, y, w - 6, 15, "#F7F7F7", 1) + "".join(circ(8 + k * 16, y + 7, 1.6, "#77777C") for k in range(4))
        return o + path("M32 60c-15-10-14-22-6-22q5 0 6 6q1-6 6-6c8 0 9 12-6 22z", "#3A3340")
    if n == "dark": d, g = grad("#5A4A48", "#2A2230"); return d + rect(0, 0, w, h, g) + rect(0, 96, w, 32, "#6B4A34") + "".join(line(f"M0 {100+k*8}h64", "#3E2A22", 1.4) for k in range(4)) + path("M20 40h24v34h-24z", "#C9A66A") + rect(23, 43, 18, 28, "#7FA58C")
    if n == "lead":
        o = glassback(w, h, "#9FC0C4", "#4E6880")
        for a in range(-4, 9): o += line(f"M{a*16} 0l{h*.6:.0f} {h}M{a*16+w-20} 0l{-h*.6:.0f} {h}", "#2C2A33", 2)
        return o + "".join(path(f"M{x} {y-12}l7 12l-7 12l-7-12z", c, .55) for x, y, c in ((32, 40, "#E8B53A"), (16, 66, "#D8574D"), (48, 66, "#6BA96B"), (32, 92, "#E8B53A")))
    if n == "clock":
        o = circ(64, 64, 63, "#8A6A24") + circ(64, 64, 60, "#D9B24A") + circ(64, 64, 53, "#5F4715") + circ(64, 64, 51, "#FBF5E2")
        for i in range(12): a = i / 12 * 6.283; o += text(round(64 + math.sin(a) * 39, 1), round(64 - math.cos(a) * 39 + 6, 1), str(i or 12), 17, "#2B2433", "Georgia", 'font-weight="bold"')
        return o + "".join(f'<g transform="rotate({i*6} 64 64)">' + rect(63.4, 13.5, 1.2, 3, "#2B2433") + "</g>" for i in range(60))
    if n in ("menu", "menu2"):
        L_ = ["Kaffee", "Kakao", "Kuchen"] if n == "menu" else ["Suppe", "Brot", "Salat"]
        o = rect(0, 0, w, h, "#7A5230") + rect(6, 6, w - 12, h - 12, "#2C3A38") + rect(6, 6, w - 12, 5, "#161D1C", 0, .6) + text(w / 2, 32, "Heute", 20, "#F7E9C2", "Segoe Print") + line(f"M20 39q28 5 56 0", "#E58A9A", 2)
        for i, s in enumerate(L_): o += f'<text x="14" y="{62+i*21}" font-size="11" font-family="Segoe Print" fill="#F3F0E6">{s}</text>' + f'<text x="{w-13}" y="{62+i*21}" font-size="11" text-anchor="end" font-family="Segoe Print" fill="#F6D98A">{(3,2,4)[i]} €</text>'
        return o
    if n in ("menu:eis", "menu:friseur", "menu:kiosk"):
        head, rows = {"menu:eis": ("Eis", (("1 Kugel", "1,50 €"), ("2 Kugeln", "2,80 €"), ("3 Kugeln", "4,00 €"))), "menu:friseur": ("Preise", (("Waschen", "5 €"), ("Schneiden", "20 €"), ("Färben", "40 €"))), "menu:kiosk": ("Kiosk", (("Wasser", "1 €"), ("Saft", "2 €"), ("Brezel", "2 €")))}[n]
        o = rect(0, 0, w, h, "#6A4A33") + rect(5, 5, w - 10, h - 10, "#EFE6CF" if n != "menu:kiosk" else "#2C3A38"); ink, red = ("#3A2E26", "#A33B3F") if n != "menu:kiosk" else ("#F3F0E6", "#F6D98A"); o += text(w / 2, 32, head, 21, red, "Georgia", 'font-weight="bold"') + line(f"M18 40H{w-18}", red, 1.6)
        for i, (a, b) in enumerate(rows): o += f'<text x="10" y="{61+i*21}" font-size="11.5" font-family="Candara" font-weight="bold" fill="{ink}">{a}</text><text x="{w-10}" y="{61+i*21}" font-size="11.5" text-anchor="end" font-family="Candara" font-weight="bold" fill="{ink}">{b}</text>'
        return o
    if n == "offen": return rect(0, 0, w, h, "#5A4030", 6) + rect(4, 4, w - 8, h - 8, "#E9DFC6", 4) + text(w / 2, 41, "Offen", 27, "#35603F", "Georgia", 'font-weight="bold"')
    if n == "poster1": return rect(0, 0, w, h, "#F4E8CC") + rect(5, 5, w - 10, h - 10, "#D9543F") + circ(40, 56, 24, "#F6C94F") + path("M22 104q18-52 36 0z", "#FFF1D2") + text(40, 26, "Fest", 20, "#FFF1D2", "Georgia", 'font-weight="bold"') + text(40, 118, "Samstag", 13, "#FFF1D2", "Candara", 'font-weight="bold"')
    if n == "poster2": return rect(0, 0, w, h, "#F7F2E2") + rect(5, 5, w - 10, h - 10, "#4E8FA8") + path("M5 92q20-34 36-10q14-26 34 4v37h-70z", "#5C9A5A") + circ(56, 38, 10, "#F6D98A") + text(40, 116, "Wandern", 14, "#FFFFFF", "Candara", 'font-weight="bold"')
    if n == "times":
        o = rect(0, 0, w, h, "#24508A") + rect(5, 5, w - 10, h - 10, "#F7F3E4") + rect(5, 5, w - 10, 20, "#24508A") + text(64, 20, "Abfahrt", 15, "#FFFFFF", "Candara", 'font-weight="bold"')
        for i, (t, c) in enumerate((("8:15", "Berlin"), ("9:30", "Köln"), ("11:05", "Bremen"), ("12:45", "Ulm"), ("14:20", "Mainz"))): o += rect(8, 29 + i * 18.4, w - 16, 16, "#F0E2B6" if i % 2 else "#FFFDF4") + f'<text x="13" y="{42+i*18.4}" font-size="13" font-family="Candara" font-weight="bold" fill="#24406A">{t}</text><text x="54" y="{42+i*18.4}" font-size="13" font-family="Candara" fill="#2B2433">{c}</text>'
        return o
    if n == "map": return rect(0, 0, w, h, "#6E4522") + rect(5, 5, w - 10, h - 10, "#DCE8B8") + path("M5 80q40-20 60 6t58-8v44h-118z", "#9CCBE0") + line("M20 10q20 40 50 44t54 40M66 54L60 8", "#FFFFFF", 6) + "".join(rect(x, y, 13, 11, "#D9543F", 1) + path(f"M{x-2} {y}l8.500 -8l8.500 8z", "#8A3F2E") for x, y in ((24, 60), (78, 30), (96, 56), (36, 26))) + circ(66, 55, 6, "#F2B705") + circ(66, 55, 2.4, "#fff")
    if n == "rail":
        o = ""
        for k in range(8):
            x = 16 + k * 32; o += line(f"M{x} 10V124", "#F0F0F0", 4.6) + path(f"M{x-4} 12l4-11l4 11z", "#F0F0F0") + line(f"M{x+16} 96q-9-14 0-26q9 12 0 26M{x+16} 44q-9 10 0 24q9-14 0-24", "#E8E8E8", 3.2)
        return o + line("M0 26H256M0 112H256", "#FFFFFF", 6)
    if n == "wire":
        return "".join(line(f"M{k*16-128} 0L{k*16} 128M{k*16} 0L{k*16-128} 128", "#E4E6E8", 2.2) for k in range(17))
    if n == "wheel":
        return "".join(line(f"M64 64L{64+math.cos(a/14*6.283)*52:.1f} {64+math.sin(a/14*6.283)*52:.1f}", "#D8DCE0", 1.8) for a in range(14)) + '<circle cx="64" cy="64" r="55" fill="none" stroke="#2A2C33" stroke-width="9"/><circle cx="64" cy="64" r="49" fill="none" stroke="#D8DCE0" stroke-width="3"/>' + circ(64, 64, 6, "#D8DCE0")
    if n == "lattice":
        return "".join(line(f"M{k*32-128} 0L{k*32} 128", "#D9D9D9", 7) for k in range(9)) + "".join(line(f"M{k*32} 0L{k*32-128} 128", "#F6F6F6", 7) for k in range(9))
    if n == "crust":
        o = rect(0, 0, w, h, "#D08F42")
        for _ in range(60): o += ell(u(0, 128), u(0, 128), u(8, 26), u(5, 14), R.choice(["#E3AA5C", "#C37C32", "#B56C28", "#EDC07A"]), .28, u(0, 180))
        for _ in range(26): o += ell(u(0, 128), u(0, 128), 2.6, 1.8, "#FFF9EA", .95, u(0, 180))
        return o
    if n == "net": return "".join(line(f"M{k*18+4} 0V128M0 {k*18+4}H128", "#F1EADB", 2.6) for k in range(8))
    if n == "water":
        d, g = grad("#7FD0E2", "#3F9CC4", .3, 1); o = d + rect(0, 0, w, h, g)
        for _ in range(16): x, y = u(-10, w), u(0, h); o += line(f"M{x:.0f} {y:.0f}q{u(8,14):.0f}-5 {u(18,34):.0f} 0", "#E9FBFF", 2.2, .6)
        return o
def croplabel(label):
    """Dark brown letters on cream wood, 88 x 32."""
    d, g = grad("#EBDDBB", "#D8C59C"); o = d + rect(0, 0, 88, 32, g)
    for i in range(5): y = 3 + i * 6.4 + u(-1, 1); o += line(f"M0 {y:.1f}q22 {u(-1.6, 1.6):.1f} 44 0t44 0", "#8C6F45", .7, .28)
    return o + text(44, 21, label, round(min(18, 82 / (len(label) * .56)), 1), "#46290F", "Candara", 'font-weight="bold"')
def atlas_b():
    o = ""; lay = layout.B; late = ("wald", "verkauf")   # added later: drawn last, so that the random strokes of the others stay as they are
    for k, label in [q for q in layout.SIGNS if q[0] not in late]: o += cell(lay[f"sign:{k}"], f'<g transform="scale({lay[f"sign:{k}"][2] / 256})">{sign(k, label.replace("&", "&amp;"))}</g>')
    for n, b in lay.items():
        if n.startswith("fill:"): o += cell(b, produce(n[5:]))
        elif n in ("white",): o += rect(b[0], b[1], b[2], b[3], "#FFFFFF")
        elif n == "metal": d, g = grad("#FFFFFF", "#A9AFB8"); o += cell(b, d + rect(0, 0, 32, 64, g))
        elif n == "lamp": o += cell(b, rect(0, 0, 32, 32, "#FFE7AC") + circ(16, 16, 11, "#FFF8E0"))
        elif not n.startswith(("sign:", "crop:")): o += cell(b, bits(n, b[2], b[3]))
    for k, label in [q for q in layout.SIGNS if q[0] in late]: b = lay[f"sign:{k}"]; o += cell(b, f'<g transform="scale({b[2] / 256})">{sign(k, label)}</g>')
    for k, label in layout.CROPS: o += cell(lay[f"crop:{k}"], croplabel(label))
    return o

def atlas_b2():
    """The second sheet of signs (places are written with x + 1024)."""
    o = rect(0, 0, 1024, 1024, "#A58A62")
    for k, label in layout.SIGNS2: x, y, w, h = layout.B[f"sign:{k}"]; o += cell((x - 1024, y, w, h), f'<g transform="scale({w / 256})">{sign(k, label)}</g>')
    return o

# ---------- atlas L: leaves ----------
def leaf(x, y, ln, wd, a, c, vein=True):
    s = f'<g transform="translate({x:.1f} {y:.1f}) rotate({a:.0f})">' + path(f"M0 0C{wd:.1f} {-ln*.25:.1f} {wd*.9:.1f} {-ln*.72:.1f} 0 {-ln:.1f}C{-wd*.9:.1f} {-ln*.72:.1f} {-wd:.1f} {-ln*.25:.1f} 0 0Z", c)
    s += path(f"M0 0C{-wd:.1f} {-ln*.25:.1f} {-wd*.9:.1f} {-ln*.72:.1f} 0 {-ln:.1f}Z", lite(c, .5), .30)
    return s + (line(f"M0 {-ln*.08:.1f}V{-ln*.86:.1f}", dark(c, .3), 1, .4) if vein else "") + "</g>"
def clump(size, n, ln, seed, tones, wide=.42, fill=.40):
    """A loose ball of leaves: dark ones behind, bright ones on top, pointing outwards. Tones are pale: the tree's own green tints them."""
    R.seed(seed); o = ""; c = size / 2; R0 = size * .5 - ln * .42
    for ring, (t, k, reach) in enumerate(((0, .9, 1.0), (1, 1.1, .96), (2, 1.0, .80), (3, .75, .62))):
        m = int(n * k)
        for i in range(m):
            a = i / m * 6.283 + u(-.3, .3); d = R0 * reach * math.sqrt(u((.2, .1, .02, 0)[ring], 1)); d -= ln * (.35, .45, .5, .5)[ring]; x, y = c + math.cos(a) * d, c + math.sin(a) * d * .96
            q = tones[t]; q = lite(q, u(0, .22)) if y < c else dark(q, u(0, .16)); L_ = ln * u(.75, 1.1); o += leaf(x, y, L_, L_ * wide, math.degrees(a) + 90 + u(-42, 42), q)
    return f'<g transform="translate({c} {c}) scale(.93) translate({-c} {-c})">{o}</g>'
PALE = ["#5E7A52", "#90AD74", "#BCD295", "#E0EDB4"]
def firfringe():
    """Hanging fir branches, light at the tips; dense at the top edge so tiers overlap cleanly."""
    R.seed(21); o = rect(0, 0, 512, 110, "#5F8068"); w = 512
    def spray(x, y, ln, a, c):
        s = f'<g transform="translate({x:.0f} {y:.0f}) rotate({a:.0f})">'
        for i in range(12):
            t = i / 11; yy = ln * t; q = (1 - t * .72) * 24 + 4
            for sd in (-1, 1): s += line(f"M0 {yy:.0f}l{sd*q:.0f} {q*.62:.0f}", mixh(dark(c, .30), lite(c, .32), t * .55 + u(0, .45)), 4.6)
        return s + line(f"M0 0V{ln:.0f}", dark(c, .35), 3) + line(f"M0 {ln-6:.0f}v13", lite(c, .5), 4.4) + "</g>"
    for y, n, ln, c, sh in ((60, 13, 150, "#6E8F74", 0), (24, 12, 165, "#8FB08A", 20), (-20, 13, 165, "#B2CDA0", 0), (-46, 12, 140, "#D0E3B4", 20)):
        for i in range(n + 1): x = i * w / n + sh; [o := o + spray(x + dx, y + u(-12, 12) * (i not in (0, n)), ln, 0 if i in (0, n) else u(-9, 9), c) for dx in (0,)]
    return o
def pine():
    R.seed(23); o = ""
    for ring, (c, n, r) in enumerate((("#5F8068", 70, 118), ("#8FB08A", 60, 104), ("#C2DAAC", 46, 82))):
        for i in range(n): a = u(0, 6.283); d = r * u(0, .45); x, y = 128 + math.cos(a) * d, 128 + math.sin(a) * d; o += line(f"M{x:.0f} {y:.0f}L{128+math.cos(a)*r*u(.8,1.05):.0f} {128+math.sin(a)*r*u(.8,1.05):.0f}", lite(c, u(0, .25)), 4.4)
    return o
def hedge():
    R.seed(25); o = rect(0, 22, 256, 240, "#5E7A52")
    for ring, (c, n) in enumerate((("#6E8B5C", 170), ("#94B078", 170), ("#C3D79C", 110))):
        for i in range(n):
            x, y = u(-6, 262), u(12 + ring * 3, 262)
            for dx in ((0, 256) if x < 14 else (0, -256) if x > 242 else (0,)): o += leaf(x + dx, y, 21, 8.5, u(-70, 70), lite(c, u(0, .25)) if y < 150 else dark(c, u(0, .2)))
    return o
def bloom(x, y, r, c, n=5):
    o = "".join(ell(x + math.cos(k / n * 6.283 + r) * r * .55, y + math.sin(k / n * 6.283 + r) * r * .55, r * .56, r * .5, dark(c, .10) if k % 2 else c) for k in range(n))
    return o + circ(x - r * .2, y - r * .3, r * .3, lite(c, .6), .7) + circ(x, y, r * .24, "#F7D86A")
def flowerrow(cols, seed):
    """A flower box seen from the front: leaves, then blossoms; it tapers at both ends."""
    R.seed(seed); o = ""; w = 512
    top = lambda x: 26 + 26 * abs(x - w / 2) ** 2.2 / (w / 2) ** 2.2
    for c, n in (("#2F6B3C", 90), ("#46894A", 100), ("#69A855", 70)):
        for i in range(n): x = u(14, w - 14); o += leaf(x, u(top(x) + 20, 104), 25, 11, u(-120, 120), lite(c, u(0, .15)))
    for i in range(30): x = u(20, w - 20); o += line(f"M{x:.0f} 88q{u(-10,10):.0f} 14 {u(-8,8):.0f} {u(20,34):.0f}", "#4C8E4A", 3) + leaf(x, u(108, 122), 17, 8, u(150, 210), "#5C9C50")
    for i in range(74):
        x = u(20, w - 20); y = u(top(x) - 6, 96) if R.random() < .8 else u(90, 114); c = R.choice(cols)
        o += circ(x + 1, y + 3, 10, "#1F4A30", .25) + "".join(bloom(x + u(-7, 7), y + u(-6, 6), u(6, 8.5), c) for _ in range(3))
    return o
def blade(x, y, ln, lean, wd, c): return path(f"M{x-wd:.1f} {y}Q{x-wd*.4+lean*.3:.1f} {y-ln*.6:.1f} {x+lean:.1f} {y-ln:.1f}Q{x+wd*.6+lean*.35:.1f} {y-ln*.55:.1f} {x+wd:.1f} {y}Z", c)
def clumpplant(n):
    o = ""; R.seed(hash_(n))
    if n in ("grass0", "grass1"):
        for i in range(30): x = u(26, 102); k = 1 - abs(x - 64) / 60; o += blade(x, 130, u(46, 112) * (.55 + .45 * k), (x - 64) * u(.3, 1.0) + u(-10, 10), u(3, 5), ("#5E9A45", "#7DB457", "#9ACB6B", "#B6DC82")[min(3, i // 8)])
        if n == "grass1":
            for i in range(7): x = u(34, 94); y = u(26, 66); o += line(f"M{x:.0f} {y:.0f}L{64+(x-64)*.5:.0f} 126", "#6BA24F", 2.4) + bloom(x, y, 8.5, ("#FFFFFF", "#F7D64E", "#E88AA6", "#8FA8EC")[i % 4], 6)
    if n in ("tulip", "daisy", "rose", "lavender"):
        for i in range(24): x = u(20, 108); o += blade(x, 130, u(40, 78), u(-14, 14), u(4, 7), ("#3F7F45", "#5A9C4E", "#7AB65C")[i % 3])
        for i in range(15):
            x = u(18, 110); y = u(16, 66) + (i % 3) * 5; o += line(f"M{x:.0f} {y:.0f}L{x*.9+6:.0f} 128", "#4C8E4A", 2.8)
            if n == "tulip": c = R.choice(["#E8475A", "#F6B93E", "#F28BA8", "#B66BD0"]); o += path(f"M{x-9:.0f} {y-8:.0f}q2 20 9 20t9-20l-5 6l-4-8l-4 8z", c) + path(f"M{x-6:.0f} {y-3:.0f}q1 12 5 13q-3-8-1-14z", lite(c, .6), .7)
            if n == "daisy": o += bloom(x, y, 11, R.choice(["#FFFFFF", "#FFFFFF", "#F8DCE6"]), 8) + circ(x, y, 4, "#F2B93A")
            if n == "lavender": o += "".join(ell(x + (k % 2) * 4 - 2, y - 12 + k * 4.4, 4.6, 3.4, ("#8E78D8", "#B09CEB")[k % 2]) for k in range(8))
            if n == "rose": o += leaf(x + 4, y + 20, 15, 6, 60, "#4C8E4A") + circ(x, y, 10.5, "#C23A55") + circ(x - 1, y - 1.5, 8, "#E05A74") + line(f"M{x-4:.0f} {y:.0f}q4-6 7 0q-3 6-6 2", "#A92C48", 2)
    if n == "fern":
        for a in (-62, -38, -16, 6, 28, 50, 70): o += f'<g transform="translate(64 126) rotate({a})">' + "".join(leaf(0, -14 - k * 9, 25 - k * 1.7, 5, sd * 66, mixh("#4B8A46", "#A5CE74", k / 11)) for k in range(11) for sd in (-1, 1)) + line("M0 0V-112", "#5B8A42", 2.4) + "</g>"
    if n == "reed":
        for i in range(20): x = u(34, 94); o += blade(x, 130, u(70, 120), (x - 64) * .5 + u(-10, 10), u(3, 4.6), ("#5E8F4E", "#7FAE5E", "#A3C978")[i % 3])
        for x, y in ((48, 26), (66, 10), (84, 32)): o += line(f"M{x} {y+16}L{x*.7+19:.0f} 128", "#7C8F4E", 3) + rect(x - 5, y, 10, 32, "#6E4526", 5) + rect(x - 3, y + 2, 3, 26, "#A06C3E", 1.5) + line(f"M{x} {y}v-8", "#C9B678", 2)
    return o
def hash_(s): return sum(ord(c) * (i + 3) for i, c in enumerate(s))
def crop(n):
    w, h = 128, 256; o = ""; R.seed(hash_(n) + 1); G1 = ("#3F7F45", "#5A9C4E", "#7AB65C", "#A2CF70")
    if n in ("wheat", "oats"):
        gold = ("#B98A34", "#DDB04E", "#F2D37C") if n == "wheat" else ("#B9A062", "#D9C383", "#EFE0AE")
        for i in range(26):
            x = u(16, 112); top = u(18, 84); lean = u(-14, 14); c = gold[i % 3]; o += line(f"M{x:.0f} 258Q{x:.0f} {top+90:.0f} {x+lean:.0f} {top+30:.0f}", dark(c, .12), 3.4)
            if i % 4 == 0: o += blade(x, 258, u(110, 150), u(-34, 34), 4.5, c)
            if n == "wheat":
                for k in range(7): yy = top + 34 - k * 6; xx = x + lean * (1 + k * .04); o += ell(xx - 4.4, yy, 5.8, 3.2, c, 1, 55) + ell(xx + 4.4, yy, 5.8, 3.2, lite(c, .3), 1, -55)
                o += "".join(line(f"M{x+lean:.0f} {top:.0f}l{q} -17", c, 1.4) for q in (-7, 0, 7))
            else: o += "".join(line(f"M{x+lean:.0f} {top+34-k*7:.0f}l{(-1)**k*13} 7", c, 1.4) + ell(x + lean + (-1) ** k * 14, top + 44 - k * 7, 3, 6, lite(c, .2)) for k in range(6))
    if n == "corn":
        o += line("M64 258V34", "#6FA04A", 9)
        for i, (y, s, ln) in enumerate(((214, -1, 84), (190, 1, 88), (156, -1, 88), (130, 1, 84), (100, -1, 70), (80, 1, 64), (56, -1, 42))): x2 = 64 + s * ln * .68; o += path(f"M64 {y}Q{64+s*ln*.36:.0f} {y-52} {x2:.0f} {y+16}Q{64+s*ln*.3:.0f} {y-30} 64 {y+12}Z", G1[i % 4]) + line(f"M64 {y+4}Q{64+s*ln*.33:.0f} {y-42} {x2:.0f} {y+14}", lite(G1[i % 4], .4), 1.6, .8)
        for s, y in ((1, 128), (-1, 160)): o += f'<g transform="translate({64+s*13} {y}) rotate({s*16})">' + ell(0, 0, 10, 28, "#E8B533") + "".join(circ(-6 + (k % 4) * 4, -20 + (k // 4) * 5.4, 2.2, "#FBE07C") for k in range(32)) + path("M-12 30Q-14-2-4-8Q-2 14 0 32ZM12 30Q14-2 5-4Q2 14 0 32Z", "#7DB457") + line("M0-27q-3-9 2-14M2-27q4-8 8-10", "#B5713A", 2.4) + "</g>"
        o += "".join(line(f"M64 36l{q} -{30-abs(q)*.5:.0f}", "#D9B75C", 3.4) for q in (-20, -11, 0, 11, 20))
    if n == "sunflower":
        o += line("M64 258V70", "#5F9445", 8)
        for y, s in ((206, 1), (176, -1), (146, 1), (122, -1)): o += leaf(64, y, 56, 22, s * 66, G1[1])
        for ring, (r, c) in enumerate(((58, "#D98B1E"), (54, "#F7C233"), (46, "#FFDC5E"))): o += "".join(f'<g transform="rotate({k*360/18+ring*10:.0f} 64 62)">' + path(f"M57 {62-22}Q55 {62-r*.75:.0f} 64 {62-r}Q73 {62-r*.75:.0f} 71 {62-22}Z", c) + "</g>" for k in range(18))
        o += circ(64, 62, 27, "#4B2C18") + circ(64, 62, 19, "#6B4023") + "".join(circ(64 + math.cos(k * 2.4) * math.sqrt(k) * 3.2, 62 + math.sin(k * 2.4) * math.sqrt(k) * 3.2, 1.6, "#A87038") for k in range(56))
    if n == "leafy":   # carrot greens: feathery
        for a in range(-46, 47, 11):
            o += f'<g transform="translate(64 254) rotate({a*.7:.0f})">' + line("M0 0V-150", "#4C8E4A", 3.4)
            for k in range(12): y = -46 - k * 10; q = (1 - abs(k - 5) / 9) * 26; o += "".join(line(f"M0 {y}l{sd*q:.0f} {-q*.55:.0f}M{sd*q*.55:.0f} {y-q*.3:.0f}l{sd*4} -11M{sd*q*.8:.0f} {y-q*.44:.0f}l{sd*7} 2", G1[1 + (k + (a // 11)) % 3], 3.6) for sd in (-1, 1))
            o += "</g>"
    if n in ("potato", "tomato", "berry"):
        base = 150 if n != "tomato" else 30
        if n == "tomato": o += line("M64 258V22", "#A67C4A", 6) + "".join(line(f"M64 {y}q{s*18} -12 {s*34} -4", "#5A9C4E", 3.6) for y, s in ((220, 1), (190, -1), (150, 1), (115, -1), (80, 1)))
        for i in range({"potato": 74, "tomato": 88, "berry": 70}[n]): x = 64 + u(-1, 1) * 50 * (1 if n != "tomato" else .85); y = u(base + 26 + abs(x - 64) * .7, 252); o += leaf(x, y, u(24, 34), u(10, 14), (x - 64) * 1.5 + u(-50, 50), G1[min(3, i // 22)])
        if n == "potato": o += "".join(bloom(u(24, 104), u(168, 200), 8, "#F4EEFF") for _ in range(8))
        if n == "berry":
            for i in range(11): x, y = u(20, 108), u(196, 240); o += path(f"M{x-9:.0f} {y-6:.0f}q9-6 18 0q1 11-9 19q-10-8-9-19z", "#D92F3C") + "".join(circ(x + q, y + r, 1, "#FBE28A") for q, r in ((-4, -1), (3, 0), (0, 5))) + path(f"M{x-8:.0f} {y-7:.0f}l8 5l8-5l-8-3z", "#5FA54C")
            o += "".join(bloom(u(26, 102), u(176, 196), 7, "#FFFFFF") for _ in range(6))
        if n == "tomato":
            for i in range(13): x, y = 64 + u(-34, 34), u(80, 236); c = R.choice(["#E0452F", "#E0452F", "#F08A32"]); o += circ(x, y, 12.5, dark(c, .3)) + circ(x - 1, y - 1, 11, c) + ell(x - 4, y - 5, 3.6, 2.4, "#FFF3E0", .8) + path(f"M{x:.0f} {y-8:.0f}l-8-4l7 0l1-5l2 5l7 0l-7 4z", "#4C8E4A")
    return o
def render(name, body):
    svg = os.path.join(WORK, name + ".svg"); png = os.path.join(WORK, name + ".png")
    open(svg, "w", encoding="utf-8").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 1024 1024">{body}</svg>')
    subprocess.run([INK, svg, "--export-type=png", "--export-width=2048", "--export-filename=" + png], check=True, capture_output=True)
    p = load(png); a = p[..., 3:]; q = down2(np.concatenate([p[..., :3] * a, a], -1)); return q[..., :3], q[..., 3]   # premultiplied
def dilate(pre, a, n=24):
    """Spreads the colours under the see-through parts, so that edges get no dark fringe at any size."""
    c, w = pre.copy(), a.copy(); out = pre / np.maximum(a, 1e-4)[..., None]; known = a > .02
    for r in (1, 2, 4, 8, 16):
        bc = np.stack([blur(c[..., i], r) for i in range(3)], -1); bw = blur(w, r); fresh = ~known & (bw > 1e-4); out[fresh] = (bc / np.maximum(bw, 1e-6)[..., None])[fresh]; known |= fresh
    out[~known] = (.3, .4, .25); return np.clip(out, 0, 1)
which = ["b"]
if "b" in which:
    save(os.path.join(OUT, "town-b2.webp"), np.clip(render("town-b2", atlas_b2())[0], 0, 1), quality=88)
    pre, a = render("town-b", atlas_b()); c = dilate(pre, a); save(os.path.join(OUT, "town-b.webp"), c, a, 86)
    e = np.zeros_like(c)
    for n, (x, y, w, h) in layout.B.items():
        if n in ("lead", "lamp", "dark"): e[y:y + h, x:x + w] = np.clip(c[y:y + h, x:x + w] * .9 + .1, 0, 1)
        if n == "clock": e[y:y + h, x:x + w] = .45
    for _ in range(2): e = down2(e)
    save(os.path.join(OUT, "town-b-e.webp"), e, quality=75)
