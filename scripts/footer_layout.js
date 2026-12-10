/* Measure text before packing a compact, symmetric diagram footer. */
function layoutDiagramFooter(svg, {margin = 40, bottom = 40, itemGap = 24, swatchGap = 8} = {}) {
  const width = svg.viewBox.baseVal.width, height = svg.viewBox.baseVal.height;
  const detached = !svg.isConnected;
  let host;
  if (detached) {
    host = document.createElement('div');
    host.style.cssText = 'position:fixed;left:-20000px;visibility:hidden';
    document.body.append(host);host.append(svg);
  }
  const items = [...svg.querySelectorAll('[data-legend-item]')];
  const widths = items.map(group => {
    group.removeAttribute('transform');
    const swatch = group.querySelector('rect,circle'), text = group.querySelector('text');
    const bounds = swatch.getBBox(), label = text.getBBox();
    const bearing = label.x - Number(text.getAttribute('x'));
    if (swatch.tagName === 'circle') swatch.setAttribute('cx', bounds.width / 2);
    else swatch.setAttribute('x', 0);
    text.setAttribute('x', bounds.width + swatchGap - bearing);
    text.removeAttribute('data-bounds');
    return bounds.width + swatchGap + label.width;
  });
  let x = width - margin - widths.reduce((a,b) => a+b, 0) - Math.max(0, items.length-1)*itemGap;
  items.forEach((group,i) => {group.setAttribute('transform', `translate(${x} 0)`);x += widths[i]+itemGap;});
  const left = svg.querySelector('[data-footer="left"]'), right = svg.querySelector('[data-footer="right"]');
  for (const [text,side] of [[left,'left'],[right,'right']]) {
    if (!text) continue;
    const b=text.getBBox(), old=Number(text.getAttribute('x'));
    text.setAttribute('x', old + (side==='left' ? margin-b.x : width-margin-b.x-b.width));
  }
  /* A reading note sits on the bottom margin; the footer line then sits one item gap above its rule. */
  let floor=height-bottom;
  const note=svg.querySelector('[data-reading-note]');
  if (note) {
    note.removeAttribute('transform');
    const nb=note.getBBox(), ndy=floor-nb.y-nb.height;
    note.setAttribute('transform',`translate(0 ${ndy})`);
    floor=nb.y+ndy-itemGap;
  }
  const all=[left,right,...items].filter(Boolean);
  if (all.length) {
    const dy=floor-Math.max(...all.map(e=>{const b=e.getBBox();return b.y+b.height;}));
    for (const e of all) {
      if(e.tagName==='text')e.setAttribute('y',Number(e.getAttribute('y'))+dy);
      else e.setAttribute('transform',e.getAttribute('transform').replace(/ 0\)$/,` ${dy})`));
    }
  }
  if (host) {svg.remove();host.remove();}
}
