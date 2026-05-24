"""
生成程序图标 resources/icon.ico
使用 Pillow 程序化绘制淡蓝色剪贴板图形
"""
import os
from PIL import Image, ImageDraw

OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "resources")
os.makedirs(OUT_DIR, exist_ok=True)


def draw_icon(size: int) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = size

    # 背景圆角矩形（白色）
    margin = int(s * 0.08)
    r = int(s * 0.18)
    d.rounded_rectangle([margin, margin, s - margin, s - margin],
                        radius=r, fill=(255, 255, 255, 255))

    # 剪贴板主体（淡蓝色）
    bm = int(s * 0.18)
    br = int(s * 0.12)
    d.rounded_rectangle([bm, int(s * 0.22), s - bm, s - bm],
                        radius=br, fill=(74, 158, 230, 255))

    # 顶部夹子（深蓝色）
    cw = int(s * 0.35)
    ch = int(s * 0.12)
    cx = (s - cw) // 2
    cy = int(s * 0.12)
    d.rounded_rectangle([cx, cy, cx + cw, cy + ch],
                        radius=int(ch * 0.5), fill=(26, 115, 200, 255))

    # 三条横线（白色，模拟文字）
    lm = int(s * 0.28)
    lw = s - lm * 2
    lh = max(1, int(s * 0.06))
    gap = int(s * 0.13)
    ly = int(s * 0.42)
    for _ in range(3):
        d.rounded_rectangle([lm, ly, lm + lw, ly + lh],
                            radius=lh // 2, fill=(255, 255, 255, 200))
        ly += gap

    return img


sizes = [16, 32, 48, 64, 128, 256]
frames = [draw_icon(s) for s in sizes]
ico_path = os.path.join(OUT_DIR, "icon.ico")
frames[0].save(ico_path, format="ICO", sizes=[(s, s) for s in sizes],
               append_images=frames[1:])
print(f"Icon saved: {ico_path}")
