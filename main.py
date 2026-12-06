#!/usr/bin/env python3
"""Render a phone lock screen that tells a joke in notifications.

A single 768x1024 PNG that reads as a genuine, unstaged phone screen:
it is 23:47, the battery is at 3%, and the notification stack tells the
whole story in one glance — a text meant for someone else reached Mum,
the sender is back-pedalling, and a job interview starts in 12 minutes.

Everything is drawn fresh here with Pillow and the DejaVu fonts shipped
on the machine. Nothing is fetched at run time; the program is
deterministic and draws the same bytes on every run.
"""

import os

from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 768, 1024
FONT_DIR = "/usr/share/fonts/truetype/dejavu"

GREEN = (52, 199, 89)
RED = (255, 59, 48)
WHITE = (255, 255, 255)


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


SANS = lambda s: font("DejaVuSans.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)


def wrap(draw, text, fnt, width):
    """Greedy word wrap returning lines that fit `width` px."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def wallpaper():
    """Dusk gradient with soft blurred bokeh circles, like a photo."""
    img = Image.new("RGB", (W, H))
    top = (46, 38, 92)
    bottom = (104, 52, 104)
    px = img.load()
    for y in range(H):
        t = y / (H - 1)
        r = int(top[0] + (bottom[0] - top[0]) * t)
        g = int(top[1] + (bottom[1] - top[1]) * t)
        b = int(top[2] + (bottom[2] - top[2]) * t)
        for x in range(W):
            px[x, y] = (r, g, b)
    glow = Image.new("RGB", (W, H), (0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for (cx, cy, rad, col) in [
        (120, 210, 150, (255, 170, 120)),
        (640, 320, 120, (150, 120, 255)),
        (560, 820, 170, (255, 110, 150)),
        (150, 700, 110, (120, 90, 220)),
    ]:
        gd.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=col)
    glow = glow.filter(ImageFilter.GaussianBlur(70))
    return Image.blend(img, Image.blend(img, glow, 0.55), 0.5)


def rounded(draw, box, radius, **kw):
    draw.rounded_rectangle(box, radius=radius, **kw)


def status_bar(draw):
    """Time left, signal / wifi / battery right, battery at 3%."""
    draw.text((30, 12), "23:47", font=SANS_B(24), fill=WHITE)
    # cellular bars
    bx = 560
    for i, h in enumerate((7, 11, 15, 19)):
        draw.rectangle([bx + i * 9, 34 - h, bx + i * 9 + 6, 34], fill=WHITE)
    # wifi: three arcs
    wx, wy = 620, 26
    for r in (16, 11, 6):
        draw.arc([wx - r, wy - r, wx + r, wy + r], start=310, end=410,
                 fill=WHITE, width=3)
    draw.ellipse([wx - 2, wy - 2, wx + 2, wy + 2], fill=WHITE)
    # battery percent + icon, red at 3%
    draw.text((648, 12), "3%", font=SANS_B(22), fill=(255, 90, 80))
    draw.rounded_rectangle([700, 14, 734, 30], radius=4, outline=WHITE, width=2)
    draw.rectangle([703, 17, 705, 27], fill=(255, 59, 48))
    draw.rectangle([736, 19, 739, 25], fill=WHITE)


def padlock(draw):
    cx, cy = W // 2, 66
    draw.arc([cx - 13, cy - 20, cx + 13, cy + 6], start=180, end=360,
             fill=WHITE, width=4)
    draw.rounded_rectangle([cx - 15, cy - 4, cx + 15, cy + 20],
                           radius=5, fill=WHITE)


def messages_icon(draw, x, y):
    rounded(draw, [x, y, x + 46, y + 46], 12, fill=GREEN)
    draw.ellipse([x + 8, y + 10, x + 38, y + 32], fill=WHITE)
    draw.polygon([(x + 14, y + 30), (x + 12, y + 40), (x + 22, y + 30)],
                 fill=WHITE)


def battery_icon(draw, x, y):
    rounded(draw, [x, y, x + 46, y + 46], 12, fill=RED)
    draw.rounded_rectangle([x + 9, y + 16, x + 33, y + 30], radius=3,
                           outline=WHITE, width=3)
    draw.rectangle([x + 12, y + 19, x + 15, y + 27], fill=WHITE)
    draw.rectangle([x + 35, y + 20, x + 38, y + 26], fill=WHITE)


def calendar_icon(draw, x, y):
    rounded(draw, [x, y, x + 46, y + 46], 12, fill=WHITE)
    draw.text((x + 13, y + 2), "TUE", font=SANS_B(11), fill=RED)
    draw.text((x + 14, y + 14), "6", font=SANS_B(26), fill=(30, 30, 30))


ICON_DRAW = {
    "messages": messages_icon,
    "battery": battery_icon,
    "calendar": calendar_icon,
}

# (icon, app label, time, title, body) — the joke, in arrival order.
CARDS = [
    ("messages", "MESSAGES", "now", "Mum",
     "Sweetie, who is Big Dave and why has he just texted me "
     "'thanks for last night'?"),
    ("messages", "MESSAGES", "1m ago", "Big Dave",
     "wrong number sorry"),
    ("battery", "BATTERY", "2m ago", "Battery Low",
     "3% remaining"),
    ("calendar", "CALENDAR", "5m ago", "Job interview",
     "Starts in 12 minutes"),
]


def notification(draw, base, y, icon, app, when, title, body):
    """One frosted notification card; returns its bottom edge."""
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    od.rounded_rectangle([16, y, W - 16, y + 118], radius=30,
                         fill=(255, 255, 255, 46))
    base.alpha_composite(overlay)
    d = ImageDraw.Draw(base)
    ICON_DRAW[icon](d, 34, y + 16)
    d.text((94, y + 14), app, font=SANS(17), fill=(255, 255, 255, 200))
    tw = d.textlength(when, font=SANS(17))
    d.text((W - 34 - tw, y + 14), when, font=SANS(17),
           fill=(255, 255, 255, 200))
    d.text((94, y + 38), title, font=SANS_B(22), fill=WHITE)
    lines = wrap(d, body, SANS(21), W - 34 - 94 - 18)
    ly = y + 68
    for line in lines[:2]:
        d.text((94, ly), line, font=SANS(21), fill=WHITE)
        ly += 27
    return y + 118


def home_indicator(draw):
    draw.rounded_rectangle([W // 2 - 67, H - 22, W // 2 + 67, H - 17],
                           radius=3, fill=(255, 255, 255, 220))


def lock_buttons(base):
    """Flashlight left, camera right — the lock screen's bottom pair.

    Drawn on an overlay and composited, so the translucent circles stay
    translucent (drawing RGBA ink straight onto the base would turn
    solid white when the image is flattened to RGB)."""
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    for cx in (70, W - 70):
        draw.ellipse([cx - 25, 920, cx + 25, 970], fill=(255, 255, 255, 46))
    # flashlight: handle + head
    draw.rectangle([62, 950, 78, 962], fill=WHITE)
    draw.polygon([(58, 950), (82, 950), (76, 934), (64, 934)], fill=WHITE)
    for dx in (-14, 0, 14):
        draw.line([70 + dx, 926, 70 + dx, 920], fill=WHITE, width=2)
    # camera: body + lens
    draw.rounded_rectangle([W - 70 - 16, 936, W - 70 + 16, 960],
                           radius=5, fill=WHITE)
    draw.ellipse([W - 70 - 7, 941, W - 70 + 7, 955], fill=(90, 70, 110))
    draw.rectangle([W - 70 - 6, 932, W - 70 + 6, 937], fill=WHITE)
    base.alpha_composite(overlay)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    img = wallpaper().convert("RGBA")
    draw = ImageDraw.Draw(img)
    status_bar(draw)
    padlock(draw)
    date_f = SANS(22)
    date = "Tuesday, 6 December"
    draw.text(((W - draw.textlength(date, font=date_f)) / 2, 96), date,
              font=date_f, fill=(255, 255, 255, 230))
    clock_f = SANS(104)
    clock = "23:47"
    draw.text(((W - draw.textlength(clock, font=clock_f)) / 2, 118), clock,
              font=clock_f, fill=WHITE)
    y = 268
    for card in CARDS:
        y = notification(draw, img, y, *card) + 12
    lock_buttons(img)
    home_indicator(ImageDraw.Draw(img))
    path = os.path.join(out_dir, "entry.png")
    img.convert("RGB").save(path, "PNG")
    os.chmod(path, 0o644)
    size = os.path.getsize(path)
    print(f"wrote {path} ({img.size[0]}x{img.size[1]}, {size} bytes)")
    assert size <= 1_048_576, "over the 1 MiB gate"
    assert img.size[0] <= 1024 and img.size[1] <= 1024, "over the size gate"


if __name__ == "__main__":
    main()
