#!/usr/bin/env python3
"""
kie.ai nano-banana-2 image generator.
Usage: python generate.py "your prompt" [image1.png] [image2.jpg] ...
Output: saves generated image as generated_<timestamp>.png in the current directory.

Reads KIE_KEY from .env file in the current working directory (or any parent directory).
"""

import asyncio
import json
import logging
import os
import sys
from datetime import datetime
from pathlib import Path

import aiohttp
from PIL import Image as PILImage

# Try to load .env from ~/.config/kie-generate/.env first, then cwd or parents
def _load_env():
    candidates = [
        Path.home() / ".config" / "kie-generate" / ".env",
        *[d / ".env" for d in [Path.cwd(), *Path.cwd().parents]],
    ]
    for env_file in candidates:
        if env_file.exists():
            with open(env_file) as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#") and "=" in line:
                        key, _, val = line.partition("=")
                        os.environ.setdefault(key.strip(), val.strip().strip('"').strip("'"))
            return str(env_file)
    return None

env_path = _load_env()

KIE_KEY = os.environ.get("KIE_KEY", "")
KIE_BASE = "https://api.kie.ai/api/v1/jobs"
TMPFILES_URL = "https://tmpfiles.org/api/v1/upload"
KIE_POLL_INTERVAL = 5
KIE_POLL_TIMEOUT = 180

logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger(__name__)


def _to_png(src: str, dst: str):
    with PILImage.open(src) as img:
        img.convert("RGBA").save(dst, "PNG")


async def _upload_image(session: aiohttp.ClientSession, file_path: str) -> str:
    with open(file_path, "rb") as f:
        data = aiohttp.FormData()
        data.add_field("file", f, filename=Path(file_path).name, content_type="image/png")
        async with session.post(TMPFILES_URL, data=data) as resp:
            resp.raise_for_status()
            body = await resp.json()
    url = body["data"]["url"].replace("tmpfiles.org/", "tmpfiles.org/dl/", 1)
    logger.info(f"  Uploaded {Path(file_path).name} → {url}")
    return url


async def _kie_generate(session: aiohttp.ClientSession, prompt: str, image_urls: list, aspect_ratio: str = "auto") -> str:
    payload = {
        "model": "nano-banana-2",
        "input": {
            "prompt": prompt,
            "image_input": image_urls,
            "resolution": "1K",
            "output_format": "png",
            "aspect_ratio": aspect_ratio,
        },
    }
    headers = {"Authorization": f"Bearer {KIE_KEY}"}
    async with session.post(f"{KIE_BASE}/createTask", json=payload, headers=headers) as resp:
        resp.raise_for_status()
        body = await resp.json()
    if body.get("code") != 200:
        raise RuntimeError(f"kie.ai createTask error: {body}")
    task_id = body["data"]["taskId"]
    logger.info(f"Task submitted: {task_id}")

    elapsed = 0
    while elapsed < KIE_POLL_TIMEOUT:
        await asyncio.sleep(KIE_POLL_INTERVAL)
        elapsed += KIE_POLL_INTERVAL
        async with session.get(
            f"{KIE_BASE}/recordInfo",
            params={"taskId": task_id},
            headers=headers,
        ) as resp:
            resp.raise_for_status()
            status = await resp.json()
        data = status.get("data", {})
        state = data.get("state")
        progress = data.get("progress", 0)
        logger.info(f"  [{elapsed}s] state={state} progress={progress}%")
        if state == "success":
            result_json = json.loads(data["resultJson"])
            urls = result_json.get("resultUrls", [])
            if not urls:
                raise RuntimeError("kie.ai: success but no resultUrls")
            return urls[0]
        if state == "fail":
            raise RuntimeError(f"kie.ai task failed: {data}")

    raise TimeoutError(f"kie.ai task {task_id} timed out after {KIE_POLL_TIMEOUT}s")


async def main(prompt: str, image_paths: list, aspect_ratio: str = "auto"):
    if not KIE_KEY:
        print(
            "ERROR: KIE_KEY not set.\n"
            f"{'Found .env at: ' + env_path + ' but KIE_KEY is missing.' if env_path else 'No .env file found in current directory or parents.'}\n"
            "Add KIE_KEY=your_key to .env"
        )
        sys.exit(1)

    # Convert images to PNG
    tmp_pngs = []
    for i, path in enumerate(image_paths):
        p = Path(path)
        if not p.exists():
            print(f"ERROR: Image not found: {path}")
            sys.exit(1)
        if p.suffix.lower() != ".png":
            tmp = Path(f"/tmp/kie_input_{i}_{p.stem}.png")
            _to_png(str(p), str(tmp))
            tmp_pngs.append(str(tmp))
        else:
            tmp_pngs.append(str(p))

    async with aiohttp.ClientSession() as session:
        image_urls = []
        if tmp_pngs:
            logger.info(f"Uploading {len(tmp_pngs)} image(s) to tmpfiles.org...")
            for p in tmp_pngs:
                image_urls.append(await _upload_image(session, p))

        logger.info("Generating with kie.ai nano-banana-2...")
        result_url = await _kie_generate(session, prompt, image_urls, aspect_ratio=aspect_ratio)

        # Download result
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = Path.cwd() / f"generated_{timestamp}.png"
        logger.info(f"Downloading result...")
        async with session.get(result_url) as resp:
            resp.raise_for_status()
            with open(output_path, "wb") as f:
                f.write(await resp.read())

    logger.info(f"\n✓ Done! Saved to: {output_path}")
    print(f"OUTPUT_FILE={output_path}")
    return str(output_path)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python generate.py \"prompt\" [image1] [image2] ... [--aspect-ratio 9:16]")
        sys.exit(1)
    args = sys.argv[1:]
    aspect_ratio = "auto"
    if "--aspect-ratio" in args:
        idx = args.index("--aspect-ratio")
        aspect_ratio = args[idx + 1]
        args = args[:idx] + args[idx + 2:]
    prompt = args[0]
    images = args[1:]
    asyncio.run(main(prompt, images, aspect_ratio=aspect_ratio))
