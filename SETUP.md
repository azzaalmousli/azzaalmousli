# Azza's GitHub profile README (v17)

Nothing here has been pushed anywhere. GitHub rendering has not been verified: the animated hero (GIF embedded in an SVG), the dark-mode snake `<picture>` and the image wrapping are only tested in Chromium.

## Files
- `README.md` (English), `README.tr.md` (Turkish), `README.ar.md` (Arabic, `dir="rtl"`)
- `assets/`, `assets/tr/`, `assets/ar/`: generated SVG images (every visible block is an image, so no JS/CSS is needed)
- `generator/content.py`: all text, links, skills, projects. `generator/build.py`: the Pillow/SVG generator.

## Rebuild
`python3 generator/build.py` (needs Pillow). It rewrites the three READMEs and all assets and removes stale files.

## Layout (v12)
- Hero: animated coding-room GIF with the name and intro drawn over it (no box). Set `HERO = dict(mode="banner")` in content.py for the older framed GIF + title banner.
- Sections in order: Hero, Terminal, Navigation, About, Projects, Skills, Exploring, GitHub Activity, Contact. Each header has its own accent colour and a divider strip separates sections. One-line navigation follows the same order.
- About: Character Sheet and About Me side by side. Journey / Education & Experience and case studies were removed; verified education and internship facts live in the Character Sheet.
- Projects: two cards per row, fixed 416 px each, so they wrap to one column on phones. On a README container wider than ~832 px there are small dark side margins. Each card has an empty strip underneath for a future walking mascot (not added). Cards use fixed 416 px images because GitHub's README column is about 838 px wide; 440 px each wraps to one column.
- Skills: one inventory of 27 clickable logo tiles; edit `SKILLS` in content.py as `(label, icon, color, link)`. `repo:<name>` links to your repository.
- Exploring: Quest Board tiles. Contact: LinkedIn, email, GitHub and back-to-top tiles plus a footer strip.

## Project illustrations
The six illustrations are Azza's ORIGINAL artwork: crops of `generator/mockup.png` (the only source file, so about 140x49 px each). `PROJ_BOX` in build.py holds each crop box; `proj_photo()` lightly denoises and enlarges them 5x (OpenCV if installed, Pillow otherwise). The level chip is redrawn over the one painted into the mockup because the mockup numbered two projects Lv. 03. A higher-resolution original would give a sharper result: replace the crop in build.py.

## Adding a project
Add an entry in `PROJECTS` with `desc` in all three languages and a crop box in `PROJ_BOX`.

## Still needed from you
Internship dates/details (hidden until you confirm), and a review of the Arabic and Turkish wording.

## v15 notes
- Hero: the picture is now the 9 original GIF frames as JPEG (q90) cycled by SMIL, which halves hero.svg (2.7 MB to 1.4 MB). `HERO = dict(encoding="gif")` in content.py embeds the original GIF again; `assets/azza-coding-room.gif` is untouched.
- ONE Byte (`generator/byte.png`, your reference, never redrawn) walks a single route through Featured Projects: left to right along the corridor between rows 1 and 2 (`byte-path-1.svg`), down the vertical gutter between the two cards of row 2 (this gutter is the right-hand strip of `card-03.svg`, or the left-hand strip in Arabic), then along the corridor between rows 2 and 3 (`byte-path-2.svg`), pauses at the end and walks the same route back. Pauses at the corners and ends, speed 38 px/s (`SPEED`), step cycle 1.5 s (`STRIDE`), Byte is 84 px tall (`BYTE_H`).
- The three images carry the same sampled SMIL timeline (no JavaScript); each shows only its part, so the one Byte appears to cross the image boundaries. Walking frames come from moving the legs of the original picture separately (clip paths), not from new drawings. Bubbles (Hi!, Coding..., Exploring!, star, heart, dots) pop up near him in the corridors only, never in the gutter.
- Layout: cards are 380 px wide, odd cards (1, 3, 5) carry a 72 px flat-background gutter on their inner side, so each row is 380 + 72 + 380 = 832 px.
- Removed from v16: the separate waving, thinking and celebrating Byte images.
- Backup of the previous version: `azza-github-profile-v14.zip` (and v16).
