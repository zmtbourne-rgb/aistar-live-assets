# AISTAR Live Assets

Codex skill for splitting AISTAR livestream room effect images into table-ready upload assets.

It is designed for workflows where a spreadsheet defines required materials such as a clean `1080x1920` background, transparent title sticker, left/right product or activity cards, and bottom live-room stickers.

## What It Produces

- Clean background image: `1080x1920` PNG
- Transparent top title sticker: width `1080`
- Left product/info card sticker: cropped to card edge
- Right activity/product card sticker: cropped to card edge
- Bottom live-room sticker: width `1080`
- Placement preview for checking layout
- Asset manifest and optional zip package

## Structure

```text
aistar-live-assets/
├── SKILL.md
├── README.md
├── agents/
│   └── openai.yaml
└── scripts/
    └── split_live_assets.py
```

## Install

Place this folder under a Codex skills directory, for example:

```bash
~/.codex/skills/aistar-live-assets
```

or inside a workspace:

```bash
.codex/skills/aistar-live-assets
```

## Script Usage

```bash
python3 scripts/split_live_assets.py \
  --effect-image /path/to/effect.png \
  --clean-background /path/to/clean-background.png \
  --output /path/to/output-folder \
  --zip
```

Useful layout options:

```bash
--title-y 80
--left-box 62,480,336,963
--right-box 746,489,1033,1072
--bottom-y 1278
```

Coordinates are based on a normalized `1080x1920` effect image.

## Notes

- If the effect image is flattened, pixels hidden behind text/cards cannot be recovered exactly.
- Use a layered source or clean no-text background whenever available.
- Stickers should stay transparent outside their content and should not include extra shadows, black backgrounds, or padding unless specifically requested.
