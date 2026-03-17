# kie-generate — Claude Code Skill

A [Claude Code](https://claude.ai/claude-code) skill that generates and edits images via **kie.ai nano-banana-2** (Gemini Flash Image editing model) — directly from your chat.

Drop an image, write a prompt, and Claude generates the result in 30–90 seconds.

---

## What it does

- Text-to-image generation
- Image editing with a reference photo (style transfer, transformations, etc.)
- Multi-image compositing (e.g. "place person from image 1 on background from image 2")
- Aspect ratio control: `1:1`, `9:16`, `16:9`, `4:3`, and more

---

## Requirements

- [Claude Code](https://claude.ai/claude-code) CLI installed
- [uv](https://astral.sh/uv) — Python package runner (replaces pip/python setup)
- A [kie.ai](https://kie.ai) API key (`KIE_KEY`)

---

## Installation

### 1. Install `uv`

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# or via Homebrew
brew install uv
```

### 2. Get a kie.ai API key

Sign up at [kie.ai](https://kie.ai) and copy your API key.

### 3. Save the key

```bash
mkdir -p ~/.config/kie-generate
echo "KIE_KEY=your_key_here" > ~/.config/kie-generate/.env
```

This is the recommended location — works from any directory. Alternatively, put a `.env` file in any project directory.

### 4. Install the skill into Claude Code

```bash
mkdir -p ~/.claude/skills/kie-generate/scripts

# Copy SKILL.md
curl -o ~/.claude/skills/kie-generate/SKILL.md \
  https://raw.githubusercontent.com/konstantin-er/kie-generate-image/main/SKILL.md

# Copy the script
curl -o ~/.claude/skills/kie-generate/scripts/generate.py \
  https://raw.githubusercontent.com/konstantin-er/kie-generate-image/main/scripts/generate.py
```

Or clone the repo and symlink / copy manually:

```bash
git clone git@github.com:konstantin-er/kie-generate-image.git
cp -r kie-generate-image/SKILL.md ~/.claude/skills/kie-generate/
cp -r kie-generate-image/scripts ~/.claude/skills/kie-generate/
```

---

## Usage

Once installed, just talk to Claude Code naturally:

```
Generate an image of a cozy mountain cabin at sunset
```

```
Make this photo look like a Studio Ghibli painting
[drag image into chat]
```

```
Place the person from image 1 on the background from image 2, vertical format for Shorts
[drag two images into chat]
```

Claude will automatically pick up the skill and run it.

### Aspect ratios

| Format | Ratio | Trigger words |
|--------|-------|---------------|
| Square (default) | `1:1` | — |
| Vertical | `9:16` | "вертикальный", "YouTube Shorts", "TikTok", "Reels" |
| Horizontal | `16:9` | "горизонтальный", "YouTube thumbnail", "landscape" |
| Other | `4:3`, `3:4`, `2:3`, `3:2` | mention ratio directly |

---

## Output

Generated images are saved as `generated_<timestamp>.png` in the current working directory where Claude Code is running.

---

## Troubleshooting

| Error | Fix |
|-------|-----|
| `uv: command not found` | Install uv: `curl -LsSf https://astral.sh/uv/install.sh \| sh` |
| `KIE_KEY not set` | Add `KIE_KEY=your_key` to `~/.config/kie-generate/.env` |
| Image not found | Drag the file into chat again — make sure the full path is shown |
| Task `fail` | Check your prompt; avoid restricted content |
| Timeout after 180s | Network issue — retry |
| tmpfiles.org upload fails | Temporary issue — retry |

---

## Project structure

```
~/.claude/skills/kie-generate/
├── SKILL.md          ← skill definition read by Claude Code
└── scripts/
    └── generate.py   ← Python script that calls kie.ai API
```

---

## License

MIT
