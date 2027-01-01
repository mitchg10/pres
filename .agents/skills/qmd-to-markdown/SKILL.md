---
name: qmd-to-markdown
description: Convert a Quarto presentation (index.qmd) in this repo into a plain GitHub-flavored markdown file saved in the same presentation folder as <slug>.md. Use whenever the user wants a markdown, .md, text, or LLM-readable version of a deck or slides, asks to export, flatten, or convert a .qmd presentation to markdown, or wants to share/paste a deck's content without RevealJS — even if they don't say "qmd" or "gfm".
---

# QMD presentation → markdown

Slides live as RevealJS `index.qmd` files whose content is spread across partials,
fragments, columns, and speaker notes. This skill flattens one deck into a single
readable `.md` next to its source.

## Run it

```bash
uv run python .agents/skills/qmd-to-markdown/scripts/qmd_to_md.py <slug | deck-dir | path/to/file.qmd>
```

Output: `<slug>.md` in the deck's own folder (not `index.md`, so it never collides with
`index.html`). The script prints the path and line count. An unknown slug lists the valid ones.

## What it does, and why

1. Copies the `.qmd` to a temp file and rewrites `::: notes` divs as `> **Notes:**`
   blockquotes. Quarto's gfm writer silently drops notes otherwise, and they often hold
   the real explanation. The source `.qmd` is never edited; the temp file is deleted.
2. Runs `quarto render --to gfm` in the deck folder so `{{< include >}}` partials and
   relative paths resolve. Code chunks execute during this step.
3. Strips the layout `<div>` wrappers (columns, cards) and rewrites `/images/...` links
   to relative paths so images still resolve from the deck folder.

## Known limits

- Fragments, transitions, and animations don't exist in markdown. Raw HTML from animation
  partials (e.g. `cs-6204-dex`) survives as inline HTML.
- An existing `<slug>.md` is overwritten.
- `/presentations/` is gitignored in this repo, so the output won't show in `git status`.
- Skim the result after generating it; if a slide came out garbled, check for custom
  shortcodes or raw HTML in that slide's source.
