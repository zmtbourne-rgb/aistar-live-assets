# AISTAR 直播间素材拆分 Skill

这是一个用于 Codex 的 skill，可以把 AISTAR 直播间效果图拆分成符合表格要求的上传素材。

适合这类场景：表格里规定了直播间素材类型和尺寸，例如 `1080x1920` 背景图、透明标题贴片、左右产品/活动卡片、底部直播间贴片等，需要根据效果图拆分并打包。

## 可以产出什么

- 干净背景图：`1080x1920` PNG
- 顶部标题透明贴片：宽度 `1080`
- 左侧产品/信息卡片贴片：只保留卡片和卡片边框
- 右侧活动/产品卡片贴片：只保留卡片和卡片边框
- 底部直播间贴片：宽度 `1080`
- 排版预览图：用于检查整体位置，不作为上传素材
- 素材清单和可选 zip 压缩包

## 目录结构

```text
aistar-live-assets/
├── SKILL.md
├── README.md
├── agents/
│   └── openai.yaml
└── scripts/
    └── split_live_assets.py
```

## 安装方式

把整个文件夹放到 Codex 的 skills 目录下，例如：

```bash
~/.codex/skills/aistar-live-assets
```

也可以放到某个项目的工作区内：

```bash
.codex/skills/aistar-live-assets
```

## 脚本用法

```bash
python3 scripts/split_live_assets.py \
  --effect-image /path/to/effect.png \
  --clean-background /path/to/clean-background.png \
  --output /path/to/output-folder \
  --zip
```

常用布局参数：

```bash
--title-y 80
--left-box 62,480,336,963
--right-box 746,489,1033,1072
--bottom-y 1278
```

坐标基于标准化后的 `1080x1920` 效果图。

## 注意事项

- 如果效果图是已经合成好的扁平 PNG，被文字、卡片、产品挡住的背景像素无法 100% 还原。
- 如果有 PSD、分层源文件或无文字背景图，优先使用原始背景。
- 贴片外部应保持透明，不要额外添加阴影、黑色背景、留白边距或装饰，除非用户明确要求。
- 左右产品/活动卡片只裁卡片本体和边框，不要把外部背景一起裁进去。
