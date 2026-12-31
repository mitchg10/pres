---
name: gsap-kit
description: Add themed GSAP animations (stagger, counter, draw, bars, flow, network, pulse, morph) to a deck with HTML data attributes only, no JS. Use when a slide needs an animation, diagram, chart, or visual instead of text, when the user mentions GSAP/animation/visuals in proposal-defense or any deck, or when creating a new reusable animated entity.
---

# GSAP kit

Source: `gsap-kit/` (repo root). Catalog of entities and options: `entities.md` next to this file.

## Use an entity (markup only)

```html
<div class="gk" data-gk="flow" data-nodes="Audio,Transcript,Codes" data-accent="2"></div>
```

Put it in a slide (`##` section or a partial). Common options on any entity: `data-trigger="fragment"` (wrap in `.fragment`, plays on reveal), `data-delay`, `data-speed`, `data-loop="true"`. Colors are brand names (`maroon, orange, teal, purple, pink, yellow, turquoise, stone, grey, ink`), never hex.

A deck must include the kit. In its `_quarto.yml`: add `<root>/gsap-kit/kit.scss` to `theme`, and list `<root>/gsap-kit/kit-core.html` plus each `<root>/gsap-kit/entities/<name>.html` it uses under `include-after-body`. `<root>` is `../../..` for a deck in a folder (`presentations/<folder>/<slug>/`, e.g. proposal-defense) and `../..` for one at the top level (e.g. gsap-gallery).

## See it (always do this)

Follow the `animation-preview` skill. Short form:
`uv run pres shot <slug> -s <slide-id> --frames 6 --interval 500`, then `filmstrip.py`, then open the PNG.
Visual catalog of every entity: `uv run pres shot gsap-gallery --contact-sheet`.

## Add a new entity

1. Create `gsap-kit/entities/<name>.html`: a `<script>` calling `gk.register('<name>', function (el, o, tl) { ... })`. Add tweens to `tl` (already paused, delayed, looped by core). Build DOM with `gk.stage(el, w, h)` (scaling SVG) and `gk.s(tag, attrs, parent)`; use `gk.color`, `gk.list`, `gk.nums`. Colors only via `var(--gk-*)`.
2. Put a doc comment at the top listing every `data-*` option.
3. Add one slide to `presentations/gsap-gallery/index.qmd` and the include to its `_quarto.yml`.
4. Add a row to `entities.md` (a test fails if missing).
5. Shot it with `--frames`, check the report for console errors.

## Debug

Console: `gk.seek(t)`, `gk.replay()`, `gk.live()`, `gk.names()`. `?gk=end` in a preview URL shows final states. Core logs unknown entity names.
Plain `pres shot` captures mid-animation; use `--frames` to see progress.

## Grow the toolbox

Treat the kit and its skills as a living toolbox. While working on animations, if you notice friction that will recur, fix it at the source instead of working around it:

- **Same markup or workaround twice** → make it a deck-local entity: `entities/<name>.html` in the deck folder, same `gk.register` API, listed in the deck's `_quarto.yml` after `kit-core.html`. Add or change entities in the shared `gsap-kit/` (recipe above) only when the user asks for something reusable.
- **A multi-step workflow you repeated** (e.g. converting a figure to dots, building a storyboard of states, auditing all animated slides) → write a new skill in `.agents/skills/<name>/SKILL.md` (frontmatter `name` + trigger-style `description`; add `scripts/` for anything deterministic) and symlink it: `ln -s ../../.agents/skills/<name> .claude/skills/<name>`.
- **A skill instruction that was wrong, missing, or misleading** → edit it in the same change.
- **A recurring authoring chore** (e.g. generating `states` strings, listing animated slides, checking `data-gk` names) → a small script under the relevant skill's `scripts/`.

Keep each new skill narrow (one job), reference `gsap-kit` and `animation-preview` rather than duplicating them, add a row to `entities.md` for every new kit entity, and mention new skills to the user in your summary so they can veto or rename them.
