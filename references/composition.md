# Whole-figure composition

Organize layout bottom-up: (1) a node's label/value and padding; (2) a meaningful local group with its lines/labels and optional boundary; (3) the complete diagram including calls, returns and annotations; (4) the diagram plus a footer row of note/legend; (5) the whole figure with an optional title/subtitle header. These are measurement groups, not visible enclosing boxes.

Each parent owns its padding, alignment and gaps; do not add both child margins and parent spacing to the same boundary. Use node padding within nodes, node gaps between peers, and section gaps between header, diagram and footer. Apply equal values to equivalent boundaries, not to every distance at every level. Measure text, connections, labels and retained boundaries together so no item falls outside its parent's extent.

Fit the whole figure inside one outer-padding frame, with equal visible left/right and top/bottom edge distances unless an explicit destination dictates otherwise. Pack the header's title and subtitle with a small title gap; keep footer note/legend aligned. Center the diagram in the remaining vertical band between the header's actual bottom and footer's actual top, yielding balanced gaps above and below by default. Do not leave a large header-to-diagram void while squeezing the diagram against its footer. If the body cannot fit with the minimum section gap, reflow, split detail or expand the allowed canvas; preserve font size and the verified relationships.

The optional `composition_layout.js` helper implements this region measurement for `[data-layout-region="header|diagram|footer"]`. Keep node and connector geometry local to the diagram group; move the group together. Missing headers/footers release their space rather than reserving an empty block. Inspect at the actual presentation slot or article width, not only at source resolution.

## Region calculation and defaults

At a 2100×900 reference size, use 40-unit outer/bottom padding, 16 between title and subtitle, a minimum 32-unit header/body/footer section gap, 24 between measured legend items and 8 between swatch and label. Reuse an established node padding/gap scale; these are different levels, not values to make identical. Scale tokens with the target canvas and choose readable type for the final slot.

After text and local geometry settle: measure the header and footer; compute the remaining body band; place the complete body at its midpoint. Check the actual transformed header-to-body and body-to-footer gaps, including arrow labels and any local frame. The measured full figure must fit the outer padding on every side. When a title is supplied by the slide/article, omit the duplicate header and use the released space. The helper returns an error when minimum spacing cannot fit; it must not silently scale text or crop a route. Browser SVG/PNG export must serialize the same final transforms.

For source-only SVG without browser measurement, disclose that optical bounds have not been checked. Geometry checks do not establish whether the composition is pleasant; inspect the rendered target-size image as well.
