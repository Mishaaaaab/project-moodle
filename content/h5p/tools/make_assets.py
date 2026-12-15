"""Image assets for the H5P elements.

* slides_2x1/slideNN.png: the 24 exported slides (1600x900) centred on a 1800x900
  canvas, so Course Presentation (2:1) shows them without stretching.
* dnd_levels_bg.png / dnd_actors_bg.png: Drag and Drop backgrounds with the column
  headings and definitions from slides 6 and 10 (the examples, i.e. the answers,
  are left out on purpose).
"""
import glob
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(os.path.dirname(HERE), "assets")

PURPLE = (74, 26, 64)
TEAL = (17, 138, 139)
MAUVE = (122, 94, 122)
CORAL = (224, 123, 93)
BG = (247, 244, 246)

FONT_DIR = "C:/Windows/Fonts"


def font(name, size):
    for cand in (name, "segoeui.ttf", "arial.ttf"):
        p = os.path.join(FONT_DIR, cand)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def wrap(draw, text, fnt, width):
    words, lines, line = text.split(), [], ""
    for w in words:
        test = (line + " " + w).strip()
        if draw.textlength(test, font=fnt) <= width:
            line = test
        else:
            lines.append(line)
            line = w
    if line:
        lines.append(line)
    return lines


def pad_slides():
    out = os.path.join(ASSETS, "slides_2x1")
    os.makedirs(out, exist_ok=True)
    for p in sorted(glob.glob(os.path.join(ASSETS, "slides", "slide*.png"))):
        im = Image.open(p).convert("RGB")
        canvas = Image.new("RGB", (1800, 900), (255, 255, 255))
        canvas.paste(im, ((1800 - im.width) // 2, (900 - im.height) // 2))
        canvas.save(os.path.join(out, os.path.basename(p)), optimize=True)


def columns_bg(path, size, title, cols, header_top, header_h):
    """cols: list of (x_pct, w_pct, colour, heading, definition)."""
    W, H = size
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    f_head = font("segoeuib.ttf", 17)
    f_def = font("segoeui.ttf", 13)
    f_title = font("segoeuib.ttf", 14)
    d.text((10, H - 22), title, fill=(110, 110, 110), font=f_title)
    for x_pct, w_pct, colour, heading, definition in cols:
        x0, x1 = int(W * x_pct / 100), int(W * (x_pct + w_pct) / 100)
        d.rounded_rectangle([x0, header_top, x1, header_top + header_h], radius=8, fill=colour)
        d.text((x0 + 10, header_top + 6), heading, fill="white", font=f_head)
        y = header_top + 30
        for line in wrap(d, definition, f_def, x1 - x0 - 20):
            d.text((x0 + 10, y), line, fill="white", font=f_def)
            y += 17
        # drop area below the header
        d.rounded_rectangle([x0, header_top + header_h + 4, x1, H - 28], radius=8,
                            outline=colour, width=3, fill=(255, 255, 255))
    im.save(path, optimize=True)


def main():
    pad_slides()
    # Explore: three levels of change (slide 6). Canvas 900x600.
    columns_bg(
        os.path.join(ASSETS, "dnd_levels_bg.png"), (900, 600),
        "Source: Module 3 slide 6 (UKZ, AGILE). Drag each consular service into its level of change.",
        [
            (1.5, 31, PURPLE, "Digitisation", "Converting information from analogue to digital form."),
            (34.5, 31, TEAL, "Digitalisation", "Using digital technology to change a process."),
            (67.5, 31, CORAL, "Digital transformation",
             "Organisation-wide change of services, structures and culture, built around data and users."),
        ],
        header_top=166, header_h=88,
    )
    # Explain: actor map (slide 10). Canvas 900x560.
    columns_bg(
        os.path.join(ASSETS, "dnd_actors_bg.png"), (900, 560),
        "Source: Module 3 slide 10 (UKZ, AGILE). Place each actor or instrument under its governance model.",
        [
            (2, 47, TEAL, "Multistakeholder model",
             "Governments, private sector, civil society and the technical community shape policy together."),
            (51, 47, PURPLE, "Multilateral model",
             "States negotiate and decide, usually inside intergovernmental organisations."),
        ],
        header_top=150, header_h=70,
    )
    print("assets written to", ASSETS)


if __name__ == "__main__":
    main()
