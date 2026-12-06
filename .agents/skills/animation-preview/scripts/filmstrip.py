"""Stitch the timed frames of one slide into a single labeled strip.

    uv run python .agents/skills/animation-preview/scripts/filmstrip.py build/shots/<slug> <slide-id>

Reads the PNGs written by `pres shot <slug> -s <slide-id> --frames N` (`slide-NN-<slide-id>-tNNNN.png`;
exact id match, so `hero` never picks up `hero-text`), writes `filmstrip-<slide-id>.png` next to them and prints its path.
"""

import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw

COLS = 3


def main(shots_dir: Path, slide_id: str) -> Path:
    frame_re = re.compile(rf"slide-\d+-{re.escape(slide_id)}-t\d+\.png")
    frames = sorted(p for p in shots_dir.glob("slide-*.png") if frame_re.fullmatch(p.name))
    if not frames:
        sys.exit(f"no frames for slide '{slide_id}' in {shots_dir}")
    images = [Image.open(p).convert("RGB") for p in frames]
    w, h = images[0].size
    rows = -(-len(images) // COLS)
    sheet = Image.new("RGB", (COLS * w, rows * (h + 28)), "#222")
    draw = ImageDraw.Draw(sheet)
    for i, (img, path) in enumerate(zip(images, frames)):
        x, y = (i % COLS) * w, (i // COLS) * (h + 28)
        sheet.paste(img, (x, y + 28))
        draw.text((x + 6, y + 8), f"{i}: {path.stem}", fill="white")
    out = shots_dir / f"filmstrip-{slide_id}.png"
    sheet.save(out)
    return out


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    print(main(Path(sys.argv[1]), sys.argv[2]))
