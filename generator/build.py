"""Builds every SVG panel and the three READMEs (English, Arabic, Turkish).

    pip install pillow
    python3 generator/build.py

Words and project data: generator/content.py.
Artwork: generator/mockup.png is Azza's original pixel-art mockup. The build crops it (skyline, portrait, about art,
project illustrations, vines, flower strip) and embeds the crops; everything else is drawn here as vector/pixel art.
Icons: real vector logos in generator/icons (Simple Icons CC0, Font Awesome Free CC BY 4.0, Material Design Icons Apache-2.0).
English panels go to assets/, Arabic to assets/ar/, Turkish to assets/tr/. Unused panels are deleted at the end of a run.

Design rule: every visible word of the README is inside a designed SVG panel (no loose Markdown paragraphs).
Layout rule: draw in left-to-right coordinates; the helpers mirror x for Arabic (RTL).
"""
import base64, io, math, os, re, sys, random

try:
    from PIL import Image, ImageFont, ImageFilter, ImageSequence
except ImportError:
    sys.exit("Pillow is required:  pip install pillow")

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from content import SITE, ACTIVITY, PROJECTS, SKILLS, EXPLORING, TIMELINE, LANGS, HERO  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, ".."))
ASSETS = os.path.join(ROOT, "assets")
GIF = os.path.join(ASSETS, "azza-coding-room.gif")
MOCK = os.path.join(HERE, "mockup.png")

# ------------------------------------------------------------------ text measuring
def _font(paths):
    for p in paths:
        try: return ImageFont.truetype(p, 100)
        except OSError: continue
    return ImageFont.load_default()


_fr = _font(["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "DejaVuSans.ttf", "Arial.ttf"])
_fb = _font(["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "DejaVuSans-Bold.ttf", "Arial Bold.ttf"])
_fm = _font(["/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", "DejaVuSansMono.ttf", "Consolas.ttf"])


def tw(t, s, b=False, mono=False):
    return (_fm if mono else _fb if b else _fr).getlength(t) * s / 100


def esc(s): return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
def f1(x): return f"{x:.1f}".rstrip("0").rstrip(".")


def fit(t, s, w, b=False, mn=11):
    while tw(t, s, b) > w and s > mn: s -= 1
    return s


def wrap(text, s, w, b=False):
    out, cur = [], ""
    for word in text.split():
        t = (cur + " " + word).strip()
        if tw(t, s, b) <= w: cur = t
        else:
            if cur: out.append(cur)
            cur = word
    return out + [cur] if cur else out


FONT = "'Segoe UI','Helvetica Neue',Tahoma,'Noto Sans Arabic','DejaVu Sans',Arial,sans-serif"
MONO = "'SFMono-Regular',Consolas,'Liberation Mono',Menlo,'DejaVu Sans Mono',monospace"
SCRIPT = "'Segoe Script','Snell Roundhand','Brush Script MT','Lucida Handwriting',cursive"
BG, BG2, NAVY, NAVY2 = "#231952", "#2d2063", "#1b1448", "#2a2470"
CREAM1, CREAM2, PINK1, PINK2 = "#fbeefb", "#e9c8f6", "#fde6ee", "#f6cff3"
LILAC, LILAC2, PURPLE, INK, CT, ACC = "#b99ae0", "#d9c2f3", "#8f67bf", "#2e2150", "#fff4ff", "#ffb3e6"
EDGE, HOT, GOLD, SUB = "#3a2a78", "#ff7ec8", "#ffd98a", "#4a3a72"
PX, PW = 34, 832          # panel x / width inside the 900px canvas (the vine borders live in the 34px margins)

CSS = """<style>
.tw{animation:tw 2.6s ease-in-out infinite;transform-box:fill-box;transform-origin:center}
@keyframes tw{0%,100%{opacity:.3;transform:scale(.6)}50%{opacity:1;transform:scale(1.2)}}
.fl{animation:fl 3.4s ease-in-out infinite}
@keyframes fl{0%,100%{transform:translateY(0)}50%{transform:translateY(-4px)}}
.sw{animation:sw 4.2s ease-in-out infinite;transform-box:fill-box;transform-origin:50% 0}
@keyframes sw{0%,100%{transform:rotate(-2.2deg)}50%{transform:rotate(2.2deg)}}
.pu{animation:pu 2.4s ease-in-out infinite}
@keyframes pu{0%,100%{opacity:.25}50%{opacity:1}}
.gl{animation:gl 3.2s ease-in-out infinite}
@keyframes gl{0%,100%{opacity:.35}50%{opacity:.8}}
.hb{animation:hb 1.5s ease-in-out infinite;transform-box:fill-box;transform-origin:center}
@keyframes hb{0%,100%{transform:scale(1)}20%{transform:scale(1.25)}40%{transform:scale(1)}}
.da{animation:da 1.6s linear infinite}
@keyframes da{to{stroke-dashoffset:-24}}
.kb{animation:kb 11s ease-in-out infinite alternate;transform-box:fill-box;transform-origin:center}
@keyframes kb{from{transform:scale(1)}to{transform:scale(1.08)}}
.cs{animation:cs 5s linear infinite}
@keyframes cs{to{transform:translateY(-112px)}}
.cs2{animation:cs2 6s linear infinite}
@keyframes cs2{to{transform:translateY(-54px)}}
.eq{animation:eq 1.3s ease-in-out infinite;transform-box:fill-box;transform-origin:bottom}
@keyframes eq{0%,100%{transform:scaleY(.3)}50%{transform:scaleY(1)}}
.st{animation:st 2.2s ease-in-out infinite}
@keyframes st{0%{opacity:0;transform:translateY(4px)}50%{opacity:.8}100%{opacity:0;transform:translateY(-8px)}}
.rot{animation:rot 12s linear infinite}
@keyframes rot{to{transform:rotate(360deg)}}
.dr{animation:dr 7s ease-in-out infinite}
@keyframes dr{0%,100%{transform:translateX(0)}50%{transform:translateX(18px)}}
</style>"""

# ------------------------------------------------------------------ state for the language being built
RTL = False
OUTDIR = ASSETS
CW = 900                      # canvas width of the panel being drawn (used for mirroring)
_n = [0]
WRITTEN = set()
WARNINGS = []


def dly():
    _n[0] += 1
    return f"animation-delay:{(_n[0] * 0.53) % 3:.2f}s"


def put(name, s, folder=None):
    d = folder or OUTDIR
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, name)
    with open(path, "w", encoding="utf-8") as f: f.write(s)
    WRITTEN.add(os.path.abspath(path))


def mir(x, w=0):
    return CW - x - w if RTL else x


def T(x, y, s, size, fill, weight=None, anchor="start", family=None, italic=False, extra=""):
    if RTL: x = CW - x
    d = ' direction="rtl"' if RTL else ""
    a = f' text-anchor="{anchor}"' if anchor != "start" else ""
    w = f' font-weight="{weight}"' if weight else ""
    i = ' font-style="italic"' if italic and not RTL else ""
    fam = f' font-family="{family}"' if family else ""
    return f'<text x="{f1(x)}" y="{f1(y)}" font-size="{size}" fill="{fill}"{w}{a}{d}{i}{fam}{extra}>{esc(s)}</text>'


_icon_cache = {}


def icon(name, x, y, size, fill, vb=None, width=None, extra=""):
    if name not in _icon_cache:
        try: _icon_cache[name] = open(os.path.join(HERE, "icons", name + ".svg"), encoding="utf-8").read()
        except OSError:
            WARNINGS.append(f"missing icon: {name}"); _icon_cache[name] = None
    s = _icon_cache[name]
    if s is None: return ""
    vb = vb or re.search(r'viewBox="([^"]+)"', s).group(1)
    paths = "".join(f'<path d="{d}"/>' for d in re.findall(r'<path[^>]*?\sd="([^"]+)"', s))
    wd = width or size
    return f'<svg x="{f1(mir(float(x), wd))}" y="{f1(float(y))}" width="{wd}" height="{size}" viewBox="{vb}"{extra}><g fill="{fill}">{paths}</g></svg>'


# ------------------------------------------------------------------ original artwork (cropped from the mockup)
_mock = None
_art_cache = {}


def art(box, scale=2, q=88):
    """Crop of Azza's original mockup as an embedded JPEG data URI: (uri, width, height). None if the mockup is missing."""
    global _mock
    if _mock is None:
        try: _mock = Image.open(MOCK).convert("RGB")
        except OSError:
            WARNINGS.append("generator/mockup.png missing: artwork crops skipped"); _mock = False
    if not _mock: return None
    k = (box, scale)
    if k not in _art_cache:
        a, b, c, d = box
        im = _mock.crop(box).resize(((c - a) * scale, (d - b) * scale), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2, 50, 2))
        bio = io.BytesIO(); im.save(bio, "JPEG", quality=q, optimize=True)
        _art_cache[k] = ("data:image/jpeg;base64," + base64.b64encode(bio.getvalue()).decode(), im.width, im.height)
    return _art_cache[k]


ART = dict(portrait=(42, 196, 184, 318), about=(724, 186, 975, 312), sky=(395, 5, 600, 135), vine=(845, 0, 1010, 135),
           edgeL=(0, 140, 40, 640), edgeR=(970, 140, 1010, 640), footer=(0, 628, 1010, 670),
           thumbs=dict(aerosmart=(44, 355, 184, 408), movie=(204, 355, 348, 408), fashion=(370, 355, 506, 408),
                       mlops=(527, 355, 673, 408), hotel=(695, 355, 830, 408), chat=(849, 355, 983, 408)))


def img_el(a, x, y, w, h, rx=0, cid=None, cls="", mode="slice", stroke=EDGE, sw=3):
    """Embedded art clipped to a rounded box (x is the LTR left edge). Empty string if the art is unavailable."""
    if not a: return ""
    cid = cid or f"a{abs(hash((x, y, w, h, a[0][-30:]))) % 10**8}"
    xm = mir(x, w)
    s = (f'<clipPath id="{cid}"><rect x="{f1(xm)}" y="{f1(y)}" width="{f1(w)}" height="{f1(h)}" rx="{rx}"/></clipPath>'
         f'<g clip-path="url(#{cid})"><image{(" class=" + chr(34) + cls + chr(34)) if cls else ""} href="{a[0]}" x="{f1(xm)}" y="{f1(y)}" width="{f1(w)}" height="{f1(h)}" preserveAspectRatio="xMidYMid {mode}"/></g>')
    if stroke: s += f'<rect x="{f1(xm)}" y="{f1(y)}" width="{f1(w)}" height="{f1(h)}" rx="{rx}" fill="none" stroke="{stroke}" stroke-width="{sw}"/>'
    return s


def svg(w, h, body, defs="", bg=True, vines=False):
    base = f'<rect width="{w}" height="{h}" fill="{BG}"/>' if bg else ""
    vn = ""
    if vines:
        l, r = art(ART["edgeL"], 2), art(ART["edgeR"], 2)
        if l and r:
            th = round(PX * 500 / 40)      # one tile: 34px wide
            defs += f'<image id="vl" href="{l[0]}" width="{PX}" height="{th}" preserveAspectRatio="none"/><image id="vr" href="{r[0]}" width="{PX}" height="{th}" preserveAspectRatio="none"/>'
            for k in range((h // th) + 1):
                vn += f'<use href="#vl" x="0" y="{k*th}"/><use href="#vr" x="{w-PX}" y="{k*th}"/>'
            vn = f'<g opacity=".95">{vn}</g>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="{FONT}">{CSS}<defs>'
            f'<linearGradient id="pg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BG}"/><stop offset="1" stop-color="{BG2}"/></linearGradient>'
            f'<linearGradient id="cream" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{CREAM1}"/><stop offset="1" stop-color="{CREAM2}"/></linearGradient>'
            f'<linearGradient id="pink" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{PINK1}"/><stop offset="1" stop-color="{PINK2}"/></linearGradient>'
            f'<linearGradient id="navy" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{NAVY2}"/><stop offset="1" stop-color="{NAVY}"/></linearGradient>'
            f'<linearGradient id="gold" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe9b0"/><stop offset="1" stop-color="#f0b86e"/></linearGradient>'
            f'<filter id="glow" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="3.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
            f'<pattern id="grid" width="16" height="16" patternUnits="userSpaceOnUse"><path d="M16 0H0V16" fill="none" stroke="{LILAC}" stroke-opacity=".10"/></pattern>'
            f'<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="2" fill="#000" opacity=".16"/></pattern>'
            f'{defs}</defs>{base}{vn}{body}</svg>')


# ------------------------------------------------------------------ pixel-art building blocks
def spark(cx, cy, r, f=LILAC, animate=True):
    k = r * .3
    cx = mir(cx)
    cls = f' class="tw" style="{dly()}"' if animate else ""
    return (f'<path{cls} d="M{f1(cx)} {f1(cy-r)}L{f1(cx+k)} {f1(cy-k)}L{f1(cx+r)} {f1(cy)}L{f1(cx+k)} {f1(cy+k)}L{f1(cx)} {f1(cy+r)}L{f1(cx-k)} {f1(cy+k)}L{f1(cx-r)} {f1(cy)}L{f1(cx-k)} {f1(cy-k)}Z" fill="{f}"/>')


def pixmap(rows, pal, x, y, px=4, extra=""):
    """Draw a tiny sprite from a list of strings ('.' = transparent). x is the LTR left edge."""
    w = len(rows[0]) * px
    out = []
    for j, row in enumerate(rows):
        i = 0
        while i < len(row):
            c = row[i]
            if c == ".":
                i += 1; continue
            k = i
            while k < len(row) and row[k] == c: k += 1
            out.append(f'<rect x="{f1(mir(x, w) + i * px)}" y="{f1(y + j * px)}" width="{(k - i) * px}" height="{px}" fill="{pal[c]}"/>')
            i = k
    return f'<g shape-rendering="crispEdges"{extra}>' + "".join(out) + "</g>"


HEART = ["..#.#..", ".#####.", ".#####.", "..###..", "...#..."]
FLOWER = [".p.p.", "ppypp", ".pyp.", "ppypp", ".p.p."]
CAT = ["b..........b", "bb........bb", "bbbbbbbbbbbb", "bbbbbbbbbbbb", "bbebbbbbbebb", "bbbbbnnbbbbb", "bbbbbbbbbbbb", ".bbbbbbbbbb.", "..bbbbbbbb.."]
CAT_PAL = dict(b=CREAM1, e=INK, n=HOT)
UNIV = ["......rrrr......", "....rrrrrrrr....", "..rrrrrrrrrrrr..", ".rrrrrrrrrrrrrr.", "gggggggggggggggg", ".w.ww.ww.ww.ww.w", ".w.ww.ww.ww.ww.w", ".w.ww.wddw.ww.w.", ".w.ww.wddw.ww.w.", "gggggggggggggggg"]
UNIV_PAL = dict(r="#b99ae0", g="#8f67bf", w="#fbeefb", d="#3a2a78")
MON = ["ffffffffffffffff", "fsssssssssssssf.", "fsppsslllsssssf.", "fsssssllssssssf.", "fslllsssslllssf.", "fsssppssssssssf.", "fsllssslllsssff.", "ffffffffffffffff", ".....ffffff.....", "...ffffffffff..."]
MON_PAL = dict(f="#b99ae0", s="#1b1448", p="#ff7ec8", l="#d9c2f3")
CAP = [".......pp.......", ".....pppppp.....", "...pppppppppp...", ".pppppppppppppp.", "...pppppppppp..y", ".....bbbbbb...y.", "....bbbbbbbb..y.", "....bbbbbbbb..yy"]
CAP_PAL = dict(p="#e9c8f6", b="#8f67bf", y="#ffd98a")


def pxbox(x, y, w, h, fill, stroke=EDGE, sw=3, s=6, extra=""):
    """Rectangle with stepped (pixel) corners."""
    x = mir(x, w)
    p = [(x + 2*s, y), (x + w - 2*s, y), (x + w - 2*s, y + s), (x + w - s, y + s), (x + w - s, y + 2*s), (x + w, y + 2*s), (x + w, y + h - 2*s), (x + w - s, y + h - 2*s),
         (x + w - s, y + h - s), (x + w - 2*s, y + h - s), (x + w - 2*s, y + h), (x + 2*s, y + h), (x + 2*s, y + h - s), (x + s, y + h - s), (x + s, y + h - 2*s), (x, y + h - 2*s),
         (x, y + 2*s), (x + s, y + 2*s), (x + s, y + s), (x + 2*s, y + s)]
    d = "M" + "L".join(f"{f1(a)} {f1(b)}" for a, b in p) + "Z"
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<path d="{d}" fill="{fill}"{st} stroke-linejoin="miter" shape-rendering="crispEdges"{extra}/>'


def panel(x, y, w, h, fill="cream"):
    xm = mir(x, w)
    s = (f'<rect x="{xm}" y="{y}" width="{w}" height="{h}" rx="20" fill="url(#{fill})" stroke="{EDGE}" stroke-width="6"/>'
         f'<rect x="{xm+6}" y="{y+6}" width="{w-12}" height="{h-12}" rx="15" fill="none" stroke="{LILAC}" stroke-width="2.5"/>')
    for cx, cy in [(xm+14, y+14), (xm+w-14, y+14), (xm+14, y+h-14), (xm+w-14, y+h-14)]:
        s += f'<circle cx="{cx}" cy="{cy}" r="4" fill="{LILAC}" stroke="{EDGE}" stroke-width="1.5"/>'
    return s


def rect(x, y, w, h, rx, fill, stroke=None, sw=2, extra=""):
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<rect x="{f1(mir(x, w))}" y="{f1(y)}" width="{f1(w)}" height="{f1(h)}" rx="{rx}" fill="{fill}"{st}{extra}/>'


def ribbon(x, y, text, w=None, sz=18, ic=None):
    """Navy label tab with a sparkle (or icon) and text."""
    iw = 30 if ic else 0
    w = w or (tw(text, sz, True) * 0.95 + 58 + iw)
    s = rect(x, y, w, 38, 11, "url(#navy)", LILAC, 2.5)
    s += icon(ic, x + 12, y + 7, 24, ACC) if ic else spark(x + 22, y + 19, 7, "#f3c6f1")
    s += T(x + 40 + iw, y + 26, text, sz, CT, "bold")
    return s, w


def stars(rnd, x0, y0, x1, y1, n):
    return "".join(f'<circle class="tw" style="animation-delay:{rnd.random()*3:.2f}s;animation-duration:{2+rnd.random()*2:.1f}s" cx="{rnd.randint(x0, x1)}" cy="{rnd.randint(y0, y1)}" r="{rnd.choice([1.2,1.6,2,2.4])}" fill="#f3d9ff"/>' for _ in range(n))


def fade_art(a, x, y, w, h, side, cid):
    """Art that fades out toward the text side (side='right' fades its right edge, 'left' its left)."""
    if not a: return ""
    x0, x1 = (0, 1) if side == "right" else (1, 0)
    xm = mir(x, w)
    flip = (side == "right") != RTL
    g0, g1 = (0, 1) if flip else (1, 0)
    return (f'<linearGradient id="{cid}g" x1="{g0}" x2="{g1}"><stop offset=".45" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
            f'<mask id="{cid}m"><rect x="{f1(xm)}" y="{y}" width="{w}" height="{h}" fill="url(#{cid}g)"/></mask>'
            f'<image href="{a[0]}" x="{f1(xm)}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice" mask="url(#{cid}m)"/>')


# ------------------------------------------------------------------ shared ornaments
def diamond(cx, cy, r, fill, stroke=EDGE, sw=1.5):
    return f'<path d="M{f1(cx)} {f1(cy-r)}L{f1(cx+r)} {f1(cy)}L{f1(cx)} {f1(cy+r)}L{f1(cx-r)} {f1(cy)}Z" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'


def ornate(x, y, w, h, fill="cream", edge=EDGE, trim=LILAC, gem=GOLD, pulse=True):
    """Ornate pixel frame: stepped outer edge, inner trim line, gold corner gems, pink studs mid-edge, soft pulsing outline."""
    xm = mir(x, w)
    s = pxbox(x, y, w, h, f"url(#{fill})" if fill in ("cream", "pink", "navy") else fill, edge, 5, 9)
    s += pxbox(x + 11, y + 11, w - 22, h - 22, "none", trim, 2.5, 5)
    s += pxbox(x + 16, y + 16, w - 32, h - 32, "none", trim, 1, 4, ' stroke-dasharray="2 5" opacity=".7"')
    for cx_, cy_ in ((xm + 15, y + 15), (xm + w - 15, y + 15), (xm + 15, y + h - 15), (xm + w - 15, y + h - 15)):
        s += diamond(cx_, cy_, 7, gem)
    for cx_, cy_ in ((xm + w / 2, y + 5), (xm + w / 2, y + h - 5), (xm + 5, y + h / 2), (xm + w - 5, y + h / 2)):
        s += diamond(cx_, cy_, 4.5, HOT)
    if pulse: s += pxbox(x, y, w, h, "none", ACC, 3, 9, f' class="pu" style="{dly()}"')
    return s


def Tn(x, y, s, size, fill, weight=None, anchor="start", family=None, italic=False, extra=""):
    """Text at an absolute x (never mirrored), direction rtl for Arabic."""
    d = ' direction="rtl"' if RTL else ""
    a = f' text-anchor="{anchor}"' if anchor != "start" else ""
    w = f' font-weight="{weight}"' if weight else ""
    i = ' font-style="italic"' if italic and not RTL else ""
    fam = f' font-family="{family}"' if family else ""
    return f'<text x="{f1(x)}" y="{f1(y)}" font-size="{size}" fill="{fill}"{w}{a}{d}{i}{fam}{extra}>{esc(s)}</text>'


class ltr:
    """Draw illustrations un-mirrored inside an RTL panel."""
    def __enter__(self):
        global RTL
        self.old = RTL; RTL = False
    def __exit__(self, *a):
        global RTL
        RTL = self.old


# ------------------------------------------------------------------ 01 hero: the coding-room GIF with the name written over the scene
_gif_uri = [None]


def hero_gif_uri():
    """The original GIF re-quantised to 192 colours (about 10% smaller, visually identical); same frames, same timing, same loop."""
    if _gif_uri[0]: return _gif_uri[0]
    try:
        im = Image.open(GIF)
        frames, durs = [], []
        for f in ImageSequence.Iterator(im):
            frames.append(f.convert("RGB")); durs.append(f.info.get("duration", 400))
        q = [f.quantize(colors=192, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE) for f in frames]
        bio = io.BytesIO()
        q[0].save(bio, "GIF", save_all=True, append_images=q[1:], duration=durs, loop=0, optimize=True, disposal=1)
        raw = bio.getvalue()
        if len(raw) >= os.path.getsize(GIF): raw = open(GIF, "rb").read()
    except OSError:
        WARNINGS.append("assets/azza-coding-room.gif missing: hero skipped"); return None
    _gif_uri[0] = "data:image/gif;base64," + base64.b64encode(raw).decode()
    return _gif_uri[0]


_frames_cache = []


def hero_frames():
    """The ORIGINAL GIF frames re-encoded as 9 JPEGs (q90) shown one after another by SMIL: same pictures, same timing, about half the bytes of the embedded GIF."""
    if _frames_cache: return _frames_cache[0]
    try:
        im = Image.open(GIF)
        uris, durs = [], []
        for f in ImageSequence.Iterator(im):
            bio = io.BytesIO(); f.convert("RGB").save(bio, "JPEG", quality=90, optimize=True, progressive=True)
            uris.append("data:image/jpeg;base64," + base64.b64encode(bio.getvalue()).decode()); durs.append(f.info.get("duration", 400))
    except OSError:
        WARNINGS.append("assets/azza-coding-room.gif missing: hero skipped"); return None
    _frames_cache.append((uris, durs)); return _frames_cache[0]


def hero_picture():
    """SVG markup of the animated coding-room picture (800 x 450)."""
    if HERO.get("encoding", "frames") == "gif":
        uri = hero_gif_uri()
        return f'<image href="{uri}" x="0" y="0" width="800" height="450" preserveAspectRatio="none"/>' if uri else None
    fr = hero_frames()
    if not fr: return None
    uris, durs = fr
    total = sum(durs); out = f'<image href="{uris[0]}" x="0" y="0" width="800" height="450" preserveAspectRatio="none"/>'
    t = 0
    starts = []
    for d in durs: starts.append(t); t += d
    for i in range(1, len(uris)):
        kt = sorted({0.0, starts[i] / total, (starts[i] + durs[i]) / total, 1.0})
        vals = ";".join("1" if starts[i] / total - 1e-9 <= k < (starts[i] + durs[i]) / total - 1e-9 else "0" for k in kt)
        out += (f'<image href="{uris[i]}" x="0" y="0" width="800" height="450" preserveAspectRatio="none" opacity="0">'
                f'<animate attributeName="opacity" values="{vals}" keyTimes="{";".join(f"{k:.5f}" for k in kt)}" calcMode="discrete" dur="{total / 1000:.2f}s" repeatCount="indefinite"/></image>')
    return out


# ------------------------------------------------------------------ banner mode (fallback hero): GIF in a window frame + title banner
def build_hero_frame(L):
    """Window chrome above and below the animated GIF (600px wide, same as the GIF)."""
    global CW
    CW = 600
    top = (rect(2, 2, 596, 44, 12, "url(#navy)", LILAC, 3) + "".join(f'<circle cx="{mir(26 + i*20)}" cy="24" r="6" fill="{c}"/>' for i, c in enumerate((HOT, LILAC, CREAM2)))
           + f'<text x="300" y="29" text-anchor="middle" font-size="15" fill="{LILAC2}" font-family="{MONO}">azza-coding-room.gif</text>'
           + pixmap(HEART, dict(**{"#": HOT}), 560, 17, 4))
    put("hero-top.svg", svg(600, 48, top))
    bot = (f'<rect x="2" y="0" width="596" height="14" rx="6" fill="url(#navy)" stroke="{LILAC}" stroke-width="3"/>' + stars(random.Random(3), 20, 3, 580, 11, 10))
    put("hero-bottom.svg", svg(600, 16, bot))


def build_title(L):
    global CW
    rnd = random.Random(7)
    W, H = 900, 230
    CW = W
    sky, vine = art(ART["sky"], 3), art(ART["vine"], 3)
    body = rect(10, 8, 880, H - 16, 18, "url(#navy)", LILAC, 3) + stars(rnd, 30, 20, 870, H - 20, 30)
    sh = H - 24
    body += fade_art(sky, 14, 12, 340, sh, "right", "sk") + fade_art(vine, 566, 12, 320, sh, "left", "vn")
    body += rect(10, 8, 880, H - 16, 18, "none", LILAC, 3)
    shim = ('<linearGradient id="shim" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="400" y2="0" spreadMethod="repeat">'
            '<stop offset="0" stop-color="#ffffff"/><stop offset=".25" stop-color="#e6c8ff"/><stop offset=".5" stop-color="#ffd1f2"/><stop offset=".75" stop-color="#e6c8ff"/><stop offset="1" stop-color="#ffffff"/>'
            '<animateTransform attributeName="gradientTransform" type="translate" from="0 0" to="400 0" dur="5s" repeatCount="indefinite"/></linearGradient>')
    halo = ' stroke="#1b1448" stroke-width="4" paint-order="stroke"'
    body += (f'<text x="450" y="84" text-anchor="middle" font-size="58" font-style="italic" font-family="{SCRIPT}" fill="url(#shim)"{halo}>{esc(SITE["name"])}'
             f'<tspan font-size="30" font-style="normal" fill="{ACC}" dx="12">♥<animate attributeName="fill" values="{ACC};#ff5fc4;{ACC}" dur="1.4s" repeatCount="indefinite"/></tspan></text>')
    body += T(450, 126, L["tagline"], fit(L["tagline"], 26, 520, True, 17), CT, "bold", "middle", extra=halo)
    body += T(450, 156, L["subline"], fit(L["subline"], 17, 520, False, 12), LILAC2, None, "middle", extra=halo)
    body += T(450, 194, "~ " + L["motto"], fit(L["motto"], 21, 520, False, 14), "#f3c6f1", None, "middle", family=None if RTL else SCRIPT, italic=True, extra=halo)
    put("title.svg", svg(W, H, body, shim))


# ------------------------------------------------------------------ 01b terminal: CRT monitor, typed intro, blinking cursor
def build_terminal(L):
    with ltr():
        _build_terminal(L)


def _build_terminal(L):
    global CW
    W, H = 900, 300
    CW = W
    P = "azza@profile:~$ "
    size = 17
    seq = [("cmd", "whoami"), ("out", SITE["name"]), ("cmd", "cat role.txt"), ("out", L["term_role"]), ("cmd", "ls interests/"), ("out", L["term_interests"]),
           ("cmd", "cat exploring.txt"), ("out", L["term_exploring"]), ("cursor", "")]
    DUR = 18
    t, timing = 0.03, []
    for kind, text in seq:
        if kind == "cursor": timing.append((t, t)); break
        rate = 0.0030 if kind == "cmd" else 0.0024
        a = t; b = a + rate * max(len(text), 1)
        timing.append((a, b)); t = b + (0.012 if kind == "cmd" else 0.028)
    # CRT case
    body = pxbox(8, 4, 884, 270, "url(#bezel)", EDGE, 4, 10)
    body += f'<path d="M24 12H876" stroke="#fff" stroke-opacity=".28" stroke-width="3"/>' + pxbox(8, 4, 884, 270, "none", "#d9c2f3", 1.5, 10, ' opacity=".5"')
    body += f'<rect x="30" y="22" width="840" height="220" rx="24" fill="url(#navy)" stroke="{EDGE}" stroke-width="5"/>'
    body += f'<rect x="34" y="26" width="832" height="212" rx="21" fill="url(#grid)"/>'
    # title bar
    body += f'<path d="M44 62H856" stroke="{LILAC}" stroke-opacity=".5" stroke-width="2"/>'
    for i, c in enumerate((HOT, LILAC, CREAM2)): body += f'<circle cx="{62 + i * 22}" cy="44" r="6" fill="{c}"/>'
    body += f'<text x="450" y="49" text-anchor="middle" font-size="14" fill="{LILAC2}" font-family="{MONO}">azza@profile: ~</text>'
    body += f'<text x="838" y="49" text-anchor="end" font-size="12" fill="{LILAC}" font-family="{MONO}">EN · TR · AR</text>'
    # decorative code window (scrolling bars, no text) and equalizer
    rr = random.Random(5)
    bars = ""
    cols = [ACC, LILAC, "#f3c6f1", GOLD, LILAC2]
    pat = [(rr.choice([0, 0, 14, 28]), rr.randint(30, 150), rr.choice(cols)) for _ in range(8)]
    for k, (ind, ln, c) in enumerate(pat * 2):
        body_y = 110 + k * 14
        bars += f'<rect x="{624 + ind}" y="{body_y}" width="{ln}" height="6" rx="2" fill="{c}" opacity=".85"/>'
        if k % 3 == 0: bars += f'<rect x="{624 + ind + ln + 8}" y="{body_y}" width="{rr.randint(14, 40)}" height="6" rx="2" fill="{LILAC2}" opacity=".5"/>'
    body += pxbox(606, 74, 238, 90, "#150f3c", LILAC, 2.5, 6) + pxbox(606, 78, 238, 22, "url(#navy)", LILAC, 2.5, 6)
    body += f'<text x="620" y="94" font-size="11" fill="{LILAC2}" font-family="{MONO}">~/projects.py</text>' + "".join(f'<circle cx="{826 - i * 12}" cy="89" r="3.5" fill="{c}"/>' for i, c in enumerate((HOT, LILAC, CREAM2)))
    body += f'<clipPath id="csc"><rect x="612" y="106" width="226" height="56"/></clipPath><g clip-path="url(#csc)"><g class="cs">{bars}</g></g>'
    body += pxbox(606, 172, 238, 50, "#150f3c", LILAC, 2.5, 6)
    for i in range(14):
        h = 10 + (i * 7) % 30
        body += f'<rect class="eq" style="animation-delay:{(i * 0.17) % 1.3:.2f}s" x="{620 + i * 16}" y="{214 - 32}" width="10" height="32" fill="{ACC if i % 3 == 0 else LILAC}"/>'
    # typed lines
    defs = ""
    pw_ = tw(P, size, mono=True)
    y = 84
    for idx, ((kind, text), (a, b)) in enumerate(zip(seq, timing)):
        if kind == "cursor":
            body += (f'<g><animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;{a:.4f};0.96;0.9601;1" calcMode="discrete" dur="{DUR}s" repeatCount="indefinite"/>'
                     f'<text x="58" y="{y}" font-size="{size}" fill="{ACC}" font-family="{MONO}">{esc(P)}</text>'
                     f'<rect x="{58 + pw_:.1f}" y="{y - 16}" width="11" height="21" fill="{CT}"><animate attributeName="opacity" values="1;0" dur="1s" calcMode="discrete" repeatCount="indefinite"/></rect></g>')
            continue
        is_cmd = kind == "cmd"
        has_ar = any('؀' <= ch <= 'ۿ' for ch in text)
        x0 = 58 + (pw_ if is_cmd else 0)
        ssz = size if is_cmd else size - 1
        mono = is_cmd or not has_ar
        w = tw(text, ssz, mono=True) if mono else tw(text, ssz) * 1.05
        n = max(len(text), 1)
        kt, vw = [0.0], [0.0]
        if a > 0: kt.append(a); vw.append(0.0)
        for k in range(1, n + 1):
            kt.append(a + (b - a) * k / n); vw.append(w * k / n)
        kt += [0.96, 1.0]; vw += [0.0, 0.0]
        kts = ";".join(f"{k:.4f}" for k in kt)
        xr = x0 + w
        cid = f"t{idx}"
        anim = (f'<animate attributeName="x" values="{";".join(f1(xr - v) for v in vw)}" keyTimes="{kts}" calcMode="discrete" dur="{DUR}s" repeatCount="indefinite"/>' if has_ar else "")
        wanim = f'<animate attributeName="width" values="{";".join(f1(v) for v in vw)}" keyTimes="{kts}" calcMode="discrete" dur="{DUR}s" repeatCount="indefinite"/>'
        defs += f'<clipPath id="{cid}"><rect x="{f1(x0)}" y="{y - 24}" width="{f1(w + 4)}" height="32">{wanim}{anim}</rect></clipPath>'
        fam = f' font-family="{MONO}"' if mono else ""
        if is_cmd:
            body += (f'<g><animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;{a:.4f};0.96;0.9601;1" calcMode="discrete" dur="{DUR}s" repeatCount="indefinite"/>'
                     f'<text x="58" y="{y}" font-size="{size}" fill="{ACC}" font-family="{MONO}">{esc(P)}</text></g>')
            body += f'<g clip-path="url(#{cid})"><text x="{f1(x0)}" y="{y}" font-size="{ssz}" fill="{CT}"{fam}>{esc(text)}</text></g>'
            y += 21
        else:
            d_ = ' direction="rtl"' if has_ar else ""
            body += f'<g clip-path="url(#{cid})"><text x="{f1(xr if has_ar else x0)}" y="{y}" font-size="{ssz}" fill="{LILAC2 if idx > 1 else "#f3c6f1"}" font-weight="bold"{d_}{fam}>{esc(text)}</text></g>'
            y += 17
    # CRT finish: scanlines, vignette, glare
    body += f'<rect x="34" y="26" width="832" height="212" rx="21" fill="url(#scan)"/><rect x="34" y="26" width="832" height="212" rx="21" fill="url(#vig)"/>'
    body += f'<path d="M52 40Q52 32 62 32H330Q250 40 190 70Q120 100 52 150Z" fill="#fff" opacity=".05"/>'
    # lower bezel: vents, plate, LEDs
    for i in range(6): body += f'<path d="M{60 + i * 12} 250l6 16" stroke="{EDGE}" stroke-width="3" stroke-linecap="round" opacity=".7"/>'
    body += pxbox(372, 250, 156, 20, "url(#navy)", EDGE, 2, 4) + f'<text x="450" y="265" text-anchor="middle" font-size="12" font-weight="bold" fill="{LILAC2}" font-family="{MONO}">AZZA-OS</text>'
    for i, c in enumerate((HOT, "#7cffb2", GOLD)): body += f'<circle class="pu" style="{dly()}" cx="{790 + i * 24}" cy="260" r="5" fill="{c}"/>'
    body += pxbox(396, 274, 108, 14, "url(#bezel)", EDGE, 3, 4) + pxbox(330, 286, 240, 12, "url(#bezel)", EDGE, 3, 5)
    body += spark(26, 6, 6, GOLD, False) + spark(874, 6, 6, GOLD, False)
    defs += ('<linearGradient id="bezel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#a48ad8"/><stop offset=".6" stop-color="#7a58b5"/><stop offset="1" stop-color="#5a3f99"/></linearGradient>'
             '<radialGradient id="vig" cx=".5" cy=".5" r=".72"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".5"/></radialGradient>')
    # Give the CRT more vertical room in the profile so it reads as a feature,
    # while keeping its internal layout coordinates easy to maintain.
    put("terminal.svg", svg(1080, 360, f'<g transform="scale(1.2)">{body}</g>', defs))


def build_terminal_road(_L):
    """A roomy animated road below the terminal, with a walking pixel-art student."""
    W, H = 1200, 190
    body = (f'<rect x="0" y="0" width="{W}" height="{H}" fill="{BG}"/>'
            f'<path d="M0 40H{W}M0 154H{W}" stroke="{LILAC}" stroke-width="4" opacity=".75"/>'
            f'<path d="M0 49H{W}V145H0Z" fill="#21183f" stroke="{EDGE}" stroke-width="3"/>'
            f'<path d="M0 57H{W}V137H0Z" fill="#171329"/>')
    # Road markings slide continuously under the walker.
    body += (f'<path d="M0 97H{W}" stroke="{GOLD}" stroke-width="5" stroke-dasharray="54 42" opacity=".95">'
             '<animate attributeName="stroke-dashoffset" values="0;-192" dur="2.4s" repeatCount="indefinite"/></path>')
    # A small pixel-styled student with animated legs and hair, drawn as vector art.
    person = (
        '<g transform="translate(0 0) scale(1)">'
        '<ellipse cx="0" cy="0" rx="27" ry="6" fill="#080712" opacity=".5"/>'
        '<g transform="translate(-9 -6)"><animateTransform attributeName="transform" type="translate" values="-9 -6;-9 -15;-9 -6" dur=".55s" repeatCount="indefinite"/><path d="M-4 0L-8 22H4L2 0Z" fill="#f3c6f1"/></g>'
        '<g transform="translate(9 -6)"><animateTransform attributeName="transform" type="translate" values="9 -6;9 1;9 -6" dur=".55s" repeatCount="indefinite"/><path d="M-2 0L-4 22H8L4 0Z" fill="#b99ae0"/></g>'
        '<rect x="-12" y="-58" width="24" height="43" rx="8" fill="#9b5bc1" stroke="#f3c6f1" stroke-width="2"/>'
        '<path d="M-12-48L-24-31M12-48L22-33" stroke="#f4c9b5" stroke-width="7" stroke-linecap="round"/>'
        '<path d="M-17-83Q-17-105 1-105Q19-104 18-82L14-63H-15Z" fill="#46234f" stroke="#b99ae0" stroke-width="3"/>'
        '<ellipse cx="0" cy="-82" rx="14" ry="17" fill="#f4c9b5"/>'
        '<path d="M-16-84Q-12-108 8-102L19-88L12-89L5-96L-2-88L-13-87Z" fill="#63305e"/>'
        '<circle cx="-5" cy="-81" r="2" fill="#291c42"/><circle cx="6" cy="-81" r="2" fill="#291c42"/>'
        '<path d="M-3-73Q1-70 5-73" fill="none" stroke="#b05e7d" stroke-width="2" stroke-linecap="round"/>'
        '<rect x="-23" y="-98" width="5" height="22" rx="2" fill="#d9c2f3"/><rect x="18" y="-98" width="5" height="22" rx="2" fill="#d9c2f3"/>'
        '</g>')
    body += (f'<g transform="translate(-120 0)"><animateTransform attributeName="transform" type="translate" values="-120 0;1320 0" dur="18s" repeatCount="indefinite"/>'
             f'<g transform="translate(0 133)">{person}</g></g>')
    body += (f'<text x="36" y="31" font-size="14" font-weight="bold" fill="{LILAC2}" font-family="{MONO}">NEXT STOP: MORE CODE</text>'
             f'<circle cx="1154" cy="24" r="5" fill="{HOT}"><animate attributeName="opacity" values="1;.35;1" dur="1.5s" repeatCount="indefinite"/></circle>')
    put("terminal-road.svg", svg(W, H, body, bg=False))



# ------------------------------------------------------------------ project illustrations: Azza's ORIGINAL artwork (cropped from generator/mockup.png, cleaned and enlarged)
ART_W, ART_H = 392, 112




PROJ_BOX = dict(aerosmart=(46, 357, 182, 406), movie=(206, 357, 346, 406), fashion=(372, 357, 504, 406),
                mlops=(529, 357, 671, 406), hotel=(697, 357, 828, 406), chat=(851, 357, 981, 406))
_proj_cache = {}


def proj_photo(pid):
    """The ORIGINAL project illustration (crop of generator/mockup.png), denoised lightly and enlarged 5x with Lanczos. Returns a data URI."""
    if pid not in _proj_cache:
        import numpy as np
        try: import cv2
        except ImportError: cv2 = None
        a, b, c, d = PROJ_BOX[pid]
        im = Image.open(MOCK).convert("RGB").crop((a, b, c, d))
        if cv2 is not None:
            arr = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
            arr = cv2.fastNlMeansDenoisingColored(arr, None, 2, 2, 3, 9)
            arr = cv2.resize(arr, None, fx=5, fy=5, interpolation=cv2.INTER_LANCZOS4)
            bl = cv2.GaussianBlur(arr, (0, 0), 1.6); arr = cv2.addWeighted(arr, 1.35, bl, -0.35, 0)
            im = Image.fromarray(cv2.cvtColor(arr, cv2.COLOR_BGR2RGB))
        else:
            im = im.resize((im.width * 5, im.height * 5), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6, 70, 2))
        bio = io.BytesIO(); im.save(bio, "JPEG", quality=93, optimize=True)
        _proj_cache[pid] = "data:image/jpeg;base64," + base64.b64encode(bio.getvalue()).decode()
    return _proj_cache[pid]


def art_scene(pid, x, y, w=ART_W, h=ART_H, cid=None, lv=None):
    """Original project illustration placed at absolute (x, y); never mirrored. The level chip painted into the mockup is covered by a correct one."""
    cid = cid or f"sc{pid}"
    cw_ = max(w * 0.325, 74); ch_ = h * 0.30
    chip = ""
    if lv:
        chip = (f'<rect x="3" y="-4" width="{f1(cw_ + 2)}" height="{f1(ch_ + 8)}" rx="8" fill="#241f6b" stroke="{LILAC}" stroke-width="2"/>'
                f'<text x="{f1(4 + cw_ / 2)}" y="{f1(4 + ch_ / 2 + 6)}" font-size="17" font-weight="bold" fill="{CT}" text-anchor="middle" direction="ltr">{esc(lv)}</text>')
    return (f'<clipPath id="{cid}"><rect width="{w}" height="{h}" rx="10"/></clipPath><g transform="translate({f1(x)} {f1(y)})"><g clip-path="url(#{cid})">'
            f'<image href="{proj_photo(pid)}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice"/>{chip}</g>'
            f'<rect width="{w}" height="{h}" rx="10" fill="none" stroke="{EDGE}" stroke-width="3"/></g>')


# ------------------------------------------------------------------ language switcher (shared): three tiles filling one row
def build_switch_buttons():
    for code, L in LANGS.items():
        for on in (True, False):
            fill = f'fill="{LILAC}" stroke="{ACC}"' if on else f'fill="url(#navy)" stroke="{LILAC}"'
            col = NAVY if on else CT
            d = ' direction="rtl"' if L["rtl"] else ""
            body = (f'<rect x="70" y="8" width="160" height="42" rx="21" {fill} stroke-width="3"/>'
                    + (f'<rect class="pu" style="{dly()}" x="70" y="8" width="160" height="42" rx="21" fill="none" stroke="{ACC}" stroke-width="3"/>' if on else "")
                    + f'<text x="150" y="35" text-anchor="middle" font-size="17" font-weight="bold" fill="{col}"{d}>{esc(L["switch_label"])}</text>')
            put(f"lang-{code}-{'on' if on else 'off'}.svg", svg(300, 58, body), ASSETS)


# ------------------------------------------------------------------ hero: the coding-room GIF with the name written directly over the scene (no box)
def build_hero(L):
    global CW
    CW = 800
    body = hero_picture()
    if not body: return
    cx = 622
    halo = f' stroke="#150f3c" stroke-width="3.5" paint-order="stroke" stroke-linejoin="round"'
    glow = ' filter="url(#tglow)"'
    sub = wrap(L["subline"], 10.5, 250 if RTL else 290)[:2]
    mot = [m.strip() for m in re.split(r"(?<=[.!?。])\s+", L["motto"]) if m.strip()][:2]
    # very soft darkening behind the text only (no edges)
    body += '<ellipse cx="622" cy="78" rx="160" ry="64" fill="url(#soft)"/>'
    body += f'<text x="{cx}" y="56" text-anchor="middle" font-size="33" font-style="italic" font-family="{SCRIPT}" fill="url(#shim)"{halo}{glow}>{esc(SITE["name"])}</text>'
    body += Tn(cx, 77, L["tagline"], fit(L["tagline"], 13.5, 300, True, 11), CT, "bold", "middle", extra=halo + glow)
    for k, ln in enumerate(sub): body += Tn(cx, 94 + k * 13, ln, 10.5, "#f0dcff", "bold", "middle", extra=halo)
    my = 94 + (len(sub) - 1) * 13 + 32
    for k, ln in enumerate(mot):
        if RTL: body += Tn(766, my + k * 20, ln, 14.5, "#ffb3e6", None, "start", extra=halo + glow)
        else: body += Tn(500, my + k * 20, ln, 16, "#ffb3e6", None, "start", family=SCRIPT, italic=True, extra=halo + glow)
    rtl_ = RTL
    with ltr():
        hx = 772 if rtl_ else 500 + min(tw(mot[-1], 16) * .95 + 8, 170)
        body += f'<g class="hb">{pixmap(HEART, {"#": HOT}, hx, my + (len(mot) - 1) * 20 - 11, 3)}</g>' + spark(486 - 14, 20, 6, "#fff") + spark(776, 14, 5, GOLD) + spark(540, 150, 4, "#fff")
        body += pxbox(3, 3, 794, 444, "none", "#d9c2f3", 2.5, 10, ' opacity=".85"') + pxbox(8, 8, 784, 434, "none", GOLD, 1.2, 8, ' opacity=".7"')
        for cx_, cy_ in ((8, 8), (792, 8), (8, 442), (792, 442)): body += diamond(cx_, cy_, 6, GOLD)
    defs = ('<linearGradient id="shim" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="400" y2="0" spreadMethod="repeat">'
            '<stop offset="0" stop-color="#ffffff"/><stop offset=".25" stop-color="#ead2ff"/><stop offset=".5" stop-color="#ffd1f2"/><stop offset=".75" stop-color="#ead2ff"/><stop offset="1" stop-color="#ffffff"/>'
            '<animateTransform attributeName="gradientTransform" type="translate" from="0 0" to="400 0" dur="5s" repeatCount="indefinite"/></linearGradient>'
            '<radialGradient id="soft" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#150f3c" stop-opacity=".6"/><stop offset=".7" stop-color="#150f3c" stop-opacity=".3"/><stop offset="1" stop-color="#150f3c" stop-opacity="0"/></radialGradient>'
            '<filter id="tglow" x="-20%" y="-40%" width="140%" height="180%"><feGaussianBlur stdDeviation="3" result="b"/><feColorMatrix in="b" type="matrix" values="1 0 .6 0 .35  0 .5 1 0 .1  .6 0 1 0 .45  0 0 0 .9 0" result="c"/><feMerge><feMergeNode in="c"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')
    put("hero.svg", svg(800, 482, body, defs))


# ------------------------------------------------------------------ nav: ONE row
NAV = [("about", "mdi-account", "#about"), ("projects", "mdi-code-tags", "#projects"), ("skills", "mdi-chip", "#skills"),
       ("exploring", "mdi-brain", "#exploring"), ("activity", "simple-github", "#activity"), ("contact", "mdi-email", "#contact")]
SECTION_NO = {"about": "01", "projects": "02", "skills": "03", "exploring": "04", "activity": "05", "contact": "06"}
SECTION_ACC = {"about": "#ff8fd8", "projects": "#ffd66b", "skills": "#8fd0ff", "exploring": "#8fffc0", "activity": "#c9a7ff", "contact": "#ff9ad5"}
SECTION_ICON = {"about": "mdi-account", "projects": "mdi-gamepad-variant", "skills": "mdi-chip", "activity": "simple-github", "exploring": "mdi-brain", "contact": "mdi-send"}


def nav_widths():
    base = [max(24 + 8 + tw(L["nav"][k], 15, True) * 0.95 + 34 for L in LANGS.values()) for k, _, _ in NAV]
    k = 900 / sum(base)
    return [b * k for b in base]


def nav_pcts():
    ws = nav_widths()
    p = [int(w / 9 * 100) / 100 for w in ws]       # percent of 900, floored to 2 decimals
    p[-1] = round(p[-1] - 0.05, 2)
    return p


def build_nav(L):
    global CW
    ws = nav_widths()
    for i, ((key, ic, _), w) in enumerate(zip(NAV, ws)):
        CW = w
        label = L["nav"][key]
        s = fit(label, 15, w - 24 - 8 - 20, True, 11)
        total = 24 + 8 + tw(label, s, True) * 0.95
        x0 = (w - total) / 2
        body = (f'<rect width="{f1(w)}" height="54" fill="url(#navy)"/><path d="M0 1.5H{f1(w)}M0 52.5H{f1(w)}" stroke="{LILAC}" stroke-opacity=".6" stroke-width="3"/>'
                + (f'<path d="M{f1(w - 1)} 12V42" stroke="{LILAC}" stroke-opacity=".45" stroke-width="2"/>' if i < len(ws) - 1 else "")
                + f'<g class="fl" style="{dly()}">{icon(ic, f1(x0), 15, 24, LILAC2)}</g>' + T(x0 + 32, 33, label, s, CT, "bold") + spark(w - 12, 11, 3.5, "#f3c6f1"))
        put(f"nav-{key}.svg", svg(round(w), 54, body))


def build_cta(L):
    global CW
    CW = 300
    for key, ic in (("projects", "mdi-code-tags"), ("github", "simple-github"), ("contact", "mdi-send")):
        label = L["cta"][key]
        primary = key == "projects"
        s = fit(label, 18, 190, True, 13)
        total = 26 + 12 + tw(label, s, True) * 0.95
        x0 = (300 - total) / 2
        fill, txt, ic_col = ("url(#pink)", INK, PURPLE) if primary else ("url(#navy)", CT, LILAC2)
        body = (pxbox(14, 8, 272, 50, fill, LILAC if not primary else EDGE, 3, 6)
                + pxbox(14, 8, 272, 50, "none", ACC, 3, 6, f' class="pu" style="{dly()}"')
                + icon(ic, f1(x0), 20, 26, ic_col) + T(x0 + 38, 39, label, s, txt, "bold"))
        put(f"cta-{key}.svg", svg(300, 66, body))


def build_headers(L):
    global CW
    CW = 900
    rnd = random.Random(3)
    for key, no in SECTION_NO.items():
        title, sub = L["head"][key]
        tW = tw(title, 24, True) * 0.95
        ac = SECTION_ACC[key]
        body = pxbox(10, 6, 880, 54, "url(#navy)", ac, 3, 7) + pxbox(16, 12, 868, 42, "none", ac, 1.5, 5, ' opacity=".4"')
        body += pxbox(24, 14, 50, 38, ac, EDGE, 2.5, 4) + T(49, 40, no, 20, INK, "bold", "middle")
        body += icon(SECTION_ICON[key], 88, 17, 28, ac) + T(126, 41, title, 24, CT, "bold")
        sx = 126 + tW + 28
        avail = 880 - sx - 60
        if sub and avail > 140:
            body += spark(sx - 10, 34, 6, "#f3c6f1") + T(sx + 6, 39, sub, fit(sub, 15, avail - 16, False, 12), LILAC2)
        body += stars(rnd, 640, 14, 870, 50, 6)
        put(f"head-{key}.svg", svg(900, 66, body))
    dv = ""
    for k_, (cx_, ac_) in enumerate(zip((300, 360, 420, 480, 540, 600), SECTION_ACC.values())):
        dv += diamond(cx_ + 0.0, 17, 5, ac_)
    dv += f'<path d="M60 17H280M620 17H840" stroke="{LILAC}" stroke-opacity=".5" stroke-width="2" stroke-dasharray="3 6"/>' + spark(46, 17, 5, "#f3c6f1") + spark(854, 17, 5, "#f3c6f1")
    put("divider.svg", svg(900, 34, dv))


# ------------------------------------------------------------------ 01 about: two wide, short panels side by side
PWID = 416


def pill(x, y, w, text, ic, tsz=14):
    s = pxbox(x, y, w, 30, "url(#navy)", LILAC, 2.5, 5) + pxbox(x, y, w, 30, "none", ACC, 2, 5, f' class="pu" style="{dly()}"')
    iw = 18
    total = iw + 8 + tw(text, tsz, True) * 0.95
    x0 = x + (w - total) / 2
    return s + icon(ic, f1(x0), y + 6, iw, ACC) + T(x0 + iw + 8, y + 20, text, tsz, CT, "bold")


def build_about(L):
    global CW
    CW = PWID
    rows = L["sheet"]
    # -------- measure
    lab_w, ix0, ix1 = 78, 104, PWID - 18
    vw = ix1 - ix0 - lab_w
    blocks = []
    for lab, val in rows:
        vl = wrap(val, 12.5, vw, False)[:4]
        blocks.append((lab, vl, max(1, len(vl)) * 14 + 3))
    left_need = 58 + 4 + sum(b[2] for b in blocks) + 16
    paras = [wrap(p_, 12, 236) for p_ in L["about"]]
    para_h = sum(len(l) * 17 + 6 for l in paras)
    right_need = 58 + max(para_h, 104) + 10 + 2 * 30 + 8 + 10
    H = max(left_need, right_need, 200)
    # -------- character sheet
    body = ornate(6, 6, PWID - 12, H - 12, "cream")
    r, _ = ribbon(22, 16, L["sheet_tab"], PWID - 44, 17, "mdi-account")
    body += r
    pr = art(ART["portrait"], 3)
    pw_, ph_ = 70, 84
    body += img_el(pr, 18, 58, pw_, ph_, 10, "ps") + spark(22 + 16, 82, 5, "#fff") + f'<g class="hb">{pixmap(HEART, {"#": HOT}, 22 + pw_ - 28, 72, 3)}</g>'
    nm = wrap(SITE["name"], 12.5, pw_ + 10, True)
    for k, ln in enumerate(nm): body += T(18 + pw_ / 2, 58 + ph_ + 18 + k * 15, ln, 12.5, INK, "bold", "middle")
    y = 70
    extra = (H - left_need) / len(blocks)
    for lab, vl, rh in blocks:
        body += f'<path d="M{f1(mir(ix0))} {y - 4}l4 -4 4 4 -4 4z" fill="{PURPLE}"/>' + T(ix0 + 12, y, lab, 11, PURPLE, "bold")
        for k, ln in enumerate(vl): body += T(ix0 + lab_w, y + k * 15, ln, 12.5, INK)
        y += rh + extra
        body += f'<path d="M{f1(mir(ix0))} {y - 12}H{f1(mir(ix1))}" stroke="{LILAC}" stroke-opacity=".6" stroke-width="1.2" stroke-dasharray="2 5"/>'
    put("about-sheet.svg", svg(PWID, H, body))
    # -------- about me: illustration + text side by side, trait pills along the bottom
    body = ornate(6, 6, PWID - 12, H - 12, "pink")
    r, _ = ribbon(22, 16, L["about_tab"], PWID - 44, 17, "mdi-send")
    body += r
    pills_y = H - 10 - 10 - 30 - 6 - 30 + 6
    ah = pills_y - 10 - 58
    ar = art(ART["about"], 3)
    body += img_el(ar, 20, 58, 138, ah, 10, "pa") + spark(22 + 134, 80, 6, "#fff") + spark(22 + 14, 66 + ah - 14, 5, GOLD)
    yy = 71
    for ls in paras:
        for ln in ls:
            body += T(168, yy, ln, 12, INK); yy += 17
        yy += 8
    pw2 = (PWID - 44 - 10) / 2
    icons = ["mdi-code-tags", "mdi-chip", "mdi-brain", "mdi-heart"]
    psz = min(fit(t_, 13, pw2 - 20 - 8 - 18, True, 10) for t_ in L["traits"])
    for k, (tx, ic) in enumerate(zip(L["traits"], icons)):
        body += pill(22 + (k % 2) * (pw2 + 10), pills_y + (k // 2) * 36, pw2, tx, ic, psz)
    put("about-me.svg", svg(PWID, H, body))


# ------------------------------------------------------------------ 02 projects: two wide cards per row (fixed pixel width so they stack on narrow screens)
CARD_W = 380          # two cards + the 72 px gutter = 832 px, the width GitHub's README column allows
GUTTER_W = 72
CARD_H = [0]
LCODE = [None]


def _tech_chips(p, iw, sz=11):
    techs = [t.strip() for t in p["tech"].split("·")]
    chips, cx_, cy_ = [], 0, 0
    for t in techs:
        w = tw(t, sz, True) * 0.95 + 16
        if cx_ + w > iw:
            cx_, cy_ = 0, cy_ + 24
            if cy_ > 24: break
        chips.append((cx_, cy_, w, t)); cx_ += w + 5
    return chips, cy_ + 21


BTN_SZ = 11.5


def _btn_w(L_):
    return max(20 + 6 + tw(L["lbl"]["view_repo"], BTN_SZ, True) * 0.95 + 20 for L in LANGS.values())


def _card_need(L, p, iw):
    dl = wrap(L["projects"][p["id"]]["desc"], 12.5, iw - 16)
    return 12 + ART_H + 8 + 28 + 4 + 4 + len(dl) * 16 + 8 + _tech_chips(p, iw - 16)[1] + 16


def build_cards(L):
    global CW
    CW = CARD_W
    M = 4
    BW = CARD_W - 2 * M
    iw = BW - 20
    H0 = max(_card_need(L_, p, iw) for L_ in LANGS.values() for p in PROJECTS)
    H = H0 + 6
    CARD_H[0] = H
    bw_ = _btn_w(L)
    tl = None
    for p in PROJECTS:
        info = L["projects"][p["id"]]
        odd = int(p["n"]) % 2 == 1
        CW = CARD_W + GUTTER_W if odd else CARD_W          # odd cards carry the 72 px gutter on their inner side (flat background), so no separate gutter images are needed
        body = ornate(M, 4, BW, H0 - 4, "cream" if int(p["n"]) % 2 else "pink", pulse=False)
        ix, iy = M + 10, 12
        ax = mir(ix, iw)
        body += art_scene(p["id"], ax, iy, iw, ART_H, f"sc{p['n']}", f"{L['lv']} {p['n']}")
        ry = iy + ART_H + 8                       # title row: title on one side, compact repository button on the other
        body += T(ix + 8, ry + 20, p["title"], fit(p["title"], 14.5, iw - 16 - bw_ - 10, True, 11), INK, "bold")
        bx = ix + iw - 8 - bw_
        bt = L["lbl"]["view_repo"]
        tot = 20 + 6 + tw(bt, BTN_SZ, True) * 0.95
        bx0 = bx + (bw_ - tot) / 2
        body += (pxbox(bx, ry, bw_, 28, "url(#navy)", LILAC, 2.5, 5) + pxbox(bx, ry, bw_, 28, "none", ACC, 2.5, 5, f' class="pu" style="{dly()}"')
                 + icon("simple-github", f1(bx0), ry + 5, 18, CT) + T(bx0 + 26, ry + 19, bt, BTN_SZ, CT, "bold"))
        y = ry + 28 + 4 + 4
        for ln in wrap(info["desc"], 12.5, iw - 16):
            y += 16; body += T(ix + 8, y, ln, 12.5, SUB)
        chips, chh = _tech_chips(p, iw - 16)
        ty0 = y + 8
        for cx_, cy_, w, t in chips:
            body += rect(ix + 8 + cx_, ty0 + cy_, w, 20, 7, PURPLE, "#6d4aa0", 1.5) + T(ix + 8 + cx_ + w / 2, ty0 + cy_ + 14.5, t, 11, CT, "bold", "middle")
        defs_ = ""
        if p["n"] == "03":                                   # row 2, left card: its gutter is the vertical leg of Byte's route
            defs_, _bw = byte_def()
            tl = byte_timeline(RTL, 2 * CARD_W + GUTTER_W, H)
            sx = GUTTER_W / 2 if RTL else CARD_W + GUTTER_W / 2
            body += (f'<path d="M{sx} 0V{H}" stroke="{LILAC}" stroke-opacity=".45" stroke-width="3" stroke-dasharray="2 8" stroke-linecap="square"/>'
                     + byte_layer(tl, RTL, CARD_W if RTL else 0, CORR_H, LCODE[0]))
        put(f"card-{p['n']}.svg", svg(CW, H, body, defs_))



# ------------------------------------------------------------------ Byte: Azza's mascot, used exactly as drawn in generator/byte.png (cropped and scaled, never redrawn)
# ONE Byte walks a single route through the Featured Projects: along the corridor above row 2, down the gutter between the two
# columns of row 2, along the corridor below row 2, and back. The route crosses three separate images (corridor, gutter,
# corridor); every one of them carries the same animation (same sampled timeline), each showing only its own part.
BYTE_H = 84
BYTE_TXT = {"en": ("Hi!", "Coding...", "Exploring!"), "tr": ("Merhaba!", "Kodluyorum...", "Keşfediyorum!"), "ar": ("مرحبًا!", "أبرمج...", "أستكشف!")}
CORR_H = 112                    # height of each walking corridor
SPEED = 38.0                    # px per second: slow and relaxed
DT = 0.1                        # sampling step of the animation (linear interpolation between samples)
STRIDE = 1.5                    # seconds per full step cycle (left leg + right leg)
_byte_cache = []


def byte_def():
    """Returns (defs markup, width): the original Byte picture as one <image id='byte'> (3x resolution) plus clip paths for body / left leg / right leg."""
    if not _byte_cache:
        import numpy as np
        im = Image.open(os.path.join(HERO_DIR if False else HERE, "byte.png")).convert("RGBA")
        m = np.asarray(im)[..., 3] > 12
        ys, xs = np.where(m)
        im = im.crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))
        h = BYTE_H * 3
        w3 = round(im.width * h / im.height)
        im = im.resize((w3, h), Image.LANCZOS)
        bio = io.BytesIO(); im.save(bio, "PNG", optimize=True)
        dw = round(BYTE_H * w3 / h, 1)
        hip, mid = round(BYTE_H * .775, 1), round(dw * .458, 1)
        defs = (f'<image id="byte" href="data:image/png;base64,{base64.b64encode(bio.getvalue()).decode()}" width="{dw}" height="{BYTE_H}"/>'
                f'<clipPath id="cb"><rect x="-4" y="-4" width="{dw + 8}" height="{hip + 4}"/></clipPath>'
                f'<clipPath id="cl"><rect x="-4" y="{hip}" width="{mid + 4}" height="{BYTE_H - hip + 4}"/></clipPath>'
                f'<clipPath id="cr"><rect x="{mid}" y="{hip}" width="{dw - mid + 4}" height="{BYTE_H - hip + 4}"/></clipPath>')
        _byte_cache.append((defs, dw))
    return _byte_cache[0]


def _px_heart(x, y, s, col):
    rows = ["01100110", "11111111", "11111111", "01111110", "00111100", "00011000"]
    return "".join(f'<rect x="{f1(x + i * s)}" y="{f1(y + j * s)}" width="{s}" height="{s}" fill="{col}"/>' for j, r in enumerate(rows) for i, c in enumerate(r) if c == "1")


def _px_star(x, y, s, col):
    rows = ["0001000", "0001000", "0011100", "1111111", "0011100", "0101010", "0001000"]
    return "".join(f'<rect x="{f1(x + i * s)}" y="{f1(y + j * s)}" width="{s}" height="{s}" fill="{col}"/>' for j, r in enumerate(rows) for i, c in enumerate(r) if c == "1")


def _bubble_shape(x, y, w, h, tail_left):
    """Pixel-style speech bubble (cream, purple outline) with a small tail pointing to Byte."""
    tx = x + 10 if tail_left else x + w - 10
    d = 1 if tail_left else -1
    return (f'<rect x="{f1(x)}" y="{f1(y)}" width="{f1(w)}" height="{h}" rx="7" fill="#fdf0ff" stroke="{EDGE}" stroke-width="2.5"/>'
            f'<path d="M{f1(tx)} {f1(y + h - 1)}l{d * -6} 7 {d * 12} -7z" fill="#fdf0ff" stroke="{EDGE}" stroke-width="2.5" stroke-linejoin="round"/>'
            f'<path d="M{f1(tx - 5)} {f1(y + h - 1.4)}h10" stroke="#fdf0ff" stroke-width="3.4"/>')


def _smooth(u):
    return u * u * (3 - 2 * u)


def byte_timeline(rtl, W, CH):
    """The whole route sampled every DT seconds. Returns dict of lists plus T, geometry. All x are LTR top-left coordinates mirrored when rtl."""
    _, bw = byte_def()
    G = CORR_H
    x0, gx, x1 = 22.0, W / 2 - bw / 2, W - 22.0 - bw
    y1, y2 = 14.0, G + CH + 14.0
    A, B, C, D = (x0, y1), (gx, y1), (gx, y2), (x1, y2)
    plan = [("p", 3.4, A, 0), ("m", A, B), ("p", 2.6, B, 1), ("m", B, C), ("p", 2.6, C, 2), ("m", C, D), ("p", 3.4, D, 3),
            ("m", D, C), ("p", 2.6, C, 4), ("m", C, B), ("p", 2.6, B, 5), ("m", B, A)]
    segs, t = [], 0.0
    for e in plan:
        if e[0] == "p": segs.append(dict(k="p", t0=t, t1=t + e[1], a=e[2], b=e[2], tag=e[3])); t += e[1]
        else:
            d = math.hypot(e[2][0] - e[1][0], e[2][1] - e[1][1]); dur = d / SPEED
            segs.append(dict(k="m", t0=t, t1=t + dur, a=e[1], b=e[2], tag=None)); t += dur
    T = math.ceil(t / DT) * DT + DT
    segs[-1]["t1"] = T      # the last move absorbs the rounding
    n = int(round(T / DT))
    xs, ys, bob, ll, rr, flip, mvg = [], [], [], [], [], [], []
    last_flip = 0
    for k in range(n + 1):
        tt = k * DT
        sg = next((s_ for s_ in segs if s_["t0"] <= tt <= s_["t1"] + 1e-9), segs[-1])
        if sg["k"] == "m":
            dur = sg["t1"] - sg["t0"]; u = (tt - sg["t0"]) / dur
            ramp = min(0.9 / dur, 0.5)
            e = _smooth(min(u / ramp, 1)) if u < ramp else (_smooth(min((1 - u) / ramp, 1)) if u > 1 - ramp else 1)
            # trapezoid-like easing: position = integral of the eased speed, normalised
            pos = u if True else e
            # smooth position with soft start / stop
            pos = _smooth(u) * 0.35 + u * 0.65
            x = sg["a"][0] + (sg["b"][0] - sg["a"][0]) * pos
            y = sg["a"][1] + (sg["b"][1] - sg["a"][1]) * pos
            amp = min(1, (tt - sg["t0"]) / 0.7, (sg["t1"] - tt) / 0.7)
            ph = 2 * math.pi * (tt - sg["t0"]) / STRIDE
            lift = lambda v: max(0.0, v)
            ll.append(-9 * amp * lift(math.sin(ph))); rr.append(-9 * amp * lift(-math.sin(ph))); bob.append(-2.2 * amp * abs(math.sin(ph)))
            if sg["a"][0] != sg["b"][0]: last_flip = 0 if sg["b"][0] > sg["a"][0] else 1
            mvg.append(1)
        else:
            x, y = sg["a"]; ll.append(0); rr.append(0); bob.append(0.8 * math.sin(2 * math.pi * tt / 3.0) * 0 if False else 0)
            mvg.append(0)
        # facing: during a pause face the direction of the next move
        if sg["k"] == "p":
            nxt = segs[(segs.index(sg) + 1) % len(segs)]
            if nxt["a"][0] != nxt["b"][0]: last_flip = 0 if nxt["b"][0] > nxt["a"][0] else 1
        xs.append(x); ys.append(y); flip.append(last_flip)
    # bubble windows (start offset inside the segment, duration, content, side decided from x)
    def seg_by_tag(tag): return next(s_ for s_ in segs if s_["tag"] == tag)
    moves = [s_ for s_ in segs if s_["k"] == "m"]
    txt = BYTE_TXT
    ev = [(seg_by_tag(0)["t0"] + .6, 2.4, ("t", 0)), (moves[0]["t0"] + (moves[0]["t1"] - moves[0]["t0"]) * .45, 3.0, ("s",)),
          (seg_by_tag(1)["t0"] + .4, 1.9, ("d",)), (seg_by_tag(2)["t0"] + .4, 2.2, ("t", 1)),
          (moves[2]["t0"] + (moves[2]["t1"] - moves[2]["t0"]) * .5, 3.0, ("h",)), (seg_by_tag(3)["t0"] + .5, 2.4, ("t", 2)),
          (moves[3]["t0"] + (moves[3]["t1"] - moves[3]["t0"]) * .45, 3.0, ("s",)), (seg_by_tag(4)["t0"] + .4, 2.0, ("h",)),
          (seg_by_tag(5)["t0"] + .4, 2.2, ("t", 1)), (moves[5]["t0"] + (moves[5]["t1"] - moves[5]["t0"]) * .5, 2.8, ("d",))]
    return dict(T=T, n=n, xs=xs, ys=ys, bob=bob, ll=ll, rr=rr, flip=flip, ev=ev, geom=(x0, gx, x1, y1, y2, G, CH, W, bw))


def _kt(n): return ";".join(f"{k / n:.5f}".rstrip("0").rstrip(".") if 0 < k < n else str(k // n) for k in range(n + 1))


def _vals(seq, fmt="{:.1f}"): return ";".join(fmt.format(v) for v in seq)


def byte_layer(tl, rtl, offx, offy, code):
    """The animated Byte (and his bubbles) in the coordinates of one image: global route minus the image's offset. Identical timeline in every image."""
    BD, bw = byte_def()
    n, T = tl["n"], tl["T"]
    W = tl["geom"][7]
    kt = _kt(n)
    xs = [(W - x - bw if rtl else x) - offx for x in tl["xs"]]
    ys = [y - offy for y in tl["ys"]]
    pos = ";".join(f"{x:.1f} {y:.1f}" for x, y in zip(xs, ys))
    dur = f'dur="{T:.1f}s" repeatCount="indefinite"'
    fl = ";".join(("-1 1" if (f ^ rtl) else "1 1") if False else ("1 1" if (f == 0) != rtl else "-1 1") for f in tl["flip"])
    # one group: position > bob > [flip wrapper > body, left leg, right leg]
    def leg(cid, vals):
        return (f'<g clip-path="url(#{cid})"><g><animateTransform attributeName="transform" type="translate" values="{";".join("0 " + format(v, ".1f") for v in vals)}" keyTimes="{kt}" {dur}/>'
                f'<use href="#byte"/></g></g>')
    parts = (f'<g clip-path="url(#cb)"><use href="#byte"/></g>' + leg("cl", tl["ll"]) + leg("cr", tl["rr"]))
    flipg = (f'<g transform="translate({bw / 2} 0)"><g><animateTransform attributeName="transform" type="scale" values="{fl}" keyTimes="{kt}" calcMode="discrete" {dur}/>'
             f'<g transform="translate({-bw / 2} 0)">{parts}</g></g></g>')
    shadow = f'<ellipse cx="{bw / 2}" cy="{BYTE_H - 1}" rx="{bw * .42}" ry="3.4" fill="#000" opacity=".30"/>'
    bobg = f'<g><animateTransform attributeName="transform" type="translate" values="{";".join("0 " + format(v, ".1f") for v in tl["bob"])}" keyTimes="{kt}" {dur}/>{flipg}</g>'
    # bubbles ride with Byte; each has its own on/off window; side chosen from where Byte is at that moment
    bub = ""
    heart, star = _px_heart, _px_star
    for (ts, d, spec) in tl["ev"]:
        k0 = min(int(round(ts / DT)), n)
        gx_ = W - tl["xs"][k0] - bw if rtl else tl["xs"][k0]
        left_x = (tl["xs"][k0] if not rtl else W - tl["xs"][k0] - bw)       # on-screen left edge of Byte (before offset)
        if spec[0] == "t": label = BYTE_TXT[code][spec[1]]; bwid = max(tw(label, 12.5, True) * .95 + 22, 40)
        elif spec[0] == "d": bwid = 44
        else: bwid = 34
        right_side = left_x + bw + 8 + bwid < W - 8
        if left_x > W / 2 and not (left_x + bw + 8 + bwid < W - 8): right_side = False
        if left_x < W / 2: right_side = True
        bx = bw + 4 if right_side else -(bwid + 4)
        by = 0
        inner = ""
        cxm = bx + bwid / 2
        if spec[0] == "t": inner = Tn(cxm, 17, label, 12.5, INK, "bold", "middle")
        elif spec[0] == "d": inner = "".join(f'<circle cx="{cxm - 10 + i * 10}" cy="13" r="2.8" fill="{PURPLE}"/>' for i in range(3))
        elif spec[0] == "s": inner = star(cxm - 7, 6, 2, GOLD if False else "#e8b24a")
        elif spec[0] == "h": inner = heart(cxm - 8, 6, 2, HOT)
        shape = _bubble_shape(bx, by, bwid, 24, tail_left=right_side)
        # opacity keyframes: 0 until on, ramp .3s up, hold, ramp .4s down
        op = []
        for k in range(n + 1):
            tt = k * DT
            if tt < ts or tt > ts + d + 0.4: op.append(0)
            elif tt < ts + 0.3: op.append((tt - ts) / 0.3)
            elif tt <= ts + d: op.append(1)
            else: op.append(max(0.0, 1 - (tt - ts - d) / 0.4))
        if max(op) <= 0: continue
        # a gentle pop: rises 5px while appearing
        rise = ";".join(f"0 {(1 - o) * 5:.1f}" for o in op)
        bub += (f'<g opacity="0"><animate attributeName="opacity" values="{_vals(op, "{:.2f}")}" keyTimes="{kt}" {dur}/>'
                f'<g><animateTransform attributeName="transform" type="translate" values="{rise}" keyTimes="{kt}" {dur}/>{shape}{inner}</g></g>')
    return f'<g><animateTransform attributeName="transform" type="translate" values="{pos}" keyTimes="{kt}" {dur}/>{shadow}{bobg}{bub}</g>'


def build_byte(L, code):
    """Corridor above row 2, the gutter between the two columns of row 2, the corridor below row 2, and the blank gutters of rows 1 and 3."""
    global CW
    BD, bw = byte_def()
    rtl = L["rtl"]
    W, G, CH = 2 * CARD_W + GUTTER_W, CORR_H, CARD_H[0]
    tl = byte_timeline(rtl, W, CH)
    x0, gx, x1, y1, y2, _, _, _, _ = tl["geom"]
    gx_screen = lambda x: (W - x - bw) if rtl else x
    cxg = W / 2                                       # centre of the gutter
    left_end, right_end = (x0, x1)
    def trail(y, xa, xb):
        a_, b_ = sorted((gx_screen(xa) + bw / 2, gx_screen(xb) + bw / 2))
        return (f'<path d="M{f1(a_)} {y}H{f1(b_)}" stroke="{LILAC}" stroke-opacity=".45" stroke-width="3" stroke-dasharray="2 8" stroke-linecap="square"/>'
                + diamond(a_, y, 4, "#f3c6f1") + diamond(b_, y, 4, "#f3c6f1"))
    feet = y1 + BYTE_H + 4
    # corridor 1: Byte walks from the left end to the gutter
    body = trail(feet, x0, gx) + byte_layer(tl, rtl, 0, 0, code)
    put("byte-path-1.svg", svg(W, G, body, BD))
    # corridor 2: from the gutter to the right end
    body = trail((y2 - (G + CH)) + BYTE_H + 4, gx, x1) + byte_layer(tl, rtl, 0, G + CH, code)
    put("byte-path-2.svg", svg(W, G, body, BD))


# ------------------------------------------------------------------ 03 skills: one inventory made of clickable tiles (9 x 3)
def hexbadge(cx, cy, text, col, r=22):
    cx = mir(cx)
    pts = " ".join(f"{f1(cx + r * math.cos(k * 1.0472 + 0.5236))},{f1(cy + r * math.sin(k * 1.0472 + 0.5236))}" for k in range(6))
    return (f'<polygon points="{pts}" fill="{NAVY}" stroke="{col}" stroke-width="3"/>'
            f'<text x="{f1(cx)}" y="{f1(cy + 6)}" text-anchor="middle" font-size="16" font-weight="bold" fill="{col}" font-family="{MONO}" direction="ltr">{esc(text)}</text>')


SKILL_DEFS = ('<linearGradient id="py" x1="0" y1="0" x2="1" y2="1"><stop offset=".5" stop-color="#4b8bbe"/><stop offset=".5" stop-color="#ffd43b"/></linearGradient>'
              '<linearGradient id="java" x1="0" y1="0" x2="0" y2="1"><stop offset=".42" stop-color="#ff5a3c"/><stop offset=".42" stop-color="#ffa726"/></linearGradient>')
SK_COLS, SK_TW, SK_TH = 9, 100, 94
PLATE = "#b79ae6"


def skill_items():
    return [it for _, lst in SKILLS for it in lst]


def skill_url(link):
    return f'{SITE["github"]}/{link[5:]}' if link.startswith("repo:") else link


def build_skills(L):
    global CW
    CW = 900
    items = skill_items()
    rows = (len(items) + SK_COLS - 1) // SK_COLS
    # top bar: cream frame top with the title banner
    CW = 900
    t = L["inventory_title"]
    bw = tw(t, 22, True) * 0.95 + 120
    body = f'<rect x="10" y="8" width="880" height="62" rx="0" fill="url(#cream)"/>'
    body += pxbox(10, 6, 880, 66, "url(#cream)", EDGE, 5, 8) + pxbox(21, 17, 858, 44, "none", PURPLE, 2.5, 5)
    body += pxbox(450 - bw / 2, 14, bw, 46, "url(#navy)", ACC, 3, 6) + icon("mdi-chip", 450 - bw / 2 + 18, 22, 30, ACC) + T(450 - bw / 2 + 58, 45, t, 22, CT, "bold") + spark(450 + bw / 2 - 24, 37, 7, GOLD)
    body += spark(60, 38, 8, PURPLE) + spark(840, 38, 8, PURPLE) + pixmap(HEART, {"#": HOT}, 84, 31, 4, ' class="hb"') + pixmap(HEART, {"#": HOT}, 796 - 28, 31, 4, ' class="hb"')
    body += "".join(diamond(cx_, 18, 5, GOLD) for cx_ in (20, 880)) + diamond(450, 8, 4, HOT)
    put("skills-top.svg", svg(900, 76, body))
    body = pxbox(10, -20, 880, 36, "url(#cream)", EDGE, 5, 8) + pxbox(21, -30, 858, 40, "none", PURPLE, 2.5, 5)
    body += "".join(diamond(cx_, 8, 5, GOLD) for cx_ in (20, 880)) + diamond(450, 12, 4, HOT)
    put("skills-bottom.svg", svg(900, 18, body))
    for i, (name, ic, colr, link) in enumerate(items):
        c, r_ = i % SK_COLS, i // SK_COLS
        W_, H_ = SK_TW, SK_TH
        CW = W_
        fillc = f"url(#{colr})" if colr in ("py", "java") else colr
        halo = colr if colr.startswith("#") else ("#4b8bbe" if colr == "py" else "#f89820")
        body = f'<rect width="{W_}" height="{H_}" fill="{PLATE}"/><rect width="{W_}" height="{H_}" fill="url(#grid)"/>'
        # frame sides on the first / last column
        if c == 0: body += f'<rect x="10" y="0" width="5" height="{H_}" fill="{EDGE}"/><rect x="21" y="0" width="2.5" height="{H_}" fill="{PURPLE}"/><rect x="0" y="0" width="10" height="{H_}" fill="url(#pg)"/>'
        if c == SK_COLS - 1: body += f'<rect x="{W_ - 15}" y="0" width="5" height="{H_}" fill="{EDGE}"/><rect x="{W_ - 23.5}" y="0" width="2.5" height="{H_}" fill="{PURPLE}"/><rect x="{W_ - 10}" y="0" width="10" height="{H_}" fill="url(#pg)"/>'
        sx0 = 26 if c == 0 else 6
        sx1 = W_ - (26 if c == SK_COLS - 1 else 6)
        sw_ = sx1 - sx0
        cxm = (sx0 + sx1) / 2
        body += pxbox(sx0, 5, sw_, H_ - 10, "url(#navy)", EDGE, 2.5, 5) + pxbox(sx0 + 4, 9, sw_ - 8, H_ - 18, "none", LILAC, 1, 4, ' opacity=".45"')
        body += f'<circle cx="{f1(mir(cxm))}" cy="36" r="24" fill="{halo}" opacity=".15"/>'
        if name == "Stored procedures & triggers":
            g = f'<text x="{f1(mir(cxm))}" y="46" text-anchor="middle" font-size="26" font-weight="bold" fill="{fillc}" font-family="{MONO}" direction="ltr">{{ }}</text>'
        elif ic is None:
            g = hexbadge(cxm, 36, "F8" if name == "Flake8" else name[:2], fillc)
        else:
            vb, wd = None, None
            if ic == "simple-mysql": vb, wd = "0 3.85 24 16.3", 44
            if ic == "fa-java": wd = 30
            sz = 40 if ic == "fa-java" else 36
            g = icon(ic, f1(cxm - (wd or sz) / 2), 16, sz, fillc, vb, wd)
        body += f'<g class="fl" style="{dly()}">{g}</g>'
        lab = L["skill_labels"].get(name, name)
        sz = 12
        ls = wrap(lab, sz, sw_ - 8, True)
        while len(ls) > 2 and sz > 9: sz -= 1; ls = wrap(lab, sz, sw_ - 8, True)
        for k, ln in enumerate(ls[:2]): body += T(cxm, 70 + k * 12 + (0 if len(ls) > 1 else 5), ln, sz, CT, "bold", "middle")
        put(f"skill-{i:02d}.svg", svg(W_, H_, body, SKILL_DEFS))


# ------------------------------------------------------------------ 05 currently exploring: compact colourful quest tiles
QUEST_COL = dict(ml="#ff7ec8", mlops="#b99ae0", fullstack="#ffd98a", nlp="#7cc4ff", llm="#9d7fd8", genai="#f08ad0", cv="#7cffb2")


def glyph(kind, cx, cy):
    """Hand-drawn learning illustrations (cx, cy centre, ~44px)."""
    m = mir(cx)
    if kind == "ml": return icon("mdi-brain", cx - 20, cy - 20, 40, ACC)
    if kind == "fullstack": return icon("mdi-layers-triple", cx - 20, cy - 20, 40, GOLD)
    if kind == "llm": return icon("mdi-chip", cx - 20, cy - 20, 40, LILAC2) + spark(cx + 18, cy - 18, 6, GOLD)
    if kind == "mlops":
        return (f'<path d="M{f1(m-18)} {cy}C{f1(m-18)} {cy-18} {f1(m-3)} {cy-18} {f1(m)} {cy}S{f1(m+18)} {cy+18} {f1(m+18)} {cy}S{f1(m+3)} {cy-18} {f1(m)} {cy}S{f1(m-18)} {cy+18} {f1(m-18)} {cy}Z" fill="none" stroke="{LILAC2}" stroke-width="5" stroke-linecap="round"/>'
                f'<circle cx="{f1(m-18)}" cy="{cy}" r="3.5" fill="{ACC}"/><circle cx="{f1(m+18)}" cy="{cy}" r="3.5" fill="{ACC}"/>')
    if kind == "nlp":
        return (f'<rect x="{f1(m-20)}" y="{cy-16}" width="40" height="28" rx="8" fill="#7cc4ff"/><path d="M{f1(m-8)} {cy+12}l-3 10 12 -10z" fill="#7cc4ff"/>'
                f'<path d="M{f1(m-11)} {cy-7}h22M{f1(m-11)} {cy}h14" stroke="{NAVY}" stroke-width="3.5" stroke-linecap="round"/>')
    if kind == "genai":
        return (f'<path d="M{f1(m-16)} {cy+18}L{f1(m+10)} {cy-8}" stroke="{LILAC2}" stroke-width="6" stroke-linecap="round"/>' + spark(cx + 12, cy - 12, 11, GOLD) + spark(cx - 3, cy - 20, 5, ACC) + spark(cx + 20, cy + 2, 4, ACC))
    if kind == "cv":
        return (f'<path d="M{f1(m-22)} {cy}Q{f1(m)} {cy-22} {f1(m+22)} {cy}Q{f1(m)} {cy+22} {f1(m-22)} {cy}Z" fill="{CT}" stroke="#7cffb2" stroke-width="3"/>'
                f'<circle cx="{f1(m)}" cy="{cy}" r="8" fill="{PURPLE}"/><circle cx="{f1(m)}" cy="{cy}" r="3.5" fill="{NAVY}"/><circle cx="{f1(m+3)}" cy="{cy-3}" r="2" fill="#fff"/>')
    return ""


def build_exploring(L):
    global CW
    CW = 900
    rnd = random.Random(13)
    items = [(k, *L["exploring"][k]) for k in EXPLORING]
    tw_, th_, gap = 204, 98, 10
    x0, y0 = (900 - (4 * tw_ + 3 * gap)) / 2, 56
    H = y0 + 2 * th_ + gap + 18
    body = pxbox(10, 6, 880, H - 12, "url(#navy)", LILAC, 3, 8) + pxbox(10, 6, 880, H - 12, "url(#grid)", None, 0, 8) + stars(rnd, 24, 16, 876, H - 20, 24)
    bt = L["board_title"]
    bw = tw(bt, 20, True) * 0.95 + 100
    body += pxbox(450 - bw / 2, 14, bw, 38, "url(#gold)", EDGE, 3, 5) + T(450, 40, bt, 20, INK, "bold", "middle") + spark(450 - bw / 2 + 22, 33, 7, "#fff") + spark(450 + bw / 2 - 22, 33, 7, "#fff")
    for i in range(8):
        c, r_ = i % 4, i // 4
        x, y = x0 + c * (tw_ + gap), y0 + r_ * (th_ + gap)
        if i < len(items):
            k, name, sub = items[i]
            col = QUEST_COL[k]
            g = f'<g class="fl" style="{dly()}">'
            g += pxbox(x, y, tw_, th_, col, EDGE, 3, 6) + pxbox(x + 6, y + 6, tw_ - 12, th_ - 12, "none", "#fff", 1.5, 4, ' opacity=".55"')
            g += f'<rect x="{f1(mir(x + 6, tw_ - 12))}" y="{y + 6}" width="{tw_ - 12}" height="{(th_ - 12) / 2}" fill="#fff" opacity=".14"/>'
            g += f'<circle cx="{f1(mir(x + 38))}" cy="{y + 33}" r="22" fill="{NAVY2}" stroke="{EDGE}" stroke-width="3"/><g class="gl">{glyph(k, x + 38, y + 33)}</g>'
            ls = wrap(name, 15, tw_ - 88 - 10, True)
            sz = 15
            if len(ls) > 2: sz = 13; ls = wrap(name, sz, tw_ - 88 - 10, True)
            for j, ln in enumerate(ls[:3]): g += T(x + 72, y + 24 + (0 if len(ls) > 1 else 8) + j * (sz + 2), ln, sz, INK, "bold")
            building = k in ("ml", "mlops", "fullstack")
            ssz = fit(sub, 11.5, tw_ - 44, True, 9)
            ch_ = 22
            g += rect(x + 14, y + th_ - ch_ - 9, tw_ - 28, ch_, 9, NAVY if building else "#fbeefb", EDGE, 2)
            g += T(x + tw_ / 2, y + th_ - ch_ - 9 + 15, sub, ssz, CT if building else INK, "bold", "middle")
            g += spark(x + tw_ - 16, y + 14, 5, "#fff") + "</g>"
            body += g
        else:
            note = L["exploring_note"]
            g = pxbox(x, y, tw_, th_, "url(#cream)", EDGE, 3, 6) + pxbox(x + 6, y + 6, tw_ - 12, th_ - 12, "none", PURPLE, 1.5, 4, ' stroke-dasharray="3 4"')
            g += icon("mdi-heart", x + tw_ / 2 - 12, y + 12, 24, HOT)
            for j, ln in enumerate(wrap(note, 14, tw_ - 36, True)[:3]): g += T(x + tw_ / 2, y + 56 + j * 18, ln, 14, INK, "bold", "middle")
            body += g
    put("exploring.svg", svg(900, H, body))


# ------------------------------------------------------------------ 04 GitHub activity frames (the cards themselves come from external services)
def build_activity(L):
    global CW
    CW = 900
    ac = L["act"]
    for key, ic in (("snake", "simple-github"), ("stats", "mdi-chip"), ("graph", "mdi-layers-triple")):
        txt = ac[key]
        r, w = ribbon(30, 10, txt, None, 18, ic)
        body = pxbox(10, 4, 880, 54, "url(#navy)", LILAC, 3, 6) + r
        sn = "".join(f'<rect x="{f1(mir(560 + i * 14))}" y="{20 + (6 if i % 2 else 0)}" width="12" height="12" fill="{ACC if i == 9 else LILAC}"/>' for i in range(10))
        body += f'<g class="dr" opacity=".9">{sn}</g>' + stars(random.Random(2 + len(key)), 400, 10, 860, 48, 8)
        put(f"act-{key}.svg", svg(900, 62, body))
    more = ac["more"]
    bw = tw(more, 18, True) * 0.95 + 90
    body = pxbox(10, 6, 880, 54, "url(#navy)", LILAC, 3, 6) + pxbox(450 - bw / 2, 12, bw, 40, "url(#pink)", EDGE, 2.5, 5)
    body += icon("simple-github", 450 - bw / 2 + 18, 20, 24, PURPLE) + T(450 - bw / 2 + 52, 38, more, 18, INK, "bold") + spark(40, 32, 6, ACC) + spark(860, 32, 6, ACC)
    put("act-more.svg", svg(900, 66, body))


# ------------------------------------------------------------------ 06 contact: one compact row of link tiles + a small flower footer
def contact_items(L):
    return (("linkedin", SITE["linkedin_txt"], "fa-linkedin-in", "#2f6fc7", SITE["linkedin_url"]), ("email", SITE["email"], "mdi-email", "#c8489f", "mailto:" + SITE["email"]),
            ("github", SITE["github_txt"], "simple-github", "#3b2a78", SITE["github"]), ("top", L["back"], None, "#8f67bf", "#top"))


def contact_widths():
    base = [max(70 + tw(contact_items(L_)[i][1], 14, True) * 0.95 + 24 for L_ in LANGS.values()) for i in range(4)]
    k = 900 / sum(base)
    return [b * k for b in base]


def contact_pcts():
    p = [int(w / 9 * 100) / 100 for w in contact_widths()]
    p[-1] = round(p[-1] - 0.05, 2)
    return p


def build_contact(L):
    global CW
    for (name_, label, ic, colr, _), TWd in zip(contact_items(L), contact_widths()):
        CW = TWd
        s = fit(label, 14, TWd - 70 - 14, True, 10)
        body = (pxbox(8, 6, TWd - 16, 58, "url(#navy)", LILAC, 3, 6) + pxbox(8, 6, TWd - 16, 58, "none", ACC, 2.5, 6, f' class="pu" style="{dly()}"')
                + rect(20, 17, 36, 36, 9, colr))
        if ic: body += icon(ic, f1(38 - 11), 24, 22, "#fff")
        else: body += f'<path d="M{f1(mir(38))} 43V29M{f1(mir(31))} 35L{f1(mir(38))} 28L{f1(mir(45))} 35" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
        body += T(66, 40, label, s, CT, "bold")
        put(f"btn-{name_}.svg", svg(round(TWd), 70, body))
    CW = 900
    fa = art(ART["footer"], 3)
    H = 66
    body = (f'<image href="{fa[0]}" width="900" height="{H}" preserveAspectRatio="none"/>' if fa else "") + stars(random.Random(31), 20, 6, 880, 44, 14)
    t = L["thanks"]
    pw_ = tw(t, 16, True) * 0.95 + 70
    body += pxbox(450 - pw_ / 2, 12, pw_, 34, "url(#navy)", ACC, 2.5, 5) + T(450, 35, t, 16, CT, "bold", "middle") + pixmap(HEART, {"#": HOT}, 450 - pw_ / 2 + 14, 24, 3, ' class="hb"') + pixmap(HEART, {"#": HOT}, 450 + pw_ / 2 - 29, 24, 3, ' class="hb"')
    put("footer.svg", svg(900, H, body, bg=not fa))


def build_panels(code):
    global RTL, OUTDIR, _n
    L = LANGS[code]
    RTL = L["rtl"]
    OUTDIR = ASSETS if code == "en" else os.path.join(ASSETS, code)
    _n = [0]
    LCODE[0] = code
    if HERO["mode"] == "banner":
        if code == "en": build_hero_frame(L)      # language-neutral window frame, shared by all three READMEs
        build_title(L)
    else:
        build_hero(L)
    for fn in (build_terminal, build_terminal_road, build_nav, build_cta, build_headers, build_about, build_cards, build_skills, build_exploring, build_activity, build_contact):
        fn(L)


# ------------------------------------------------------------------ READMEs (images only: all visible text lives inside designed panels)
def build_readme(code):
    L = LANGS[code]
    p = "assets/" if code == "en" else f"assets/{code}/"
    gh, u = SITE["github"], SITE["github_user"]
    rd = ' dir="rtl"' if L["rtl"] else ""
    col = ACTIVITY["colors"]

    def img(src, alt, width="100%", href=None):
        t = f'<img src="{src}" width="{width}" align="top" alt="{esc(alt).replace(chr(34), "&quot;")}"/>'
        return f'<a href="{href}">{t}</a>' if href else t

    def anchor(i): return f'<a id="{i}" name="{i}"></a>'
    def row(*cells): return f'<div{rd}>' + "".join(cells) + "</div><br/>"
    def center(*cells): return f'<div align="center"{rd}>' + "".join(cells) + "</div><br/>"

    out = ['<a id="top" name="top"></a>']
    out.append(row(*[f'<a href="{LANGS[c]["file"]}"><img src="assets/lang-{c}-{"on" if c == code else "off"}.svg" width="33.3%" align="top" alt="{LANGS[c]["switch_label"]}"/></a>' for c in LANGS]))
    if HERO["mode"] == "banner":
        out.append('<div align="center"><img src="assets/hero-top.svg" width="600" alt=""/></div>')
        out.append(f'<div align="center"><img src="assets/azza-coding-room.gif" width="600" alt="{L["alt_hero"]}"/></div>')
        out.append('<div align="center"><img src="assets/hero-bottom.svg" width="600" alt=""/></div>')
        out.append(row(img(f"{p}title.svg", f'{SITE["name"]}. {L["tagline"]}. {L["subline"]}. {L["motto"]}')))
    else:
        out.append(row(img(f"{p}hero.svg", f'{L["alt_hero"]} {SITE["name"]}. {L["tagline"]}. {L["subline"]}. {L["motto"]}')))
    out.append(row(img(f"{p}terminal.svg", L["alt_term"])))
    out.append(row(img(f"{p}terminal-road.svg", "Animated road under the terminal: a pixel-art student walks along the road.")))
    out.append(row(*[img(f"{p}cta-{k}.svg", L["cta"][k], "33.3%", h) for k, h in (("projects", "#projects"), ("github", gh), ("contact", "#contact"))]))
    out.append(row(*[img(f"{p}nav-{k}.svg", L["nav"][k], f"{pc}%", h) for (k, _, h), pc in zip(NAV, nav_pcts())]))

    def head(key): return row(anchor(key) + img(f"{p}head-{key}.svg", " — ".join(L["head"][key])))

    out.append(head("about"))
    sheet_alt = ". ".join(f"{a}: {b}" for a, b in L["sheet"])
    out.append(center(img(f"{p}about-sheet.svg", f'{L["sheet_tab"]}. {SITE["name"]}. {sheet_alt}', PWID), img(f"{p}about-me.svg", f'{L["about_tab"]}. {" ".join(L["about"])} {", ".join(L["traits"])}.', PWID)))
    out.append(row(img(f"{p}divider.svg", "")))
    out.append(head("projects"))
    cards = [img(f'{p}card-{pr["n"]}.svg', f'{L["lv"]} {pr["n"]} · {pr["title"]}: {L["projects"][pr["id"]]["desc"]} {pr["tech"]}.', CARD_W + (GUTTER_W if int(pr["n"]) % 2 else 0), f'{gh}/{pr["repo"]}') for pr in PROJECTS]
    out.append(center(cards[0], cards[1]))
    out.append(center(cards[2], cards[3]))
    out.append(center(cards[4], cards[5]))
    out.append(row(img(f"{p}divider.svg", "")))
    out.append(head("skills"))
    items = skill_items()
    out.append(row(img(f"{p}skills-top.svg", L["inventory_title"])))
    for r_ in range((len(items) + SK_COLS - 1) // SK_COLS):
        cells = []
        for c_ in range(SK_COLS):
            i = r_ * SK_COLS + c_
            if i < len(items):
                nm = items[i][0]
                cells.append(img(f"{p}skill-{i:02d}.svg", L["skill_labels"].get(nm, nm), "11.1%", skill_url(items[i][3])))
        out.append(row(*cells))
    out.append(row(img(f"{p}skills-bottom.svg", "")))
    out.append(row(img(f"{p}divider.svg", "")))
    out.append(head("exploring"))
    ex_alt = "; ".join(f"{n} ({s})" for n, s in (L["exploring"][k] for k in EXPLORING))
    out.append(row(img(f"{p}exploring.svg", f'{L["board_title"]}: {ex_alt}. {L["exploring_note"]}')))
    out.append(row(img(f"{p}divider.svg", "")))
    A, AL, AC = ACTIVITY, L["activity"], L["act"]
    out.append(head("activity"))
    if A["snake"]:
        raw = f"https://raw.githubusercontent.com/{u}/{u}/output"
        out.append(row(img(f"{p}act-snake.svg", AC["snake"])))
        out.append(f'<div align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="{raw}/github-contribution-grid-snake-dark.svg"><img src="{raw}/github-contribution-grid-snake.svg" width="100%" alt="{AL["snake_alt"]}"/></picture></div>')
    cards = []
    if A["stats"]:
        cards.append(f'<img src="https://github-readme-stats.vercel.app/api?username={u}&show_icons=true&hide_border=true&bg_color={col["bg"]}&title_color={col["title"]}&text_color={col["text"]}&icon_color={col["icon"]}&ring_color={col["title"]}&locale={code}" width="49.5%" alt="{AL["stats_alt"]}"/>')
    if A["top_langs"]:
        cards.append(f'<img src="https://github-readme-stats.vercel.app/api/top-langs/?username={u}&layout=compact&langs_count={A["langs_count"]}&hide_border=true&bg_color={col["bg"]}&title_color={col["title"]}&text_color={col["text"]}&locale={code}" width="49.5%" alt="{AL["langs_alt"]}"/>')
    if cards:
        out.append(row(img(f"{p}act-stats.svg", AC["stats"])))
        out.append(f'<div align="center">{"".join(cards)}</div>')
    if A["contribution_graph"]:
        out.append(row(img(f"{p}act-graph.svg", AC["graph"])))
        out.append(f'<div align="center"><img src="https://github-readme-activity-graph.vercel.app/graph?username={u}&bg_color={col["bg"]}&color={col["title"]}&line={col["line"]}&point={col["point"]}&area=true&area_color={col["line"]}&hide_border=true" width="100%" alt="{AL["graph_alt"]}"/></div>')
    out.append(row(img(f"{p}act-more.svg", AC["more"], "100%", gh)))
    out.append(row(img(f"{p}divider.svg", "")))
    out.append(head("contact"))
    out.append(row(*[img(f"{p}btn-{n}.svg", f"{n} {lab}", f"{pc}%", href) for (n, lab, _, _, href), pc in zip(contact_items(L), contact_pcts())]))
    out.append(row(img(f"{p}footer.svg", f'{L["thanks"]} {L["footer"]}')))
    with open(os.path.join(ROOT, L["file"]), "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")


# ------------------------------------------------------------------ checks and cleanup
def validate():
    need = ["rtl", "file", "switch_label", "tagline", "subline", "term_role", "term_interests", "term_exploring", "nav", "cta", "head", "sheet_tab", "sheet", "about", "about_tab", "traits",
            "lbl", "projects", "skill_cat", "skill_labels", "inventory_title", "exploring_note", "exploring", "activity", "act", "motto", "lv", "board_title", "thanks", "footer", "alt_hero", "alt_term", "back"]
    errs = []
    if set(LANGS) != {"en", "ar", "tr"}: errs.append(f"LANGS must be exactly en, ar, tr (found {sorted(LANGS)})")
    for code, L in LANGS.items():
        errs += [f"{code}: missing '{k}'" for k in need if k not in L]
        for pr in PROJECTS:
            info = L.get("projects", {}).get(pr["id"])
            if not info: errs.append(f"{code}: no texts for project '{pr['id']}'"); continue
            if not info.get("desc"): errs.append(f"{code}/{pr['id']}: missing 'desc'")
            if pr["id"] not in PROJ_BOX: errs.append(f"no illustration for project '{pr['id']}': add its crop box to PROJ_BOX")
        errs += [f"{code}: exploring text for '{k}' missing" for k in EXPLORING if k not in L.get("exploring", {})]
    if errs: sys.exit("content.py problems:\n  - " + "\n  - ".join(errs))


def clean_stale():
    removed = []
    for base in (ASSETS, os.path.join(ASSETS, "ar"), os.path.join(ASSETS, "tr")):
        if not os.path.isdir(base): continue
        for fn in os.listdir(base):
            path = os.path.abspath(os.path.join(base, fn))
            if fn.endswith(".svg") and path not in WRITTEN:
                os.remove(path); removed.append(os.path.relpath(path, ROOT))
    return removed


if __name__ == "__main__":
    validate()
    os.makedirs(ASSETS, exist_ok=True)
    build_switch_buttons()
    for code in LANGS:
        build_panels(code)
        build_readme(code)
    gone = clean_stale()
    print(f"built {len(LANGS)} languages, {len(WRITTEN)} svg files; removed {len(gone)} stale files")
    for g in gone: print("  removed", g)
    for w in sorted(set(WARNINGS)): print("  warning:", w)
