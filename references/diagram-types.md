# Choose the structure from the question

Identify what the reader must understand, then choose one dominant visual grammar. A spatial arrangement is not a new meaning: putting a sequence in a circle does not make it a feedback loop. Use a table or short prose when there is no useful relationship to visualize.

## Choose the destination before the layout

Infer where the diagram will be read; do not ask about facts already supplied. Use the given placement, audience and reading distance to set its detail, text size and aspect ratio.

| Use case | Adapt the same visual language |
| --- | --- |
| Presentation or live sharing | Build an asset for the slide's actual available area. Prioritize the framework, modules or main route; test projected reading size. Omit a duplicate title when the slide supplies it. The surrounding deck belongs to a presentation workflow. |
| Article or newsletter body illustration | Explain one point near the relevant paragraph. Fit the content-column width; let the article carry long context and captions. Compact means less furniture, not smaller lettering. |
| Whole-system or concept explanation | Choose a small hierarchy, relationship map or overview with detail separate; do not invent sequence. |
| SOP, onboarding or help guide | Preserve choices, ownership, rework and outcomes needed to act; use local details where a single overview would become unreadable. |
| Proposal, design review or decision memo | Compare options on the same basis, highlight consequential changes, or show dependencies; qualitative judgments must not look like measured data. |
| Project handoff or collaboration | Make responsibilities, inputs, outputs and exception ownership visible through lanes or exchanges when these are the question. |
| Slack/social sharing or quick reference | Use a short title, one clear claim and readable core mechanisms; 21:9 suits a wide overview when the destination allows it. |
| Report or data explanation | Keep quantities, units, scope and uncertainty honest; use an appropriate plotting tool when exact statistical representation matters. |

A destination changes presentation, not source truth or the series identity. Do not force every asset into 21:9, append the same header/footer everywhere, or make the user select fonts again. A text table is often the better small illustration. Supply only the requested diagram asset, not an unsolicited deck, article or dashboard.

## Placing figures in a README or article

When the figures introduce something the reader may adopt (a skill, a tool, a method), plan the set before drawing any one of them:

- **One figure per reader question, in the order the reader asks.** What do I get (a hero with the claim and its numbers, near the top) → is it real (measured results) → why does it hold up (the mechanism at overview) → how exactly (the same mechanism in detail). Skip a question the text answers in one sentence.
- **Overview and detail share one skeleton**: same rows, same row labels, same positions; the detail figure only opens boxes. The reader learns the layout once.
- **Figure first, then text that retells it as a scene** ("Say you debug a slow test all afternoon…"), then the link to evidence. The text adds the story and the proof; it does not re-describe the boxes.
- **A one-line bridge** at the end of a section names the next figure's question ("Next, what happens inside one tool call").
- **Alt text for every figure**: the claim plus the key numbers, in full sentences, so a reader without the image still gets the argument (scene field `alt`).

## Compact routing guide

| Reader's question | Structure | Preserve / check |
| --- | --- | --- |
| What happens first and next? | Steps / workflow | Order and useful outcomes. Numbered stages can express simple order without redundant arrows. Use branches only when conditions change the route. |
| What happens if this condition holds? | Decision flow | Explicit branch conditions, exits and re-entry points. A split does not imply a later join. |
| How does one subject change over its lifetime? | State / lifecycle map | Name states separately from actions; show transition triggers, waits, recovery and distinct terminal outcomes when material. |
| Who owns each step and hands it over? | Swimlane | One owner per step; labeled lanes; minimize backtracking across lanes. Use only when ownership is the question. |
| Who sends what to whom, in what order? | Sequence | Actors and messages, time direction, request/return meaning. Do not substitute ownership lanes for temporal messages. Simplify protocol notation for mixed audiences without changing the exchange. |
| What belongs under or inside what? | Tree / containment | Use branches for parent–child structure and local containers for genuine scope boundaries. Multiple parents or cycles usually need a dependency graph instead. Apply the container threshold in style.md. |
| What depends on what? | Dependency / relationship map | Direction, prerequisites and genuine fan-in/out. Placement does not prove timing. Avoid decorative links or forced hierarchy. |
| How does the output improve the next pass? | Cycle / feedback map | A real return and its re-entry point. Add a shared hub only if it actually stores or accumulates something; no invented center or required station count. |
| What changed, or how do options differ? | Paired views / comparison | Same basis, labels and scale. For topology changes show changed relationships; for attribute-only differences prefer a table. |
| Where do options sit on two dimensions? | Quadrant / matrix | Name both dimensions and directions. Distinguish a qualitative scenario matrix from quantitative positioning; do not invent measured precision. |
| When did events occur? | Timeline | If spacing represents elapsed time, position events proportionally and state units. If only order is known, use steps or explicitly say not to scale. |
| How much, how fast, or what proportion? | Appropriate data chart | Verify values, units, period, denominator and scale. Bars/lines suit comparisons/trends; funnel or area widths imply quantities. Use standard plotting tools for precise or publication-grade quantitative output. |

These are editorial choices, not additional modes supported by the bundled renderer. It still implements only the main-row/support preset. Other structures need custom SVG or an appropriate tool with equivalent source and export checks. Keep specialized ER/UML, scientific and exhaustive architecture work outside this skill's default scope.

## Keep the series compact

Compact means a small visual footprint, not tiny type or incomplete meaning. Use a concrete visual cue when it makes an idea easier to grasp or shortens explanation; avoid decorating every node. Separate semantic decisions from visual treatment. Reuse the established typography, palette meanings, light organic outlines and spacing tokens across types; do not reopen settled style choices because the diagram type changes. Prefer a short title, the diagram, and only a needed qualification/legend in the export. Keep provenance, coverage reasoning and long explanations outside the image, apart from a reading note (style.md). Skip wrapper cards, stage numbers and icons when they add no meaning.

Treat complexity as a reading constraint, not a fixed count. At the intended viewing width, the reader should find the main claim, trace the important paths and understand the labels without zooming. If this fails, merge repeated ideas, reduce secondary detail, or separate overview and detail before shrinking type. Never cut a necessary condition merely to meet a numerical budget. Judge useful information per reading step rather than node count or compactness alone.

For any chosen type, verify its semantic invariants above as well as style.md's geometry checks. Use diagrams that differ in meaningful organization in a Playground; do not manufacture variants that only add detours. Source data or graph meaning stays constant during a layout comparison.

## Reference and deliberate adaptations

Reviewed 2026-12-04 against [cathrynlavery/diagram-design, commit 8a6398c](https://github.com/cathrynlavery/diagram-design/tree/8a6398c954b61fd98e0a7cfbd4f384ec10e1b7d6) (MIT). Consulted its SKILL.md selection and pre-output sections, semantic-patterns.md, output-spec.md, layout-budget.md, primitives-core.md and selected type references: steps, flowchart, state, sequence, swimlane, tree, quadrant, loop, timeline and pyramid.

Adapted the separation of semantic behavior from layout, question-based routing, per-type correctness checks, overview/detail budgeting and static export discipline. This guide is an independently written synthesis, not a vendored catalog, renderer or template. No upstream runtime is installed or required. Keep this skill's sans/mono-name choices, semantic role colors, shared-trunk options, restrained emoji, deterministic outlines and compact margins. Do not inherit upstream's style-setup pause, default serif/mono typography, accent quota, blanket orthogonal-only rule, fixed node limits, summary-card wrapper or displacement filter. Those are different design choices, not missing features here. The ink-and-one-accent scheme in style.md is a scoped alternative for figures that make a case; role-colored figures carry no accent.

Reviewed 2026-12-10 against [mksglu/context-mode, commit 143b33c](https://github.com/mksglu/context-mode/tree/143b33c) (Elastic-2.0): its README and the figure sources under `docs/assets/readme/src/`. Adapted, as independently written rules: the store container, row labels, the ink-and-one-accent scheme with a two-part title, evidence cards with source IDs, the four-move reading note, alt text, and the README figure order. Not adopted: its hand-placed coordinates, dark/light pairs, dotted background and 12.5 px body text, which suit a zoomable GitHub page rather than this series.
