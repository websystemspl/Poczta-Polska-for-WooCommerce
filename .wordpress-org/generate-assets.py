"""Generates the WordPress.org directory assets (icon + banner) without any third-party logo.

Usage: python3 .wordpress-org/generate-assets.py .wordpress-org
"""
import math, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = sys.argv[1]
TOP, BOT = (214, 32, 46), (150, 14, 30)
BOLD = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"


def gradient(w, h):
    img = Image.new("RGB", (w, h))
    px = img.load()
    for y in range(h):
        for x in range(w):
            t = (0.65 * y / h + 0.35 * x / w)
            px[x, y] = tuple(int(TOP[i] + (BOT[i] - TOP[i]) * t) for i in range(3))
    return img


def box(draw, cx, cy, s):
    """Isometric parcel centred at (cx, cy), s = half width."""
    h = s * 0.58          # iso depth of top face
    d = s * 0.95          # box height
    top = [(cx, cy - h - d * 0.5), (cx + s, cy - d * 0.5), (cx, cy + h - d * 0.5), (cx - s, cy - d * 0.5)]
    left = [top[3], top[2], (top[2][0], top[2][1] + d), (top[3][0], top[3][1] + d)]
    right = [top[2], top[1], (top[1][0], top[1][1] + d), (top[2][0], top[2][1] + d)]
    draw.polygon(left, fill=(244, 236, 226))
    draw.polygon(right, fill=(222, 208, 192))
    draw.polygon(top, fill=(255, 251, 246))
    # tape across the top and down the left face
    tw = s * 0.16
    a, b = top[0], top[2]
    m1 = ((top[3][0] + top[0][0]) / 2, (top[3][1] + top[0][1]) / 2)
    m2 = ((top[1][0] + top[2][0]) / 2, (top[1][1] + top[2][1]) / 2)
    ux, uy = (top[3][0] - top[0][0]) / s, (top[3][1] - top[0][1]) / s
    tw = s * 0.30
    tape = [(m1[0] - ux * tw / 2, m1[1] - uy * tw / 2), (m1[0] + ux * tw / 2, m1[1] + uy * tw / 2),
            (m2[0] + ux * tw / 2, m2[1] + uy * tw / 2), (m2[0] - ux * tw / 2, m2[1] - uy * tw / 2)]
    draw.polygon(tape, fill=(205, 186, 164))
    draw.polygon([tape[3], tape[2], (tape[2][0], tape[2][1] + d), (tape[3][0], tape[3][1] + d)], fill=(196, 176, 154))
    # shipping label on the left face
    lx0, ly0 = top[3][0] + s * 0.25, top[3][1] + s * 0.25 * (top[2][1] - top[3][1]) / s + d * 0.30
    lw, lh = s * 0.50, d * 0.42
    k = (top[2][1] - top[3][1]) / s
    lab = [(lx0, ly0), (lx0 + lw, ly0 + k * lw), (lx0 + lw, ly0 + k * lw + lh), (lx0, ly0 + lh)]
    draw.polygon(lab, fill=(255, 255, 255))
    for i in range(3):
        yy = ly0 + lh * (0.25 + 0.22 * i)
        ln = lw * (0.75 if i < 2 else 0.45)
        draw.line([(lx0 + lw * 0.12, yy), (lx0 + lw * 0.12 + ln, yy + k * ln)], fill=TOP, width=max(2, int(s * 0.035)))


def shadow(img, cx, cy, rx, ry):
    sh = Image.new("L", img.size, 0)
    ImageDraw.Draw(sh).ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=90)
    sh = sh.filter(ImageFilter.GaussianBlur(rx * 0.18))
    img.paste((90, 6, 16), mask=sh)


def icon(size):
    S = size * 4
    img = gradient(S, S)
    shadow(img, S * 0.5, S * 0.80, S * 0.34, S * 0.07)
    box(ImageDraw.Draw(img), S * 0.5, S * 0.52, S * 0.33)
    return img.resize((size, size), Image.LANCZOS)


def banner(w, h):
    S = 2
    W, H = w * S, h * S
    img = gradient(W, H)
    d = ImageDraw.Draw(img)
    # soft decorative circles
    deco = Image.new("L", (W, H), 0)
    dd = ImageDraw.Draw(deco)
    dd.ellipse([W * 0.62, -H * 0.5, W * 1.25, H * 1.4], fill=28)
    dd.ellipse([W * 0.78, H * 0.35, W * 1.1, H * 1.3], fill=22)
    img.paste((255, 255, 255), mask=deco)
    shadow(img, W * 0.80, H * 0.83, H * 0.36, H * 0.07)
    box(d, W * 0.80, H * 0.56, H * 0.34)
    pad = W * 0.06
    f1 = ImageFont.truetype(BOLD, int(H * 0.15))
    f2 = ImageFont.truetype(REG, int(H * 0.075))
    d.text((pad, H * 0.30), "Poczta Polska", font=f1, fill="white")
    d.text((pad, H * 0.48), "for WooCommerce", font=f1, fill="white")
    d.text((pad, H * 0.72), "Shipping, labels and pickup points", font=f2, fill=(255, 225, 228))
    return img.resize((w, h), Image.LANCZOS)


icon(128).save(f"{OUT}/icon-128x128.png", optimize=True)
icon(256).save(f"{OUT}/icon-256x256.png", optimize=True)
banner(772, 250).save(f"{OUT}/banner-772x250.png", optimize=True)
banner(1544, 500).save(f"{OUT}/banner-1544x500.png", optimize=True)
print("ok")
