# Scene format and renderer

The bundled preset is a 2100×900 overview with one main row and an optional supporting row. It exports a 4200×1800 PNG. It does not implement arbitrary graphs, swimlanes or a general layout solver. Choose another layout if the relationships need one; do not change the facts to fit this preset.

Use Python 3.10+ and Chrome/Chromium. No Python packages, network services or accounts are needed. Set `CHROME_BIN` or pass `--browser` when autodetection fails. The renderer has no external font or script requests; font availability still affects measurements.

```bash
python3 scripts/render.py assets/example.json --out /absolute/path/workflow-v1
```

Outputs: `.svg`, `.png`, `.report.json`. Existing outputs are refused; choose a new version name. Use `--svg-only` when no browser is available, and disclose that the PNG and browser checks were not run.

## Fields

- `title`, optional `description` (accessible SVG description), `subtitle`, `footer_left`, `footer_right`: plain text, not HTML. Footers have no background. Each footer is one line.
- Optional `show_header`: boolean, default `true`. Set `false` when the slide or article already supplies the title; keep `title` for accessible SVG metadata. The freed space is available to the body.
- Optional `legend_labels`: color-kind to plain-text category name, for example `{"purple": "Methods, checks & evidence"}`. Use concise but complete names for the actual diagram; spacing is measured from label lengths.
- `sources`: object of short IDs to nonempty source locators/excerpts. A user-supplied design requirement may support an editorial sequence, but cannot establish how an external system actually works. Record synthetic ordering as such.
- `nodes`: ordered array, each with unique `id`, `row` (`main` or `support`), `label`, optional `value`, `kind` (`green`, `purple`, `peach`, `gray`, `yellow`), optional `weight` (.3–4), optional `pill`, and `evidence` (source IDs). Main nodes are placed left-to-right in the listed order. A support node is placed in the slot under the main node that calls it (or sends it a `flow`), reached by a straight vertical line; when that slot is taken, it moves to the next free slot to the right and is reached by a right-angle elbow. Listed order only breaks ties. Line breaks may be explicit. `weight` allocates main-row width; support widths are automatic.
- A node may use `sections: [{"label": "...", "value": "..."}, ...]` to show closely related alternatives within one box. The sections replace the displayed node label/value and split its available height; evidence stays on the node.
- `edges`: array of `from`, `to`, `kind`, `evidence`, optional short `label` on a shortcut. `flow` means progression; `call` means invocation (dashed); `shortcut` skips part of the main row; `feedback` returns from a support node to the main row. Dependencies should be stated within a node or use custom SVG; a dependency graph is not this preset.

The preset fits 2–8 main nodes and at most 5 supports. These are renderer limits, not a rule for deciding the content. Give one caller at most two supports (merge related references into one node with two lines); a third call is rejected. When a support is pushed right of its caller, its elbow may cross another caller's vertical line at a right angle; that is readable, a diagonal is not. If labels do not fit, shorten honestly or adjust width allocation; the renderer will not silently shrink text.

Shared palette, node text sizes, connector clearance and browser-layout options come from `assets/visual-tokens.json`. Reuse those values for custom SVG; the preset coordinates and capacity remain fixed. The defaults below describe the shipped tokens.

## Text budget

The renderer measures text with a unit per character: a CJK character is 1 unit, any other character 0.55. A line fits when `units × font size ≤ node width − 32`. Node labels use 30 px, body text 23 px. It wraps on spaces, breaks a long run of CJK characters per character, and drops the space before a single CJK character, so break lines yourself with `\n`.

| Row | Node size | Fits |
| --- | --- | --- |
| main | width = (2100 − 90 − 40 × (n − 1)) × weight ÷ total weight; height 190 | one label line + up to 4 body lines |
| support | width ≤ 330, shrinking to fit between neighbouring supports (down to 140); height 170 | one label line + up to 3 body lines |

Seven equal main nodes give a 221 px text width: a label of at most 7.4 units (`规划 Plan` = 4.75) and body lines of at most 9.6 units (`课→节→课时→视频` = 8.65). A label that wraps to two lines leaves room for only 3 body lines. Raise a node's `weight` to widen it at the cost of its neighbours.

## Validation boundaries

The renderer rejects missing evidence references, duplicate IDs, invalid edge endpoints, unsupported geometry and excessive text. Chrome measures actual text to detect overflow and text-to-text collisions. It does **not** check source truth, source availability, arbitrary edge crossings, misattributed claims, semantic omission or explanatory quality. Inspect the PNG and compare the ledger to the actual sources before calling the result verified. Report visual review separately from automated checks.

Keep the JSON alongside the SVG/PNG for later changes. Change stable node IDs in place rather than regenerating a raster. Same JSON, browser, font environment and script produce consistent rendering; different agents can still make different editorial decisions.

The preset renderer adds a bottom-right swatch legend when more than one node color is used: complete default labels for workflow steps, methods/checks/evidence, start/end, background context and conditions/risks. Override them through `legend_labels` when the diagram uses more specific categories. Only used roles appear. It places the legend above a supplied right footer to keep both readable. With no right footer, the left note and the legend share one baseline; if they would collide, the renderer rejects the scene instead of moving the legend up, so shorten `footer_left` or the legend labels. Custom layouts must supply a legend matching their own semantic role mapping.

Browser export applies `scripts/footer_layout.js` to measure text, pack equal 24-unit legend gaps, and align visible footer edges to 40-unit margins; the measured geometry is written back into SVG as well as PNG. `--svg-only` retains estimated footer positions because browser measurement is unavailable.

Browser export also uses `scripts/composition_layout.js`: title/subtitle header, diagram body and footer are logical regions, not extra frames. It balances the diagram within the header/footer band and rejects insufficient space rather than shrinking text. Measured SVG and PNG use the same transforms. `--svg-only` omits this browser-measured composition pass.
