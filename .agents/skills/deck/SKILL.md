---
name: deck
description: Load working context for one presentation or poster in this repo so the session is "on" that deck — resolve a loose name ("the defense", "nyber poster", "fulbright welcome") to its folder, read its outline, partials, styles, and recent history. Use whenever the user says they are working on, editing, or picking up a specific presentation, deck, talk, slides, or poster, types `/deck <name>`, or names a deck before asking for changes ("in the asee talk, fix…"). Use it even if the name is partial or misspelled — matching it to a folder is part of the job.
argument-hint: <deck or poster name, partial ok>
---

# Deck context

The user wants to stop re-explaining which deck they mean. Your job: find it, load
enough to work on it confidently, and confirm in a few lines. Do not edit anything
during this step.

## 1. Resolve the name

Decks live in `presentations/<slug>/` or `presentations/<folder>/<slug>/`; posters the same
under `posters/`.

```bash
uv run pres list && uv run pres poster list
```

Match the user's words to a slug (substring, word overlap, obvious nicknames: "defense"
→ `proposal-defense`, "nyber" → `2026-nyber-conf`). If two or more slugs fit about
equally (e.g. "fulbright" matches four), list the candidates and ask one question. If
nothing fits, show the list and ask.

## 2. Load the outline

```bash
uv run python .agents/skills/reference-decks/scripts/deck-index.py --deck <slug>
```

This gives the title, kind (deck/poster), slide ids in order with the partial each lives
in, included partials, GSAP use, and deck-local classes. Slide ids here are the ones
`pres shot --slide <id>` takes — keep them handy.

## 3. Read the sources that matter

In the deck folder:

- `_quarto.yml` and the front matter of `index.qmd` — format, theme overrides, extras.
- `index.qmd` — read it fully when it is short (<~400 lines); otherwise read the
  section skeleton and open specific partials only when the task touches them.
- `partials/` and any `_*.qmd` beside `index.qmd` — skim names; read on demand.
- `styles.scss` — skim for what the deck defines locally.
- Other files worth noting by name only: `<slug>.md` (markdown export — a fast way to
  read all the text), PDFs, `images/`, `files/`, data folders.

Then recent history, which usually tells you what the user was in the middle of:

```bash
git -C presentations log --oneline -8 -- <folder>/<slug>   # or -C posters
git -C presentations status --short -- <folder>/<slug>
```

Skip `index.html` and `index_files/` — build output.

## 4. Confirm, briefly

Reply with:

- **Slug + title + path**, and kind (deck/poster).
- **Shape**: slide count, sections/partials, GSAP or not.
- **Recent activity**: uncommitted files, last commit or two touching it.
- **Commands for this deck** (fill in the slug):
  `uv run pres check <slug>` · `uv run pres shot <slug> --slide <id>` (decks) or
  `uv run pres poster shot <slug>` (posters).

Keep it under ~12 lines. If the user also asked for a change in the same message, do the
confirmation in one line and go straight to the task.

For the rest of the session, treat this deck as the default target: when the user says
"the slide", "the title", "add a section", assume this deck unless they name another.
Follow the edit → check → shot loop in `AGENTS.md`, and use the `gsap-kit` skill for any
animation work.
