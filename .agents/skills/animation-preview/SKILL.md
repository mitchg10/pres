---
name: animation-preview
description: View and iterate on GSAP/CSS animations in a deck by capturing timed frames and stitching them into one filmstrip image. Use after creating or changing any animated slide, or when asked to see, check, or tweak an animation.
---

# Animation preview

1. Static check: `uv run pres check <slug>`
2. Capture timed frames (auto re-renders): `uv run pres shot <slug> -s <slide-id> --frames 6 --interval 500`. If you change `--interval` between runs, first `rm build/shots/<slug>/slide-*-<slide-id>-t*.png`; old frames with other timestamps otherwise end up in the strip.
3. Stitch: `uv run python .agents/skills/animation-preview/scripts/filmstrip.py build/shots/<slug> <slide-id>`
4. Open the printed `filmstrip-<slide-id>.png` and look at it. Frame labels show elapsed ms.
5. Read `build/shots/<slug>/capture-report.md` (console errors, overflow, failed CDN requests).
6. Tweak `data-*` options or the entity, repeat.

Tips: total capture time is about `frames x interval`, so cover the whole timeline (a loop-less flow of 4 nodes needs ~4 s). Overflow flags during animation can be transient scale/ripple effects; judge by the last frame. Fragment-triggered entities: use `--fragments` instead of `--frames`. Whole-deck scan: `--contact-sheet`.

Click-staged entities (`gk.steps`, empty `.<x>-step` fragments): `--fragments` waits only 250 ms per click and captures them mid-tween. Use `uv run python .agents/skills/animation-preview/scripts/stepshot.py <deck-path>/index.html <out> 3000 <index>...` instead, with `<deck-path>` from `uv run pres list`; it clicks through and waits 3 s per step (render first with `pres shot`).
