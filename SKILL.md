---
name: kie-generate
description: "Generate images using kie.ai nano-banana-2 (Gemini Flash Image editing model). Use this skill whenever the user wants to generate or edit an image with kie.ai, mentions nano-banana-2, wants to apply a visual prompt to photos, or drops image files into the chat and asks to transform/generate something. Also trigger when user says \u0441\u0433\u0435\u043d\u0435\u0440\u0438\u0440\u0443\u0439 \u043a\u0430\u0440\u0442\u0438\u043d\u043a\u0443, generate image, kie.ai, or shares images in the conversation along with a description of what to produce. The user provides the prompt manually each time."
---

# kie.ai Image Generator (nano-banana-2)

Generates images via kie.ai using the nano-banana-2 model (Gemini Flash Image editing).
The user provides a text prompt and optionally reference images — shared directly in chat.

## How it works

1. User provides a **prompt** and optionally **drops images** into the chat
2. Images are uploaded to tmpfiles.org to get public URLs (kie.ai requires URLs, not files)
3. A generation task is submitted to kie.ai nano-banana-2
4. Poll until complete (usually 30–90 seconds)
5. Result saved as `generated_<timestamp>.png` in the current directory

## Setup

Reads `KIE_KEY` from the first `.env` found in this order:
1. `~/.config/kie-generate/.env` — recommended for public/shared use
2. Current working directory or any parent directory — for local project use

```
KIE_KEY=your_kie_ai_api_key_here
```

**Recommended (global, works from any directory):**
```bash
mkdir -p ~/.config/kie-generate
echo "KIE_KEY=your_key_here" > ~/.config/kie-generate/.env
```

**Install `uv` (once, replaces pip/python setup):**
```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh
# or via Homebrew
brew install uv
```
No need to install Python or pip separately — `uv` handles everything.

---

## Working with images from chat

When the user drops images into the chat, each image appears with a `source:` annotation:

```
[Image: source: /Users/john/Downloads/photo.jpg]   ← full path, use directly
[Image: source: photo.jpg]                          ← filename only, ask the user
```

### Step 1 — Resolve image paths

For each image in the conversation:

**Full path** (starts with `/`): use it directly as-is. No search needed.

**Filename only**: do NOT search through folders. Instead, immediately ask the user:
> "Не могу найти полный путь к файлу `photo.jpg`. Укажи, пожалуйста, полный путь или перетащи файл снова из Finder."

This is intentional — searching silently through folders can pick up the wrong file.

### Step 2 — Run the script

```bash
uv run --with aiohttp --with Pillow ~/.claude/skills/kie-generate/scripts/generate.py "PROMPT" [image1] [image2] ... [--aspect-ratio RATIO]
```

**Aspect ratio** — pass `--aspect-ratio` when the user specifies a format or orientation:
- `9:16` — vertical (YouTube Shorts, TikTok, Reels)
- `16:9` — horizontal (YouTube thumbnail, landscape)
- `1:1` — square (default if omitted)
- `4:3`, `3:4`, `2:3`, `3:2` — other standard ratios

Trigger `--aspect-ratio` automatically when the user mentions:
- "9:16", "16:9", "вертикальный", "горизонтальный", "квадратный"
- "YouTube Shorts", "TikTok", "Reels" → use `9:16`
- "YouTube thumbnail", "landscape" → use `16:9`

**Examples:**
```bash
# Text only, square (default)
uv run --with aiohttp --with Pillow ~/.claude/skills/kie-generate/scripts/generate.py "A cozy mountain cabin at sunset"

# Vertical 9:16 (Shorts/TikTok)
uv run --with aiohttp --with Pillow ~/.claude/skills/kie-generate/scripts/generate.py "A cozy mountain cabin at sunset" --aspect-ratio 9:16

# One image from chat with aspect ratio
uv run --with aiohttp --with Pillow ~/.claude/skills/kie-generate/scripts/generate.py "Make it look cinematic" /Users/john/Downloads/photo.jpg --aspect-ratio 16:9

# Multiple images from chat
uv run --with aiohttp --with Pillow ~/.claude/skills/kie-generate/scripts/generate.py "Apply this texture to the house" /tmp/house.png /Users/john/Downloads/texture.jpg --aspect-ratio 1:1
```

### Step 3 — Report result

The script prints `OUTPUT_FILE=<path>` on completion. Tell the user the saved path.

---

## Image indexing in prompts

Images are numbered starting from 1 in the order passed:
- Image 1 = first file
- Image 2 = second file

The user (and the prompt) can reference them as "image 1", "image 2", etc.:
> `"Place the person from image 1 on the background from image 2"`

---

## Troubleshooting

| Error | Fix |
|-------|-----|
| `uv: command not found` | Install uv: `curl -LsSf https://astral.sh/uv/install.sh \| sh` or `brew install uv` |
| `KIE_KEY not set` | Add `KIE_KEY=...` to `~/.config/kie-generate/.env` |
| Image not found | Check the `source:` annotation, resolve path manually |
| Task `fail` | Check the prompt content |
| Timeout after 180s | Network issue, retry |
| tmpfiles.org upload fails | Temporary, retry |
