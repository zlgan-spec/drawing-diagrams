# Visual standard

## Select and verify meaning

State one reading goal: what should the reader understand or decide? Keep the dominant transformation, necessary decisions, handoffs and feedback. Retain conditions that change the next action. A named skill does not earn a node merely by appearing in the source; an overview is not a catalog.

Check coverage before compression. An end-to-end brief may need planning, execution, evidence and improvement; a focused brief may need one phase. Record exclusions rather than silently narrowing the brief. For experienced readers, expose concrete mechanisms and outcomes rather than motivational claims. Preserve names, optionality, direction and attribution; verify both nodes and arrows against actual sources. Keep evidence, omissions, editorial ordering and version differences in the ledger, outside the artwork.

## Relationships and visible groups

Classify each relationship before routing: progression, actual invocation, dependency, choice, feedback or artifact association. Record its source and timing. A suggested order is not automatic chaining. A shared caller does not establish parallel work, alternatives or a later join. Show joins only where outputs actually reunite. For a subprocess, account for entry, internal order, successful completion and any rejection/rework path. Connect completion back to the outer continuation, or show an explicit completion boundary; an incoming arrow alone leaves a false dead end. A later mainline arrow must not appear to bypass required internal work.

Show methods used during a step, including iterative loops, through local placement and explicit relationships; distinguish them from checks performed afterward. Associate a document template with its artifact or delivery stage rather than implying that a review calls it. Preserve these distinctions in the drawing itself; explanatory prose outside the diagram cannot repair misleading topology.

Keep one recognizable main reading path. For wide overview diagrams, first try a continuous horizontal progression with locally attached support below or beside its owner. Use the width for useful content rather than tall phase columns with empty interiors. Preserve coverage while shortening labels; density means more useful information per reading step, not smaller text or crowded lines. Show shortcuts above the main path and feedback around the perimeter when warranted, without confusing their meaning. Choose another structure when the relationships require it.

## Grouping and container threshold

Use large enclosing frames sparingly. Default to alignment, proximity and whitespace; add a short heading or subtle separator when a phase needs identification. A frame must express a meaningful subprocess, ownership or system boundary that becomes unclear without it. Naming a candidate “three groups” does not make the groups visible.

| Content need | Preferred structure |
| --- | --- |
| Sequence already clear | Nodes and connectors, no enclosing frame |
| Phase cue only | Short heading and whitespace; optional light divider |
| Genuine multi-node subprocess | Local rounded container with a clear entry and exit |
| Cross-role or cross-system handoffs | Swimlanes |
| Parallel paths needing comparison | Aligned columns or restrained bands |
| Multiple nesting levels | Split the diagram first; if essential, de-emphasize outer boundaries |
| Several flows write to or read from one real store (a file, database, queue, index) | One **store container** where the flows converge, its parts as inner rows |
| Two or more scenarios run through the same skeleton | One row per scenario, each with a **row label** naming its trigger |

A **store container** earns its frame because the frame is a real object: the reader could open it. Make it the only emphasized box in the figure (a thicker, darker outline: renderer `emphasis`); list its parts inside as rows (renderer `sections`), each a name plus one line of what it holds; end every incoming arrow at the container's edge, since the parts are contents, not steps. Place it at the side the flows run toward; in custom SVG make it tall enough to span the rows that feed it (the preset places it in the support row). A container of steps is a subprocess and follows the subprocess row above instead.

A **row label** is one short muted line next to the row it names (above the first row; beside a lower row's first node) saying when that row happens ("Every tool call", "When the host compacts", "每次交付"). It replaces a lane frame: the trigger is the boundary. Use the same grammar for every row label in a figure. Renderer: `row_labels`.

Remove a frame if removing it loses no useful boundary information. Avoid oversized single-node containers or framing every phase for uniformity. Complexity alone does not justify more boxes. Fit retained frames closely enough to explain ownership without squeezing connector space. For internal methods, a local support band is often enough. Keep phase grouping spatial and color roles semantic. In self-review, compare the framed version with the same content without frames; retain only boundaries that improve reading.

## Established appearance and typography

Use a clean editorial diagram with subtle hand-drawn linework: gently rounded connectors, slightly organic single-line outlines, precise alignment, white canvas and flat pale fills. Keep text crisp and fills uniform. Avoid raster texture, hatching, gradients, shadows and decorative illustrations. Organic variations must be deterministic and restrained; geometry and legibility take priority.

Use this as the starting style for a series, meaning a set of diagrams in the current task that need to stay visually consistent, not a universal personal preference. Match an explicit reference; use visual exploration for unresolved decisions. Hold settled attributes fixed during comparisons. Inspect `assets/accepted-reference.png` for density and hierarchy when a reference is allowed, not for a mandatory topic or node count.

Use either sans-serif throughout or monospaced node names with sans-serif descriptions. Keep serif titles and sketch lettering out of this series. Give each node a visibly stronger name and one concrete value statement, usually one or two short lines. Use plain language for mixed audiences. Make the title identify the subject and match the actual scope. Shorten before shrinking type; retain consequential conditions. Group alternatives within one box only when their relationship supports it.

## Semantic color library

Choose roles before palette tokens. Record the mapping and color-count rationale in the ledger. Read `assets/visual-tokens.json` for exact palette values (fill, outline, ink), font family, node text sizes, connector clearance and browser-layout spacing. The renderer reads this file; reuse its values for custom SVG, adapting sizes to the destination. Keep layout and wording driven by the content; aesthetic palette variants must preserve role meanings.

| Role | Renderer kind | Default appearance | Short legend |
| --- | --- | --- | --- |
| Actual input, outcome or workflow boundary | peach | Pale coral, dark orange text | Start/End |
| Main action or execution step | green | Pale sage, dark green text | Workflow steps |
| Supporting method, check or evidence | purple | Pale lavender, dark purple text | Methods, checks & evidence |
| Background, prerequisite or reference context | gray | Pale gray, dark gray text | Context |
| Consequential condition, risk or exception | yellow | Pale amber, dark amber text | Caution |

Use one color for one role, two for a useful contrast, and a third only when another distinct role helps reading. For more than three, first consider grouping and short headings. Count node-role colors, not neutral text or connectors. This is an available library, not a requirement to use all five colors. Coral suits actual start/end nodes when they clarify the process; invent no nodes merely to use it. Keep role meanings consistent within the diagram and across candidates. Brand requirements may override tokens. Labels and placement must remain intelligible in grayscale.

When multiple colors encode roles, put a compact legend at the bottom right of every exported diagram: a matching flat-color swatch plus a concise, semantically complete label for each used role, on one line, without a background box. Omit unused roles and a redundant single-role legend. Keep any brief qualification at the bottom left. Prose naming colors or explaining them elsewhere does not replace the legend. Name the actual categories in this diagram; library labels are examples, not compulsory copy. Use two or more words when needed: “Support” alone leaves the reader asking what is supported. Preserve meaning before brevity, and allocate enough legend width instead of forcing one-word labels. Verify swatches and labels against actual node fills in each candidate and SVG/PNG export.

## Ink and one accent

The alternative to role colors, for a figure whose job is to make a case: a README, a launch post, a skill introduction, the opening figure of an article. Readers there ask "what do I get?", not "which kind of step is this?". One figure uses one scheme.

- **Nodes in ink.** All nodes `plain` (near-white fill, thin gray outline, near-black name); the one store or outcome that carries the claim gets `emphasis`. No role legend, because there is one role.
- **Black is what the reader can name or type**: node names, command, file and tool names, row IDs, the outcome value. **Gray is explanation** and every "before" value. Inside one line, black picks out the identifier and gray carries the sentence around it.
- **One accent, for the promise only.** The accent marks the outcome the figure argues for and nothing else: the edge that carries it (`accent` on an edge) and the "after" value on an evidence card. When the accent appears on a third kind of thing, it stops meaning the promise; remove it there.
- **Two-part title.** The claim in black, its consequence in gray (`title`, `title_tail`): "A session grows. The context stays small." / "交付越来越多。上下文一直很小。" The two parts together state the figure's reading goal.

Role colors stay the default for SOPs, handoffs, workflows with methods and checks, and any figure where the reader must tell kinds of nodes apart.

## Evidence cards

A row of one to three cards under the diagram, each a measured before → after with one line of context and its source ID ("274.7 KB → 3.4 KB · Debugging session, 8 outputs. Row g-session-total"). Use them when the claim is quantitative and the numbers are measured; a qualitative judgment stays in the nodes. The before value is gray, the after value the accent. Every card carries evidence like a node. Renderer: `evidence_cards`.

## Emoji and emphasis

Use no emoji by default. Add one restrained marker type to a small selected subset only when it helps identify a meaningful exception, reader entry point or verified takeaway beyond what color and position already convey. Keep its meaning consistent and explain it once if ambiguous. Names and arrows must remain understandable without it. Inspect glyph fallback and spacing.

Record the use/omission rationale in the ledger. If removal loses no information or useful emphasis, omit it. Audience-usefulness marks need evidence; friendliness alone does not justify stars or recommendations. Honor explicit marker requests while preserving a clear meaning.

## Whole-figure rhythm

Compose invisible node, local-group, whole-diagram, footer and header regions; these are layout groups, not extra frames. Give each parent ownership of its padding and gaps. Measure real bounds, balance the body between header and footer, and preserve readable text. For target-size adaptation, uneven whole-figure whitespace or helper integration, use [composition.md](composition.md).

## Geometry, routing and delivery

Define a small spacing scale before layout: a base unit (for example 8), outer padding, node padding, adjacent-node gap, section gap, swatch-to-label gap and legend-item gap. Reuse these tokens across comparable elements and variants; do not position each by eye. Start with compact values and increase only for legibility. Use equal left/right outer padding and equal top/bottom outer padding; when the brief asks for all four to match, use one outer-padding token. Existing approved layouts may retain their content geometry during a local footer fix.

For footers, left-align the left note and right-align the complete legend/right note to the same outer-padding token. Measure actual rendered glyph bounds, not label character counts or fixed-width columns. Pack legend items with an equal small gap from each label's visible end to the next swatch, with no trailing spacer. Keep swatch-to-label gaps consistent too. Check actual visible edge distances after export. The bundled footer helper defaults to 40 units outer/bottom padding, 24 between items and 8 between swatch and label; scale these together with the canvas.

Use a spacing grid. Match edge-to-edge gaps and visible line lengths for comparable adjacent steps, including horizontal versus vertical connections, after endpoint clearances. Use a small hierarchy of standard gaps for phase separation. Long-range calls and loops need not equal short connectors; never add detours merely to equalize lengths.

Align the primary node and its continuation on the same center axis when practical. A straight trunk can carry a rounded side branch; do not offset the continuation merely to force a symmetric fan. For genuine multiple outgoing lines, use a rounded shared trunk or symmetric separate ports. Geometry must preserve verified relationship and timing.

Align horizontal connections with left/right edge centers and vertical ones with top/bottom centers. Leave a consistent visible gap at both ends, including arrow tips and circles (8 SVG units in the playground). Use actual path geometry and retain uniform fills. Use consistent bend treatment and the nearest unobstructed return side: a return from below enters the bottom center. Mirror equivalent folded-row turns; balance the composition instead of leaving an unused corner beside a cramped cluster.

Reserve enough connector space before packing nodes: terminal straight segments must remain long enough to show an arrowhead and its direction after rounding. If clearance consumes the connector, increase node separation or simplify routing rather than squeezing bends into the gap. Inspect arrowheads and dashed calls at the actual fit-to-window size, not only source size; a geometrically valid path is insufficient when its direction disappears.

Prefer short direct routes. Keep lines clear of all text, including timeline descriptions.

## Layering and text hierarchy

Paint order is stacking order: background and zones, then connectors, then connector labels on an opaque paper mask, then nodes. A line therefore never crosses node text, a label is never crossed by a line, and a label can never sit inside a node. Text has three visible ranks: node name (bold, largest), node body, connector label (one size smaller, muted colour, slight letter spacing); anything weaker than a label does not go on the canvas. A connector label sits at the midpoint of the connector's longest straight segment, above a horizontal segment or beside a vertical one on a consistent side, with a 6–10 unit gap to the stroke and at least 12 units from any node edge, never on a bend or at the arrowhead. A relation the legend already names needs no label on a parallel line of the same kind. A note belongs to something: fold it into the node it qualifies, attach it as that node's caption, or put it in the footer; no free-floating text. When a label does not fit: shorten it, move it to the longest segment, change side, drop a duplicate, then move a node; never shrink the type. Custom SVG has no renderer check for this, so measure every label mask against every segment and box before export and refuse to deliver on a hit. Inspect crossings and shared segments for false joins, especially where line meanings differ. Solid arrows show progression; dashed arrows show calls/support. Label only relationships whose meaning remains unclear. A curve must not imply an invented dependency. Reject layouts that add bends without improving understanding.

Use 21:9 for Slack/banner overviews, not every diagram. Expand canvas height before sacrificing readability when the destination allows it; the bundled renderer supports only its documented preset. Keep footers single-line, aligned and unboxed. Provenance, testing limits and rationale live outside the diagram, except for the reading note below. Inspect dense labels, reading order, clipping, contrast, uniform fills, alignment, comparable spacing and legend at intended reading size. Remove anything whose deletion changes no understanding; do not credit an explainer as the original author.

## Reading note

An image that travels alone (a GitHub README, a Slack or social post, a slide exported for forwarding) loses the paragraph that explained it. For those destinations put a **reading note** at the bottom of the image, under a thin rule, at most three lines. In an article or a slide presented live the surrounding text does this job: use the one-line footer and no reading note.

Write it in four moves, in this order, each a sentence or less:

1. **Lead and route.** A bold lead ("Reading the figure." / "读图说明。"), then where to look and what each region says: "Top: … Bottom: …".
2. **The one term a reader will misread**, defined as this figure means it: "'Sandbox' means the output stays in the sandbox, out of the context."
3. **The boundary**: the limit a careful reader would otherwise assume away: "The code runs on your host as your user."
4. **Source, version, date**: where the facts and numbers come from and how numbers were computed: "Median of 5 runs. Source: context-mode 2.0.0-next.20, src/core, checked 2026-11-01."

Skip move 2 or 3 when nothing qualifies. The reading note complements the ledger, which still holds the full sources and omissions. Renderer: `reading_note`.
