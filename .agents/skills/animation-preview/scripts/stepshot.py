"""Click through a slide's fragments, waiting WAIT ms after each, and screenshot every step.

`pres shot --fragments` settles only 250 ms per step, so click-staged entities (gk.steps)
are captured mid-animation. Usage (from repo root, after a render):
  uv run python .agents/skills/animation-preview/scripts/stepshot.py presentations/<slug>/index.html OUT_DIR 3000 <index> [<index>...]
Writes OUT_DIR/s<index>-f<step>.png (zero-based slide index, f0 = before any click).
"""
import sys
from pathlib import Path
from presentation_maker.browser import Viewport, open_page, wait_for_reveal
from presentation_maker import reveal
html, out, wait = Path(sys.argv[1]).resolve(), Path(sys.argv[2]), int(sys.argv[3])
out.mkdir(parents=True, exist_ok=True)
with open_page(html.as_uri(), viewport=Viewport(1280, 720), settle_ms=500) as (page, _d):
    wait_for_reveal(page)
    for idx in map(int, sys.argv[4:]):
        reveal.goto_slide(page, idx, settle_ms=1200)
        steps = reveal.count_fragment_steps(page)
        page.screenshot(path=str(out / f"s{idx}-f0.png"))
        for k in range(steps):
            page.evaluate("Reveal.next()"); page.wait_for_timeout(wait)
            page.screenshot(path=str(out / f"s{idx}-f{k+1}.png"))
        print(idx, steps)
