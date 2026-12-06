"""Makes assets/road.gif (English), assets/ar/road.gif and assets/tr/road.gif from the road.svg files that build.py writes.

    python generator/build.py            # writes the road.svg files first
    python generator/make_road_gif.py    # all three languages (or: ... en   /   ... ar tr)

Needs: pip install pillow playwright   and once:  python -m playwright install chromium
Works on Windows, macOS and Linux (all paths are relative to this project folder). It never touches byte.png or any other artwork.
"""
import asyncio, io, os, re, sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS = 8
DIRS = {"en": os.path.join(ROOT, "assets"), "ar": os.path.join(ROOT, "assets", "ar"), "tr": os.path.join(ROOT, "assets", "tr")}


async def render(page, svg, dur):
    frames = []
    for k in range(int(dur * FPS)):
        await page.evaluate(f"()=>{{const s=document.querySelector('svg');s.pauseAnimations();s.setCurrentTime({k / FPS})}}")
        frames.append(Image.open(io.BytesIO(await page.screenshot())).convert("RGB"))
    return frames


async def main(langs):
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        for lang in langs:
            src = os.path.join(DIRS[lang], "road.svg")
            if not os.path.exists(src): sys.exit(f"{src} not found: run  python generator/build.py  first")
            svg = open(src, encoding="utf-8").read()
            dur = float(re.search(r'dur="([\d.]+)s"', svg).group(1))
            w, h = (int(v) for v in re.search(r'width="(\d+)" height="(\d+)"', svg).groups())
            page = await browser.new_page(viewport={"width": w, "height": h})
            await page.set_content('<body style="margin:0;background:#231952">' + svg.replace("<svg ", '<svg style="display:block" ', 1) + "</body>")
            await asyncio.sleep(0.5)
            frames = await render(page, svg, dur)
            await page.close()
            pal = frames[len(frames) // 3].quantize(colors=64, method=Image.MEDIANCUT)
            q = [f.quantize(palette=pal, dither=Image.NONE) for f in frames]
            out = os.path.join(DIRS[lang], "road.gif")
            q[0].save(out, save_all=True, append_images=q[1:], duration=int(1000 / FPS), loop=0, optimize=True)
            print(f"{lang}: {len(q)} frames, {os.path.getsize(out) / 1e6:.2f} MB -> {os.path.relpath(out, ROOT)}")
        await browser.close()


if __name__ == "__main__":
    langs = [a for a in sys.argv[1:] if a in DIRS] or list(DIRS)
    asyncio.run(main(langs))
