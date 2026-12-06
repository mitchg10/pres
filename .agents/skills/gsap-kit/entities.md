# Entity catalog

| entity | use for | key options |
|---|---|---|
| `stagger` | cards/icons/any children appearing in sequence | `effect` up/down/left/right/scale/fade, `each`, `dur`, `dist`, `layout` row/col |
| `counter` | big animated number | `to`, `from`, `decimals`, `prefix`, `suffix`, `label`, `size`, `color`, `dur` |
| `draw` | strokes drawing themselves (paths, underlines, arrows) | `d` ("M.. \| M.."), `w`, `h`, `color`, `width`, `each`, `dur`; or nest your own `<svg>` |
| `bars` | growing bar chart | `values`, `labels`, `accent`, `color`, `h`, `max` |
| `flow` | pipeline with packets moving through | `nodes`, `accent`, `color`, `packets`, `h` |
| `network` | graph building up | `n`, `seed`, `accent`, `pulse`, `color`, `h` |
| `pulse` | ripples from a core (signal, attention) | `rings`, `color`, `size`, `label` |
| `morph` | crossfade between child states (before/after) | `hold`, `loop`; children are the states |
| `conceptmap` | concept map; relationship labels on edges and notes on vertices are optional | `nodes` (`Label\|note@x,y*` joined by `;`), `edges` (`A>B:label`, `A-B`, `;`-separated), `layout` ring, `color`, `h`, `each` |
| `dots` | dot grid morphing through states: more/fewer dots, new grid shape, highlighted subset (proportions, sampling, attrition) | `states` (`10x10;10x10/60;10x10/60+15;5x5`: `COLSxROWS`, `/N` shown, `+K` orange), `order` seq/shuffle, `seed`, `color`, `h`, `hold`, `dur` |
| `dotshapes` | documents as file icons, decomposed into dots, pooled, then new (ghost/hypothetical) documents generated; any shape-to-shape dot transformation | `states` (`;` between states, spaces between groups; group = `shape[?][@x/y][*size][#dots][^color]`, shapes `file doc cluster grid ring line scatter`), `n`, `r`, `color`, `h`, `hold`, `dur`, `seed` |
| `aikind` | the house visual for a kind of AI system; use it every time AI / GenAI / LLM / DM appears so each always looks the same | `kind` ai (training) / genai (generation) / llm (layered net + tokens) / dm (picks from user-defined options), `size` hero/badge, `label`, `tokens` (llm), `options` + `pick` (dm), `input` (chips fed into the model first; contrast an LLM prompt with DM data-only input), `width`. Colors are fixed Okabe-Ito vars `--gk-ai/genai/llm/dm` (colorblind-safe, not VT) |
Common to all: `trigger` (enter/fragment), `delay`, `speed`, `loop`.
