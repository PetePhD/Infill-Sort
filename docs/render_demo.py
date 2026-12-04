"""Regenerate the README animation with Python and Pillow 10.1 or later."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).with_name("infill-sort.gif")
SOURCE = [2, 10, 13, 16, 19, 22, 25, 8, 4, 7, 3]
BASE, GROUP = SOURCE[:7], SOURCE[7:]
PACKET = sorted(GROUP)
ORDERED = BASE + PACKET
FINAL = BASE[:1] + PACKET + BASE[1:]
BG, INK, GRAY, TEAL, LIGHT, LINE = "#FAF8F3", "#192C34", "#607780", "#087D70", "#B4CBC5", "#C6D0CA"


def font(size, bold=False):
    names = ("/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else
             "/System/Library/Fonts/Supplemental/Arial.ttf",
             "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")
    for name in names:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default(size=size)


TITLE, LABEL, SMALL, KEY = font(33, True), font(19), font(16), font(18, True)
frames, delays = [], []


def positions(order):
    return {value: i for i, value in enumerate(order)}


def tween(a, b, t):
    ease = t*t*(3-2*t)
    return {k: a[k] + (b[k]-a[k])*ease for k in a}


def frame(slots, title, detail, duration, *, accepted=GROUP, lift=0, bounds=False):
    im = Image.new("RGB", (900, 360), BG)
    d = ImageDraw.Draw(im)
    d.text((38, 22), title, font=TITLE, fill=INK)
    d.text((38, 70), detail, font=LABEL, fill=INK)
    baseline = 275
    d.line((38,baseline+1,862,baseline+1), fill=LINE, width=2)
    for value in BASE + GROUP:
        x = 70 + slots[value]*76
        y = baseline - (lift if value in GROUP else 0)
        top = y - 5*value - 9
        color = GRAY if value in BASE else TEAL if value in accepted else LIGHT
        d.rounded_rectangle((x-22,top,x+22,y), radius=4, fill=color)
        label = ("•" if value in GROUP else "") + str(value)
        d.text((x,top-5), label, font=KEY, anchor="mb", fill=INK)
        if bounds and value in (2, 10):
            d.line((x-16,baseline+7,x+16,baseline+7), fill=TEAL, width=4)
    d.rectangle((40,316,53,329), fill=GRAY)
    d.text((62,312), "Already filed", font=SMALL, fill=INK)
    d.ellipse((204,316,217,329), fill=TEAL)
    d.text((226,312), "Late arrival", font=SMALL, fill=INK)
    frames.append(im)
    delays.append(duration)


def render():
    initial, ordered, final = map(positions, (SOURCE, ORDERED, FINAL))
    frame(initial, "Find the gap", "The first late record, 8, belongs between 2 and 10.", 1400,
          accepted=[8], bounds=True)
    for n in range(2, len(GROUP)+1):
        frame(initial, "Check the same two neighbors",
              f"{GROUP[n-1]} also fits. The group now holds " + ", ".join(map(str,GROUP[:n])) + ".",
              650, accepted=GROUP[:n], bounds=True)
    for j in range(1, 13):
        frame(tween(initial, ordered, j/12), "Put the arrivals in order",
              "8, 4, 7, 3 become 3, 4, 7, 8.", 65 if j < 12 else 850, bounds=True)
    for j in range(1, 8):
        frame(ordered, "Make room once", "The four arrivals enter the gap as one group.", 55, lift=j*9)
    for j in range(1, 17):
        frame(tween(ordered, final, j/16), "Make room once",
              "The four arrivals enter the gap as one group.", 65, lift=63)
    for j in range(6, -1, -1):
        frame(final, "Make room once", "The four arrivals enter the gap as one group.", 55, lift=j*9)
    frame(final, "Six earlier records moved once",
          "Inserting the four arrivals individually would shift those six records 24 times.", 2600)
    frames[0].save(OUT, save_all=True, append_images=frames[1:], duration=delays,
                   loop=0, optimize=True, disposal=2)


if __name__ == "__main__":
    render()
