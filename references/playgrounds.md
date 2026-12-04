# Visual exploration

## Choose the comparison

| Unresolved decision | Hold fixed | Vary | Useful preview |
| --- | --- | --- | --- |
| Layout | Wording, relationships, palette, type scale, canvas | Positioning, grouping, reading path | 3–4 layouts of the same diagram |
| Color | Geometry, content, type, semantic roles | Equivalent role palettes | Same SVG with palette switches |
| Typography | Content, geometry, palette, nominal type scale | Available type families/combinations | Actual labels, not alphabet specimens |
| Style | Content, topology, palette, typography | Outline, corner and line treatment | Precise, soft, lightly drawn treatments |

When broader style directions need bundled changes, say which attributes changed. Do not call bundles a single-variable experiment. Keep optional content, hidden nodes and external evidence identical across variants. Reflow when a font needs it; label material reflow as another changed variable.

## Build only enough to choose

Use real content and the intended aspect ratio, with equally sized previews and a full-size view. Label alternatives neutrally by difference, not quality. Before presentation, inspect every candidate at the intended reading width: can the reader find the main path, distinguish support from progression and see the promised scope? Reject layouts that pass geometry checks but bury these distinctions. When grouping is unresolved, compare the same content with headings/whitespace against local containment before committing to large frames. Remove a candidate that only adds framing, bends or longer reading paths without adding understanding; do not pad the set after rejection. Keep approved typography and line treatment constant during layout comparisons. Keep a recommended option only as advice, never a preconfirmed preference. Avoid network font requests where available system fonts will do; list fallbacks and inspect the actual render.

One focused round is usually enough to identify a direction. Reuse vector elements and style tokens; do not generate every permutation or high-resolution raster before selection. If interaction is unavailable, send a static comparison sheet. With a clear brief or a local wording fix, skip exploration.

A candidate page is a self-contained local HTML file: the same verified scene in 3–4 variants side by side at equal size, a full-size view of the selected one, one changed variable per tab, neutral labels, and a downloadable selection record. It is a local preview, not a hosted service or a generic graph renderer. Switching the example content explores diagram types; it is not a controlled layout comparison. Keep two typography choices when the other direction has been explicitly rejected; do not pad a comparison to meet a fixed count.

## Selection and preference record

Provide selection, optional like/dislike/edit feedback, and explicit confirmation. Export a small record only if useful to continue the task. Keep it in the existing project; avoid a second preference database.

Record: artifact/use case, variable and candidate IDs, preview clicks vs confirmation, explicit likes/rejections/edits, stated reason or `unknown`, scope, and source of confirmation. This-artifact is the default. A recurring-use-case preference needs confirmation for that context; a stable principle needs explicit generalization or confirmation across separate decisions. Multiple clicks in one session do not qualify as repetition.

Local storage is optional, visible and clearable. No telemetry, remote uploads or silent memory writes. If unavailable, keep the session usable in memory and offer a download. Never claim exported preference data has reached another agent or altered memory until it actually has.

## Verify before sharing

Open the actual page. Exercise tabs, alternatives, selection, feedback, reset and export. Check keyboard focus, the requested viewport, diagram labels and text bounds. Sample connector paths against text bounds, inspect crossings for false joins, verify legend swatches against used roles, compare gaps on equivalent adjacent connections, and check edge-center alignment and visible gaps at both ends; text bounds alone do not catch line/text collisions. Compare scene content/relationship IDs across variants to catch accidental semantic changes. Test the chosen full-size diagram as well as thumbnails. Log checks separately from claims that people will find a design clear; that requires real user feedback.

## Provenance

Inspired by https://deck.zarazhang.com/: the deck shows three rendered style previews before building, opinionated references and font/color/animation playgrounds. The scope rules and controlled comparisons here are this skill's own; they are not a verbatim Zara methodology, and that deck's personal font and color bans are not this skill's defaults.
