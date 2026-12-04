/* Compose logical regions without drawing extra containers or scaling text. */
function layoutDiagramComposition(svg, {outer = 40, titleGap = 16, sectionGap = 32} = {}) {
  let host;
  if (!svg.isConnected) {
    host=document.createElement('div');
    host.style.cssText='position:fixed;left:-20000px;visibility:hidden';
    document.body.append(host);host.append(svg);
  }
  const header=svg.querySelector('[data-layout-region="header"]');
  const body=svg.querySelector('[data-layout-region="diagram"]');
  const footer=svg.querySelector('[data-layout-region="footer"]');
  const width=svg.viewBox.baseVal.width,height=svg.viewBox.baseVal.height;
  const errors=[];
  if (header) {
    header.removeAttribute('transform');
    const texts=[...header.querySelectorAll('text')];
    let y=outer;
    for (const text of texts) {
      const b=text.getBBox();
      text.removeAttribute('data-bounds');
      text.setAttribute('x',Number(text.getAttribute('x'))+outer-b.x);
      text.setAttribute('y',Number(text.getAttribute('y'))+y-b.y);
      y+=b.height+titleGap;
    }
  }
  function nonempty(region){if(!region)return null;const b=region.getBBox();return b.width||b.height?b:null;}
  const head=nonempty(header),foot=nonempty(footer);
  let metrics={};
  if (!body) errors.push('Missing logical diagram region for composition.');
  if (body) {
    body.removeAttribute('transform');
    const b=body.getBBox(),top=head?head.y+head.height:outer,bottom=foot?foot.y:height-outer;
    const gap=(bottom-top-b.height)/2;
    if (gap < sectionGap) errors.push('Composition is too dense: enlarge/reflow the canvas or reduce secondary detail; do not shrink text.');
    if (b.width>width-2*outer) errors.push('Diagram exceeds the horizontal content region.');
    const dx=width/2-(b.x+b.width/2),dy=top+gap-b.y;
    body.setAttribute('transform',`translate(${dx} ${dy})`);
    metrics={headerToDiagram:gap,diagramToFooter:gap,diagramWidth:b.width,diagramHeight:b.height,outer};
  }
  if (host) {svg.remove();host.remove();}
  return {errors,metrics};
}
