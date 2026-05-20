#!/usr/bin/env python3
from __future__ import annotations

import argparse
import shutil
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont


FONT_BOLD = "/System/Library/Fonts/SFNS.ttf"


def parse_box(value: str) -> tuple[int, int, int, int]:
    parts = [int(p.strip()) for p in value.split(",")]
    if len(parts) != 4:
        raise argparse.ArgumentTypeError("box must be x1,y1,x2,y2")
    return tuple(parts)  # type: ignore[return-value]


def font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_BOLD, size=size)


def rounded_mask(size: tuple[int, int], radius: int) -> Image.Image:
    mask = Image.new("L", size, 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius=radius, fill=255)
    return mask


def crop_rounded(src: Image.Image, box: tuple[int, int, int, int], radius: int) -> Image.Image:
    crop = src.crop(box).convert("RGBA")
    crop.putalpha(rounded_mask(crop.size, radius))
    return crop


def linear_gradient(size: tuple[int, int], top: tuple[int, int, int], bottom: tuple[int, int, int]) -> Image.Image:
    w, h = size
    img = Image.new("RGB", size)
    px = img.load()
    for y in range(h):
        t = y / max(h - 1, 1)
        color = tuple(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3))
        for x in range(w):
            px[x, y] = color
    return img.convert("RGBA")


def draw_centered_text(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int],
    text: str,
    fnt: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int, int],
    stroke_width: int = 0,
    stroke_fill: tuple[int, int, int, int] | None = None,
) -> None:
    x, y = xy
    box = draw.textbbox((0, 0), text, font=fnt, stroke_width=stroke_width)
    draw.text(
        (x - (box[2] - box[0]) / 2, y),
        text,
        font=fnt,
        fill=fill,
        stroke_width=stroke_width,
        stroke_fill=stroke_fill,
    )


def make_background(full: Image.Image, clean_background: Path | None) -> Image.Image:
    if clean_background and clean_background.exists():
        return Image.open(clean_background).convert("RGBA").resize((1080, 1920), Image.Resampling.LANCZOS)

    base = full.convert("RGB")
    mask = Image.new("L", base.size, 0)
    draw = ImageDraw.Draw(mask)
    for box in [
        (0, 0, 260, 110),
        (110, 125, 1015, 455),
        (45, 465, 365, 970),
        (715, 455, 1060, 1120),
        (20, 610, 920, 1285),
        (0, 1268, 1080, 1920),
    ]:
        draw.rounded_rectangle(box, radius=26, fill=255)

    mask = mask.filter(ImageFilter.MaxFilter(15))
    arr = np.asarray(base, dtype=np.float32)
    m = np.asarray(mask, dtype=bool)
    h, w, _ = arr.shape
    filled = arr.copy()
    xs = np.arange(w)
    for y in range(h):
        known = ~m[y]
        if known.sum() >= 2:
            for c in range(3):
                filled[y, m[y], c] = np.interp(xs[m[y]], xs[known], arr[y, known, c])
    for y in range(h):
        if (~m[y]).sum() < 2:
            filled[y, :, :] = filled[min(max(y - 80, 1080), 1260), :, :]

    repaired = Image.fromarray(np.clip(filled, 0, 255).astype(np.uint8), "RGB").filter(ImageFilter.GaussianBlur(1.2))
    feather = mask.filter(ImageFilter.GaussianBlur(7))
    out = Image.composite(repaired, base, feather).convert("RGBA")
    return ImageEnhance.Sharpness(out).enhance(1.2)


def make_title_sticker(full: Image.Image, title_y: int) -> Image.Image:
    crop = full.crop((0, title_y, 1080, title_y + 430)).convert("RGBA")
    rgb = np.asarray(crop.convert("RGB"))
    r = rgb[:, :, 0].astype(int)
    g = rgb[:, :, 1].astype(int)
    b = rgb[:, :, 2].astype(int)
    out = Image.new("RGBA", crop.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(out, "RGBA")

    x1, y1, x2, y2 = (90, 50, 1000, 205)
    title_seed = (
        (r[y1:y2, x1:x2] < 120)
        & (g[y1:y2, x1:x2] < 190)
        & (b[y1:y2, x1:x2] > 140)
        & ((b[y1:y2, x1:x2] - r[y1:y2, x1:x2]) > 55)
        & ((b[y1:y2, x1:x2] - g[y1:y2, x1:x2]) > 15)
    )
    title_mask = Image.new("L", crop.size, 0)
    title_mask.paste(Image.fromarray((title_seed.astype("uint8") * 255), "L").filter(ImageFilter.MaxFilter(3)), (x1, y1))
    ImageDraw.Draw(title_mask).rectangle((860, 0, 940, 85), fill=0)
    outline = title_mask.filter(ImageFilter.MaxFilter(7))
    out.alpha_composite(Image.composite(Image.new("RGBA", crop.size, (255, 255, 255, 230)), Image.new("RGBA", crop.size, (0, 0, 0, 0)), outline))
    out.paste(crop, (0, 0), title_mask)

    pill = (238, 195, 866, 269)
    pill_fill = linear_gradient((pill[2] - pill[0], pill[3] - pill[1]), (77, 164, 222), (46, 145, 215))
    out.paste(pill_fill, (pill[0], pill[1]), rounded_mask(pill_fill.size, 36))
    draw.rounded_rectangle(pill, radius=36, outline=(255, 255, 255, 230), width=3)
    draw_centered_text(draw, (540, 211), "HYDRATING GLOW SET", font(43), (255, 255, 255, 255))
    for sx, sy, color in [(276, 232, (255, 255, 255, 255)), (830, 232, (255, 255, 255, 255)), (222, 310, (62, 154, 220, 245)), (898, 310, (62, 154, 220, 245))]:
        draw.polygon(
            [(sx, sy - 14), (sx + 5, sy - 5), (sx + 15, sy), (sx + 5, sy + 5), (sx, sy + 14), (sx - 5, sy + 5), (sx - 15, sy), (sx - 5, sy - 5)],
            fill=color,
        )

    detail_mask = Image.new("L", crop.size, 0)
    selected = (r[286:360, 170:930] < 125) & (g[286:360, 170:930] < 145) & (b[286:360, 170:930] < 180)
    detail_mask.paste(Image.fromarray((selected.astype("uint8") * 255), "L").filter(ImageFilter.MaxFilter(3)), (170, 286))
    out.paste(crop, (0, 0), detail_mask.filter(ImageFilter.GaussianBlur(0.25)))
    return out


def make_activity_card(full: Image.Image, box: tuple[int, int, int, int]) -> Image.Image:
    crop = full.crop(box).convert("RGBA")
    arr = np.asarray(crop).copy()
    h, w, _ = arr.shape
    fill_width = min(22, w - 1)
    for y in range(min(340, h), h):
        arr[y, 0:fill_width, :] = arr[y, fill_width, :]
    out = Image.fromarray(arr, "RGBA")
    out.putalpha(rounded_mask(out.size, 36))
    ImageDraw.Draw(out, "RGBA").rounded_rectangle((1, 1, out.size[0] - 2, out.size[1] - 2), radius=35, outline=(118, 191, 232, 220), width=2)
    return out


def write_manifest(out_dir: Path, names: dict[str, str]) -> None:
    manifest = f"""AISTAR livestream assets

{names['background']}
- Clean 1080x1920 background.

{names['title']}
- Transparent top title sticker.

{names['left']}
- Left product/info card, transparent outside card.

{names['right']}
- Right activity/product card, transparent outside card, no added shadow.

{names['bottom']}
- Bottom live-room sticker.

{names['preview']}
- Placement preview only; not an upload material.
"""
    (out_dir / "asset_manifest.txt").write_text(manifest, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Split AISTAR livestream effect image into upload-ready assets.")
    parser.add_argument("--effect-image", required=True, type=Path)
    parser.add_argument("--clean-background", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--title-y", type=int, default=80)
    parser.add_argument("--left-box", type=parse_box, default=(62, 480, 336, 963))
    parser.add_argument("--right-box", type=parse_box, default=(746, 489, 1033, 1072))
    parser.add_argument("--bottom-y", type=int, default=1278)
    parser.add_argument("--zip", action="store_true")
    args = parser.parse_args()

    args.output.mkdir(parents=True, exist_ok=True)
    for old in args.output.glob("*"):
        if old.is_file():
            old.unlink()

    full = Image.open(args.effect_image).convert("RGBA").resize((1080, 1920), Image.Resampling.LANCZOS)
    background = make_background(full, args.clean_background)
    title = make_title_sticker(full, args.title_y)
    left = crop_rounded(full, args.left_box, 28)
    right = make_activity_card(full, args.right_box)
    bottom = full.crop((0, args.bottom_y, 1080, 1920)).convert("RGBA")

    names = {
        "background": "01_background_clean_1080x1920.png",
        "title": "02_top_title_sticker_transparent_1080x430.png",
        "left": f"03_left_product_sticker_card_{left.size[0]}x{left.size[1]}.png",
        "right": f"04_right_activity_sticker_card_{right.size[0]}x{right.size[1]}.png",
        "bottom": f"05_bottom_sticker_1080x{bottom.size[1]}.png",
        "preview": "99_placement_preview_1080x1920.png",
    }

    background.save(args.output / names["background"])
    title.save(args.output / names["title"])
    left.save(args.output / names["left"])
    right.save(args.output / names["right"])
    bottom.save(args.output / names["bottom"])

    preview = background.copy()
    preview.alpha_composite(title, (0, args.title_y))
    preview.alpha_composite(left, (args.left_box[0], args.left_box[1]))
    preview.alpha_composite(right, (args.right_box[0], args.right_box[1]))
    preview.alpha_composite(bottom, (0, args.bottom_y))
    preview.save(args.output / names["preview"])
    write_manifest(args.output, names)

    if args.zip:
        shutil.make_archive(str(args.output), "zip", args.output.parent, args.output.name)


if __name__ == "__main__":
    main()
