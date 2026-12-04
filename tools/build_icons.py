#!/usr/bin/env python3
"""Draw the launcher icon in each of the five themes (needs Pillow).

    python3 tools/build_icons.py

Writes, for every theme id:
  app/res/mipmap-*/ic_fg_<id>.png             adaptive-icon foreground (108 dp canvas)
  app/res/mipmap-*/ic_launcher_<id>.png       round legacy icon (48 dp) for Android 7 and older
  app/res/mipmap-anydpi-v26/ic_launcher_<id>.xml
  app/res/values/icons.xml                    the background colour of each adaptive icon
The classic-cream set is also written as ic_fg / ic_launcher (the app's default icon).
The colours are copied from Theme.java; keep them in step.
"""
import os
from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "app", "res")

# id: bg, body top, body edge, frame, lcd, digit, num(face, side), fn(face, side), acc(face, side)
THEMES = {
    "cream":    ("#F5F2ED", "#FAF8F4", "#C9C5BF", "#5D666E", "#B2B8AF", "#2B2F2A", ("#8E9296", "#63676B"), ("#FFFFFF", "#D5D2CD"), ("#F8C700", "#C79C00")),
    "obsidian": ("#1E1F22", "#2C2E32", "#141518", "#0F1113", "#8F978C", "#1D201C", ("#4B4E53", "#2A2C30"), ("#6C7076", "#45484D"), ("#FFA51F", "#B86A00")),
    "mint":     ("#EEF4F0", "#F7FBF8", "#C2D1C9", "#4E6660", "#B2BBB2", "#2A302B", ("#7AA395", "#4E7568"), ("#FFFFFF", "#CFDCD5"), ("#FF8A70", "#C95A42")),
    "sakura":   ("#F8EEF0", "#FDF7F8", "#D8C3C9", "#6E5A61", "#B8B6AE", "#2E2B29", ("#C48797", "#96606D"), ("#FFFFFF", "#E2D0D5"), ("#F7D152", "#C49B22")),
    "sky":      ("#EEF2F7", "#F8FAFC", "#C3CCD8", "#56657A", "#B0B8B3", "#2A2F2D", ("#778FAD", "#4F6580"), ("#FFFFFF", "#D0D8E2"), ("#FFC633", "#C79413")),
}
DENSITIES = {"mdpi": 1, "hdpi": 1.5, "xhdpi": 2, "xxhdpi": 3, "xxxhdpi": 4}
SS = 8   # supersampling


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def foreground(t, px):
    """108-unit adaptive foreground at px pixels square."""
    bg, body, edge, frame, lcd, digit, num, fn, acc = t
    S = px * SS
    u = S / 108
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    R = lambda x0, y0, x1, y1, r, c: d.rounded_rectangle([x0 * u, y0 * u, x1 * u, y1 * u], radius=r * u, fill=rgb(c))
    # body with its thickness
    R(34, 26, 74, 85.5, 4.2, edge)
    R(34, 24.5, 74, 84.2, 4.2, body)
    # display
    R(38, 28.8, 70, 41.2, 1.6, frame)
    R(39, 29.8, 69, 40.2, 1.0, lcd)
    # "0." as seven-segment strokes
    dc = rgb(digit)
    x0, y0, w, h, s = 61.2, 32.0, 3.6, 6.2, 0.95
    for (a, b, c2, e) in ((x0, y0, x0 + w, y0 + s), (x0, y0 + h - s, x0 + w, y0 + h), (x0, y0, x0 + s, y0 + h), (x0 + w - s, y0, x0 + w, y0 + h)):
        d.rectangle([a * u, b * u, c2 * u, e * u], fill=dc)
    d.rectangle([(x0 + w + .7) * u, (y0 + h - 1.1) * u, (x0 + w + 1.8) * u, (y0 + h) * u], fill=dc)
    # keys: 4 columns × 4 rows; top row function keys, right column function keys, two accent keys
    kw, kh, gx, gy, left, top = 6.6, 6.4, 1.87, 2.6, 38.0, 45.0
    for row in range(5):
        for col in range(4):
            if row == 4:
                continue
            if row == 0 or col == 3:
                face, side = fn
            elif col == 0 and row >= 2:
                face, side = acc
            else:
                face, side = num
            x = left + col * (kw + gx)
            y = top + row * (kh + gy + 1.0)
            R(x, y + .9, x + kw, y + kh + .9, 1.3, side)
            R(x, y, x + kw, y + kh, 1.3, face)
    return im.resize((px, px), Image.LANCZOS)


def legacy(t, px):
    """round 48 dp icon: the theme's background disc with the calculator on it"""
    S = px * SS
    disc = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(disc).ellipse([0, 0, S - 1, S - 1], fill=rgb(t[0]))
    fg = foreground(t, int(px * 108 / 72)).resize((int(S * 108 / 72), int(S * 108 / 72)), Image.LANCZOS)
    off = (S - fg.width) // 2
    disc.alpha_composite(fg, (off, off))
    return disc.resize((px, px), Image.LANCZOS)


def main():
    colours = []
    for tid, t in THEMES.items():
        names = [tid] + (["default"] if tid == "cream" else [])
        for dens, k in DENSITIES.items():
            folder = os.path.join(ROOT, "mipmap-" + dens)
            os.makedirs(folder, exist_ok=True)
            fg, lg = foreground(t, int(108 * k)), legacy(t, int(48 * k))
            for n in names:
                suffix = "" if n == "default" else "_" + n
                fg.save(os.path.join(folder, "ic_fg%s.png" % suffix), optimize=True)
                lg.save(os.path.join(folder, "ic_launcher%s.png" % suffix), optimize=True)
        any26 = os.path.join(ROOT, "mipmap-anydpi-v26")
        os.makedirs(any26, exist_ok=True)
        for n in names:
            suffix = "" if n == "default" else "_" + n
            with open(os.path.join(any26, "ic_launcher%s.xml" % suffix), "w") as f:
                f.write('<?xml version="1.0" encoding="utf-8"?>\n'
                        '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
                        '    <background android:drawable="@color/ic_bg_%s"/>\n'
                        '    <foreground android:drawable="@mipmap/ic_fg%s"/>\n'
                        '</adaptive-icon>\n' % (tid, suffix))
        colours.append('    <color name="ic_bg_%s">%s</color>' % (tid, t[0]))
    with open(os.path.join(ROOT, "values", "icons.xml"), "w") as f:
        f.write('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n' + "\n".join(colours) + "\n</resources>\n")
    print("icons written for", ", ".join(THEMES))


if __name__ == "__main__":
    main()
