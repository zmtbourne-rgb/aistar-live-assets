---
name: aistar-live-assets
description: Create and split AISTAR/overseas livestream room image materials from effect images and spreadsheet requirements. Use when the user asks to make, correct, crop, split, or package livestream assets such as 1080x1920 background images, transparent top title stickers, left/right product or activity cards, product/video stickers, bottom live-room stickers, previews, or zip packages, especially for AISTAR digital-human livestream material collection sheets.
---

# AISTAR Live Assets

Use this skill to turn a livestream effect image plus spreadsheet requirements into separate upload-ready PNG assets.

## Core Rules

- Treat the spreadsheet as the material contract. Common outputs are:
  - background image: `1080x1920` PNG, no text/cards/product foreground unless explicitly requested.
  - top title sticker: width `1080`, transparent PNG, title/subtitle text only.
  - left product/card sticker: transparent PNG cropped to the card edge only.
  - right activity/product/video sticker: transparent PNG cropped to the card edge only.
  - bottom sticker: width `1080` PNG, can retain the original bottom card/panel.
  - placement preview: composited check image, not the upload material.
- When a flattened effect image hides the true background behind text/cards, explain that exact recovery is impossible from that PNG alone. Use the original layered/no-text source when available; otherwise use an AI-reconstructed clean background and label it as reconstructed.
- Do not add shadows, extra backgrounds, black canvases, or decorative padding to sticker assets unless the user asks.
- For cards, crop to the card and border only. If a product overlaps the card in the flattened effect image, repair only the small overlap area inside the card.
- For titles, prefer original pixels for large title and value line when possible. Rebuild only the parts that cannot be cleanly isolated without bringing background artifacts.

## Recommended Workflow

1. Inspect the spreadsheet:
   - Use the spreadsheet skill or bundled Python libraries to read sheet names, dimensions, asset names, and row requirements.
   - Summarize only the material requirements relevant to the requested assets.
2. Inspect visual references:
   - Identify layout boxes: background, top title, left card, right card, bottom sticker.
   - Normalize the effect image to `1080x1920` before applying coordinates.
3. Create or choose a clean background:
   - Use a provided no-text background if available.
   - If not available and the user wants the effect-image background, generate/reconstruct a clean background from the effect image style.
4. Split assets:
   - Use `scripts/split_live_assets.py` for the current AISTAR beauty layout.
   - Adjust crop boxes in the script or via CLI arguments if the layout changes.
5. Validate:
   - Check dimensions with `sips -g pixelWidth -g pixelHeight`.
   - View transparent PNGs on a checkerboard background.
   - Open the placement preview and compare against the reference layout.
6. Package:
   - Zip the output folder after validation.
   - Keep the preview and manifest in the folder, but identify them as non-upload reference files.

## Script

Use the bundled script for the light-blue beauty layout:

```bash
python3 .codex/skills/aistar-live-assets/scripts/split_live_assets.py \
  --effect-image /path/to/effect.png \
  --clean-background /path/to/clean-background.png \
  --output /path/to/output-folder \
  --zip
```

Useful options:

- `--left-box x1,y1,x2,y2`
- `--right-box x1,y1,x2,y2`
- `--bottom-y 1278`
- `--title-y 80`

Coordinates are in the normalized `1080x1920` effect-image space.

## Quality Bar

- Transparent title PNG must not show black background or obvious background blocks.
- Product/activity cards must not include surrounding background outside rounded corners.
- Right-side deal card must not have added shadow.
- Background must be crisp and not blurred unless the user asks for blur.
- Preview should match the intended layout, but upload materials should remain separate.
