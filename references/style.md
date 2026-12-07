# Visual standard

Use this as the series starting style; match an explicit reference when supplied. Keep source meaning separate from visual treatment.

## Shared values and reusable parts

Read [visual-tokens.json](../assets/visual-tokens.json) for the palette (fill, outline, ink), font family, node text sizes, connector rounding/clearance, footer spacing and composition gaps. The renderer consumes these values; reuse them in custom SVG. Values use the preset's 2100×900 coordinate system. Adapt them together for another canvas while checking readability at the destination width. Layout coordinates belong to each figure, not the shared tokens.

Reuse a few parts: node name/body, connector/label, meaningful group boundary, legend and footer. Use flat pale fills, crisp type, restrained organic outlines and gently rounded connectors on white. Keep typography sans-serif, or monospaced names with sans-serif descriptions. Use a small spacing scale for node padding and comparable gaps. Let the content determine the canvas and arrangement.

## Meaning and structure

Classify relationships before drawing:

| Meaning | Visible treatment / preset support |
| --- | --- |
| Progression | Solid arrow; `flow`. A reading order is editorial unless the source establishes sequence. |
| Invocation or supporting method | Place near its owner, with dashed `call`; preserve whether it happens during or after the step. |
| Optional shortcut | `shortcut` above the main route; state the condition that permits skipping. |
| Feedback | Return to the actual re-entry point; preset `feedback` returns from support to main. |
| Dependency, choice or artifact association | Use explicit labels and an appropriate custom structure; the preset has no dedicated edge kind. |

Placement alone proves neither sequence nor parallel execution. Show a join only when outputs actually reunite. Give subprocesses a completion boundary or continuation and any consequential rejection/rework path. Preserve these meanings in the drawing; prose outside it cannot repair false topology.

Group by proximity, alignment and whitespace first. Add a frame only for a real subprocess, ownership or system boundary. Fit it to the relevant nodes and show its entry/exit where applicable. Remove a frame when its removal loses no boundary information.

## Color and emphasis

| Role | Token kind |
| --- | --- |
| Actual input, outcome or workflow boundary | `peach` |
| Main action or execution step | `green` |
| Supporting method, check or evidence | `purple` |
| Background, prerequisite or reference context | `gray` |
| Consequential condition, risk or exception | `yellow` |

Use only the roles needed; preserve meanings across candidates. Brand requirements may override exact colors. Keep labels and placement understandable in grayscale. When multiple colors encode roles, include a compact bottom-right legend with a swatch and a complete category name for every used role. Omit a redundant single-role legend. Keep brief qualifications bottom-left, footers single-line and unboxed, provenance outside the artwork.

Add an icon or marker only when it contributes meaning beyond text, color and position; check glyph fallback. Keep one recognizable main reading path. Use stronger node names and concise descriptions; shorten honestly before reducing type. Preserve conditions that change the reader's next action.

## Geometry and routing

Measure rendered glyph bounds rather than character counts for final alignment. Use consistent padding and comparable edge-to-edge gaps. Align footer visible edges to the same outer margin and pack legend items with equal gaps; the footer helper accepts the shared token options. Use [composition.md](composition.md) for measured header/body/footer balance and canvas adaptation.

Route short, direct connectors through reserved space. Meet node edge centers when practical; leave consistent endpoint clearance, including arrow tips. Preserve enough straight terminal length for visible arrow direction after rounding. Use the nearest unobstructed return side; distinguish crossings from joins. Inspect at the final reading width.

Paint background/groups, connectors, masked connector labels, then nodes. Keep lines clear of text. Put a connector label beside its longest straight segment, consistently above horizontal lines or beside vertical ones, 6–10 units from the stroke and at least 12 units from node edges. Keep labels off bends and arrowheads. Use muted text smaller than node bodies, with an opaque background mask; measure masks against every route and node in custom SVG. Shorten or reposition a label before changing layout. Attach notes to what they qualify or put them in the footer.

The final-export gates in `SKILL.md` apply to every layout. Report measured checks separately from source and visual review.
