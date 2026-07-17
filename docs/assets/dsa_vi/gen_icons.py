#!/usr/bin/env python3
"""
Generate PNG icons + favicon.ico using Pillow ImageDraw.
Pure Python — no Cairo/GTK dependency needed on Windows.

Design: Rounded hexagon frame, Ruyi scepter head + candlestick + rising arrow.
Color scheme: Gold (#F0A030) + Emerald (#10B981) on Dark (#0F172A).
"""

import math
from pathlib import Path

from PIL import Image, ImageDraw

ICON_DIR = Path(__file__).parent
PNG_DIR = ICON_DIR / "png"
SIZES = [16, 32, 48, 64, 128, 180, 256, 512]
ICO_SIZES = [(16,16), (32,32), (48,48), (64,64), (128,128), (256,256)]

# Colors
C_DARK   = (15, 23, 42, 255)
C_GOLD   = (240, 160, 48, 255)
C_GOLD_L = (245, 200, 66, 255)
C_GREEN  = (16, 185, 129, 255)
C_GREEN_L = (52, 211, 153, 255)
C_TRANS  = (0, 0, 0, 0)

PNG_DIR.mkdir(exist_ok=True)


def draw_icon(draw: ImageDraw.ImageDraw, size: int):
    """Draw the Ruyi + Candlestick icon at given canvas size."""
    m = max(2, size // 14)                # margin
    s = size - 2 * m                      # inner size
    r = max(4, size // 5)                 # corner radius
    sw = max(1, size // 36) or 1          # stroke width

    # 1. Rounded-rect frame (dark fill, gold stroke)
    draw.rounded_rectangle(
        [m, m, size - m, size - m],
        radius=r, fill=C_DARK, outline=C_GOLD, width=sw
    )

    # Inner subtle glow ring
    m2 = m + max(2, size // 30)
    draw.rounded_rectangle(
        [m2, m2, size - m2, size - m2],
        radius=max(2, r - 2), fill=None, outline=(*C_GOLD[:3], 60), width=1
    )

    cx, cy = size // 2, size // 2

    # 2. Ruyi head (stylized S-curve / cloud top) — scaled
    # The ruyi head is a symmetric curve above center
    head_w = int(s * 0.36)
    head_h = int(s * 0.18)
    head_top = m + int(s * 0.06)
    head_bot = head_top + head_h
    head_left = cx - head_w // 2
    head_right = cx + head_w // 2
    head_mid_y = head_top + head_h // 2

    # Ruyi as a pair of overlapping ellipses + center arch
    # Left lobe
    lobe_w = head_w // 3
    lobe_h = head_h
    ell_l = [head_left, head_top, head_left + lobe_w, head_bot]
    draw.ellipse(ell_l, fill=C_GOLD)
    # Right lobe
    ell_r = [head_right - lobe_w, head_top, head_right, head_bot]
    draw.ellipse(ell_r, fill=C_GOLD)
    # Center arch (connects the two lobes)
    draw.arc(
        [head_left + lobe_w//2, head_top - head_h//2, head_right - lobe_w//2, head_bot],
        start=0, end=180, fill=C_GOLD, width=max(2, size//32)
    )
    # Small highlight dot in each lobe
    dot_r = max(1, size // 50) or 1
    draw.ellipse(
        [head_left + lobe_w//3, head_top + lobe_h//3,
         head_left + lobe_w//3 + dot_r*2, head_top + lobe_h//3 + dot_r*2],
        fill=C_GOLD_L
    )
    draw.ellipse(
        [head_right - lobe_w//3 - dot_r*2, head_top + lobe_h//3,
         head_right - lobe_w//3, head_top + lobe_h//3 + dot_r*2],
        fill=C_GOLD_L
    )

    # 3. Candlestick body — from below ruyi to ~75% down
    candle_w = max(2, size // 24)
    candle_top = head_bot + max(1, size // 40)
    candle_bot = m + int(s * 0.72)
    draw.rectangle(
        [cx - candle_w, candle_top, cx + candle_w, candle_bot],
        fill=C_GREEN
    )

    # 4. Wick lines
    wick_w = max(1, size // 80) or 1
    # Upper wick (from ruyi to candle top)
    wick_top = head_bot
    draw.line([(cx, wick_top), (cx, candle_top)], fill=C_GOLD, width=wick_w)
    # Lower wick (below candle)
    wick_bot = m + int(s * 0.82)
    draw.line([(cx, candle_bot), (cx, wick_bot)], fill=C_GREEN, width=wick_w)

    # 5. Rising arrow at bottom
    arrow_size = max(3, size // 18)
    arrow_y = wick_bot + max(1, size // 40)
    arrow_tip_y = arrow_y + arrow_size
    draw.line(
        [(cx - arrow_size//2, arrow_y), (cx, arrow_tip_y), (cx + arrow_size//2, arrow_y)],
        fill=C_GREEN, width=max(1, size//40) or 1, joint="curve"
    )

    # 6. Data node dots (AI quant element)
    for (dx, dy, rad, alpha) in [
        (-int(s*0.18), int(s*0.04), max(1, size//40), 200),
        (int(s*0.20), int(s*0.12), max(1, size//45), 150),
        (-int(s*0.16), int(s*0.24), max(1, size//48), 130),
    ]:
        r2 = max(1, rad)
        draw.ellipse([cx+dx-r2, cy+dy-r2, cx+dx+r2, cy+dy+r2],
                     fill=(*C_GOLD_L[:3], alpha))


def main():
    # Generate PNGs
    for size in SIZES:
        img = Image.new("RGBA", (size, size), C_TRANS)
        draw = ImageDraw.Draw(img)
        draw_icon(draw, size)
        png_path = PNG_DIR / f"icon-{size}.png"
        img.save(png_path, "PNG")
        print(f"  Created {png_path} ({size}x{size})")

    # Generate favicon.ico
    png_256 = PNG_DIR / "icon-256.png"
    ico_path = ICON_DIR / "favicon.ico"
    img = Image.open(png_256).convert("RGBA")
    img.save(ico_path, format="ICO", sizes=ICO_SIZES)
    print(f"  Created {ico_path} with sizes {[s[0] for s in ICO_SIZES]}")

    # Verify all sizes
    print("\nVerification:")
    for sz in SIZES:
        p = PNG_DIR / f"icon-{sz}.png"
        if p.exists():
            im = Image.open(p)
            print(f"  icon-{sz}.png: {im.size[0]}x{im.size[1]} mode={im.mode} OK")
        else:
            print(f"  icon-{sz}.png: MISSING!")
    print("\nDone.")


if __name__ == "__main__":
    main()
