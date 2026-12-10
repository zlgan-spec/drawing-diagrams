#!/usr/bin/env python3
"""Render a bounded workflow scene into flat SVG, PNG and an explicit check report."""
import argparse
import hashlib
import html
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata

W, H = 2100, 900
TOKENS = json.loads((Path(__file__).parents[1]/'assets/visual-tokens.json').read_text())
PALETTE = TOKENS['palette']
LABEL_SIZE, BODY_SIZE = TOKENS['type']['node_label'], TOKENS['type']['node_body']
FONT_FAMILY = TOKENS['font_family']
INK = TOKENS['ink']
CARD_GAP, NOTE_SIZE, NOTE_LINE, ACCENT_GAP = 32, 21, 32, 104


def rounded_route(d, radius=TOKENS['connector']['radius']):
    """Round polyline corners while preserving the original route endpoints."""
    if 'C' in d or 'Q' in d:
        return d
    tokens = re.findall(r'[MLHV]|-?(?:\d+\.?\d*|\.\d+)', d)
    points=[];i=0;x=y=0
    while i < len(tokens):
        op=tokens[i];i+=1
        if op in ('M','L'):
            x,y=float(tokens[i]),float(tokens[i+1]);i+=2
        elif op=='H':x=float(tokens[i]);i+=1
        elif op=='V':y=float(tokens[i]);i+=1
        else:raise ValueError('Unsupported connector command')
        if not points or points[-1] != (x,y):points.append((x,y))
    f=lambda p:f'{p[0]:.3f} {p[1]:.3f}'
    if len(points)<2:raise ValueError('Connector needs two endpoints')
    result=['M '+f(points[0])]
    for a,b,c in zip(points,points[1:],points[2:]):
        ab=math.dist(a,b);bc=math.dist(b,c);r=min(radius,ab*.4,bc*.4)
        before=(b[0]+(a[0]-b[0])*r/ab,b[1]+(a[1]-b[1])*r/ab)
        after=(b[0]+(c[0]-b[0])*r/bc,b[1]+(c[1]-b[1])*r/bc)
        result.extend(['L '+f(before),'Q '+f(b)+' '+f(after)])
    result.append('L '+f(points[-1]))
    return ' '.join(result)


def gapped_route(d, gap=TOKENS['connector']['gap']):
    """Inset endpoints along their tangents, leaving visible space around nodes."""
    commands = [(op, list(map(float, re.findall(r'-?(?:\d+\.?\d*|\.\d+)', raw))))
                for op, raw in re.findall(r'([MLHVQC])([^MLHVQC]*)', d)]
    start = commands[0][1][:]
    ends = [start]
    for op, values in commands[1:]:
        prev = ends[-1]
        ends.append([values[0], prev[1]] if op == 'H' else
                    [prev[0], values[0]] if op == 'V' else values[-2:])
    first, last = commands[1], commands[-1]
    toward = first[1][:2] if first[0] in ('C', 'Q') else ends[1]
    back = last[1][-4:-2] if last[0] in ('C', 'Q') else ends[-2]
    def move(a, b):
        length = math.dist(a, b)
        if not length:
            raise ValueError('Degenerate connector tangent')
        step = min(gap, length * .4)
        return [v + (b[i]-v)*step/length for i,v in enumerate(a)]
    commands[0][1][:] = move(start, toward)
    finish = move(ends[-1], back)
    if last[0] == 'H': last[1][0] = finish[0]
    elif last[0] == 'V': last[1][0] = finish[1]
    else: last[1][-2:] = finish
    return ' '.join(op+' '+' '.join(f'{v:.3f}' for v in values) for op,values in commands)


def split_tail(d, tail=16):
    """Split a straight-ending route into (body, last `tail` units): a dashed body may end on a
    gap, so the arrowhead rides on a short solid stub instead of floating."""
    commands = [(op, list(map(float, re.findall(r'-?(?:\d+\.?\d*|\.\d+)', raw))))
                for op, raw in re.findall(r'([MLHVQC])([^MLHVQC]*)', d)]
    if commands[-1][0] not in ('L','H','V') or len(commands) < 2:
        return d, None
    pts=[commands[0][1][:2]]
    for op,v in commands[1:]:
        prev=pts[-1]
        pts.append([v[0],prev[1]] if op=='H' else [prev[0],v[0]] if op=='V' else v[-2:])
    a,b=pts[-2],pts[-1]; length=math.dist(a,b)
    if length <= tail*1.5:
        return d, None
    cut=[b[i]+(a[i]-b[i])*tail/length for i in range(2)]
    body=commands[:-1]+[('L',cut)]
    body_d=' '.join(op+' '+' '.join(f'{v:.3f}' for v in values) for op,values in body)
    stub_d=f"M {cut[0]:.3f} {cut[1]:.3f} L {b[0]:.3f} {b[1]:.3f}"
    return body_d, stub_d


def soft_rect(x,y,w,h,pill=False):
    """A single clean outline with a tiny organic bow, not a raster texture."""
    r=min(15,w/4,h/4) if not pill else min(w,h)/2
    bow=.65 if not pill else 0
    return (f'M {x+r} {y} C {x+w*.35} {y-bow} {x+w*.7} {y+bow} {x+w-r} {y}'
            f' Q {x+w} {y} {x+w} {y+r}'
            f' C {x+w+bow} {y+h*.35} {x+w-bow} {y+h*.7} {x+w} {y+h-r}'
            f' Q {x+w} {y+h} {x+w-r} {y+h}'
            f' C {x+w*.7} {y+h+bow} {x+w*.35} {y+h-bow} {x+r} {y+h}'
            f' Q {x} {y+h} {x} {y+h-r}'
            f' C {x-bow} {y+h*.7} {x+bow} {y+h*.35} {x} {y+r}'
            f' Q {x} {y} {x+r} {y} Z')


def route_points(d):
    """Corner points of an M/H/V polyline, before rounding."""
    points=[];x=y=0
    for op,raw in re.findall(r'([MHV])([^MHV]*)',d):
        v=list(map(float,raw.split()))
        if op=='M':x,y=v
        elif op=='H':x=v[0]
        else:y=v[0]
        points.append((x,y))
    return points


def hugging(points, boxes, skip, clear):
    """Id of a node that a straight segment crosses or runs beside closer than `clear`, else None.
    Nodes in `skip` are the segment's own endpoints. A line through a node, or running beside its
    outline, reads as part of that node; crossing another connector at a right angle stays readable."""
    for (x1,y1),(x2,y2) in zip(points,points[1:]):
        for nid,(bx,by,bw,bh) in boxes.items():
            if nid in skip:
                continue
            if x1==x2 and min(y1,y2) < by+bh and max(y1,y2) > by and bx-clear < x1 < bx+bw+clear:
                return nid
            if y1==y2 and min(x1,x2) < bx+bw and max(x1,x2) > bx and by-clear < y1 < by+bh+clear:
                return nid
    return None


def units(s):
    return sum(1 if unicodedata.east_asian_width(c) in 'WF' else .55 for c in s)


def wrap(s, width, size):
    result = []
    for paragraph in s.split('\n'):
        words = list(paragraph) if ' ' not in paragraph and units(paragraph)*size > width else paragraph.split()
        line = ''
        for word in words:
            join = '' if len(word) == 1 and unicodedata.east_asian_width(word) in 'WF' else ' '
            candidate = (line + join + word).strip()
            if line and units(candidate)*size > width:
                result.append(line)
                line = word
            else:
                line = candidate
        result.append(line)
    return result


def wrap_prose(s, width, size):
    """Wrap running prose: CJK characters break anywhere, Latin words and identifiers stay whole."""
    tokens=re.findall(r'[\u2e80-\u9fff\u3000-\u303f\uff00-\uffef]|[^\s\u2e80-\u9fff\u3000-\u303f\uff00-\uffef]+|\s+',s)
    lines,line=[],''
    for t in tokens:
        if line and not t.isspace() and units((line+t).rstrip())*size > width:
            lines.append(line.rstrip()); line=t
        elif t.isspace():
            line+=' ' if line else ''
        else:
            line+=t
    return lines+[line.rstrip()] if line.strip() else lines


def validate(scene):
    if not isinstance(scene.get('title'), str) or not scene['title'].strip():
        raise ValueError('Provide a nonempty title.')
    nodes, edges, sources = scene['nodes'], scene['edges'], scene['sources']
    if 'show_header' in scene and not isinstance(scene['show_header'],bool):
        raise ValueError('show_header must be a boolean.')
    legends = scene.get('legend_labels', {})
    if not isinstance(legends, dict) or any(k not in PALETTE or not isinstance(v,str) or not v.strip() for k,v in legends.items()):
        raise ValueError('legend_labels must map supported color kinds to nonempty text.')
    text_field = lambda v: isinstance(v,str) and v.strip()
    for k in ('title_tail','alt'):
        if k in scene and not text_field(scene[k]):
            raise ValueError(k+' must be nonempty text.')
    rows = scene.get('row_labels', {})
    if not isinstance(rows, dict) or any(k not in ('main','support') or not text_field(v) for k,v in rows.items()):
        raise ValueError('row_labels maps "main" and/or "support" to nonempty text.')
    note = scene.get('reading_note')
    if note is not None and (not isinstance(note,dict) or set(note) != {'lead','body'} or not all(text_field(v) for v in note.values())):
        raise ValueError('reading_note needs a nonempty "lead" and "body".')
    cards = scene.get('evidence_cards', [])
    if not isinstance(cards,list) or len(cards) > 3 or any(not isinstance(c,dict) or not all(text_field(c.get(k)) for k in ('before','after','note')) for c in cards):
        raise ValueError('evidence_cards holds 1–3 cards, each with nonempty before, after and note.')

    ids = [n['id'] for n in nodes]
    if len(set(ids)) != len(ids):
        raise ValueError('Duplicate node IDs.')
    main = [n for n in nodes if n['row'] == 'main']
    support = [n for n in nodes if n['row'] == 'support']
    if len(main)+len(support) != len(nodes):
        raise ValueError('row must be main or support.')
    if not 2 <= len(main) <= 8 or len(support) > 5:
        raise ValueError('This preset fits 2–8 main nodes and up to 5 supports. Reduce scope or use a different layout.')
    if not all(isinstance(v, str) and v.strip() for v in sources.values()):
        raise ValueError('Each source needs a nonempty locator or excerpt.')
    for item in nodes+edges+cards:
        ev = item.get('evidence', [])
        if not ev or any(e not in sources for e in ev):
            raise ValueError('Every node, relationship and evidence card needs valid evidence IDs.')
    for item in nodes+edges:
        for flag in ('emphasis','accent'):
            if flag in item and not isinstance(item[flag],bool):
                raise ValueError(flag+' must be a boolean.')
    for n in nodes:
        if n.get('kind', 'green') not in PALETTE or not n.get('label'):
            raise ValueError('Nodes need a label and a supported color kind.')
        if not .3 <= n.get('weight', 1) <= 4:
            raise ValueError('Node weight must be between .3 and 4.')
    seen = set()
    for e in edges:
        a,b,k = e['from'],e['to'],e['kind']
        if a not in ids or b not in ids or a == b:
            raise ValueError('Edges must join two distinct existing nodes.')
        if k not in ('flow','call','shortcut','feedback') or (a,b,k) in seen:
            raise ValueError('Invalid or duplicate edge.')
        seen.add((a,b,k))
        ai, bi = ids.index(a), ids.index(b)
        if k=='shortcut' and (nodes[ai]['row'] != 'main' or nodes[bi]['row'] != 'main'):
            raise ValueError('Flow/shortcut edges must join main nodes.')
    connected = {e[x] for e in edges for x in ('from','to')}
    if set(ids)-connected:
        raise ValueError('Unconnected nodes; connect them or remove them from this workflow.')
    return main,support


def svg_scene(scene):
    main,support = validate(scene)
    elements,boxes = [],{}
    prefix="cw-"+hashlib.sha1(json.dumps(scene,sort_keys=True,ensure_ascii=False).encode()).hexdigest()[:10]
    bounds = {}
    def text(x,y,s,size=25,bold=False,anchor='middle',color='#202020',limit=None):
        attr = ''
        if limit:
            attr = ' data-bounds="'+' '.join(map(str,limit))+'"'
        elements.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{700 if bold else 400}" text-anchor="{anchor}" fill="{color}"{attr}>{html.escape(s)}</text>')
    def path(d,dashed=False,accent=False):
        d=gapped_route(rounded_route(d))
        color,width,marker=(INK['accent'],'2.4','arrow-accent') if accent else ('#858585','1.6','arrow')
        stroke=f'fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"'
        if dashed:
            body,stub=split_tail(d)
            if stub is None:
                elements.append(f'<path class="connector" d="{d}" {stroke} stroke-dasharray="8 7" marker-end="url(#{marker})"/>')
                return
            elements.append(f'<path class="connector" d="{body}" {stroke} stroke-dasharray="8 7"/>')
            elements.append(f'<path class="connector" d="{stub}" {stroke} marker-end="url(#{marker})"/>')
        else:
            elements.append(f'<path class="connector" d="{d}" {stroke} marker-end="url(#{marker})"/>')
    def node(n,x,y,w,h):
        boxes[n['id']] = (x,y,w,h)
    # Layout bands (y, in a 2100x900 canvas): shortcut arc 250 | main row 280..470 (pill 315..435)
    # | feedback entry 500 | elbow bands 516..580 | support row 600..770 | feedback return 790.
    CLEAR = 16   # a connector never runs closer than this to a node it does not join
    gap = 40   # 8 gap + shaft + 8 gap: at 28 the shaft was 12 units, shorter than the arrowhead
    main_ids=[n['id'] for n in main]; sup_ids={n['id'] for n in support}
    # An accent flow between neighbours gets a wider gap, so its arrow reads at a glance and an
    # optional label fits above it at least 12 units from both nodes.
    gaps=[gap]*(len(main)-1)
    for e in scene['edges']:
        if e['kind']=='flow' and e.get('accent') and e['from'] in main_ids and e['to'] in main_ids:
            i=main_ids.index(e['from'])
            if main_ids[i+1:i+2]==[e['to']]:
                gaps[i]=max(ACCENT_GAP,units(e.get('label',''))*20+24)
    def layout(left):
        """Place nodes. `left` is 45 normally; it grows when a feedback return needs its own lane
        beside the diagram, so that lane never runs along a node edge."""
        boxes.clear()
        usable = W-left-45-sum(gaps)
        total = sum(n.get('weight',1) for n in main)
        x = left
        for i,n in enumerate(main):
            w = usable*n.get('weight',1)/total
            node(n,x,315 if n.get('pill') else 280,w,120 if n.get('pill') else 190)
            x += w+(gaps[i] if i < len(gaps) else 0)
        if not support:
            return
        # A support sits in the slot under the main node that calls it (straight vertical line);
        # when that slot is taken it moves to the next free slot to the right and is reached by a
        # right-angle elbow. Width shrinks to fit between neighbours; height allows three body lines.
        slots=[boxes[i][0]+boxes[i][2]/2 for i in main_ids]
        caller={}
        for e in scene['edges']:
            if e.get('kind') in ('call','flow') and e['from'] in main_ids and e['to'] in sup_ids:
                caller.setdefault(e['to'], e['from'])
        per_caller={}
        for e in scene['edges']:
            if e.get('kind')=='call' and e['from'] in main_ids: per_caller[e['from']]=per_caller.get(e['from'],0)+1
        for c,v in per_caller.items():
            if v>2: raise ValueError(f'{c} calls {v} supports; merge related supports into one node (two lines) so its calls stay readable.')
        used=set(); slot_of={}
        for n in support:
            c=caller.get(n['id']); start=main_ids.index(c) if c else 0
            k=next((k for k in range(start,len(slots)) if k not in used),None)
            if k is None: raise ValueError(f"No free slot under or right of {c or 'the first main node'} for support {n['id']}; reorder or merge supports.")
            used.add(k); slot_of[n['id']]=k
        order=sorted(support,key=lambda n:slot_of[n['id']])
        centers=[slots[slot_of[n['id']]] for n in order]
        for j,n in enumerate(order):
            cx=centers[j]; lim=330
            if j: lim=min(lim,(cx-centers[j-1])-20)
            if j<len(order)-1: lim=min(lim,(centers[j+1]-cx)-20)
            sw=max(140,min(330,lim)); sw=min(sw,2*(cx-left+1),2*(W-44-cx))   # keep the stroke inside the outer padding
            node(n,cx-sw/2,600,sw,170)
    def bottom_drops():
        found={}   # caller id -> targets leaving its bottom edge, in edge order
        for e in scene['edges']:
            if e.get('kind') in ('call','flow') and e['from'] in boxes and e['to'] in boxes and boxes[e['to']][1]>boxes[e['from']][1]+100:
                found.setdefault(e['from'],[]).append(e['to'])
        return found
    def drop_ports(found):
        ports=[]
        for src,outs in found.items():
            x,y,w,h=boxes[src]; n=len(outs)
            ports+=[x+w*k/(n+1) for k in range(1,n+1)] if n>1 else [x+w/2]
        return ports
    def feedback_lane(dst,ports):
        """x of the vertical that carries a return up to `dst`: straight under its bottom centre when
        that column is free, else the nearest column clear of every support and call line."""
        tx=boxes[dst][0]+boxes[dst][2]/2
        cands=[tx,left-2*CLEAR]+[v for i in sup_ids for v in (boxes[i][0]-2*CLEAR,boxes[i][0]+boxes[i][2]+2*CLEAR)]
        def clear(lx):
            if not 45 <= lx <= W-45: return False
            if any(boxes[i][0]-CLEAR < lx < boxes[i][0]+boxes[i][2]+CLEAR for i in sup_ids): return False
            return all(abs(lx-p) >= CLEAR for p in ports)
        ok=[v for v in cands if clear(v)]
        return min(ok,key=lambda v:abs(v-tx)) if ok else None
    feedbacks=[e for e in scene['edges'] if e['kind']=='feedback']
    left=45; layout(left); drops=bottom_drops()
    if any(feedback_lane(e['to'],drop_ports(drops)) is None for e in feedbacks):
        left=45+3*CLEAR; layout(left); drops=bottom_drops()   # open a lane beside the diagram
    ports=drop_ports(drops)
    elbow_count=[0]
    def drop_route(src,dst):
        """Main node -> support. Each connector leaving one bottom edge gets its own port at
        w*k/(N+1) (no shared start point). If that port is above the target's top edge the line
        drops straight; otherwise it goes down to a staggered band, across, and down into the
        target at a port offset from its centre, so an elbow descent never overlaps a straight drop."""
        x,y,w,h=boxes[src]; a,b,c,d=boxes[dst]
        outs=drops.get(src,[dst]); n=len(outs); k=outs.index(dst)+1
        sx=x+w*k/(n+1) if n>1 else x+w/2
        if a+20 <= sx <= a+c-20: return f'M {sx} {y+h} V {b}'
        band=516+16*elbow_count[0]; elbow_count[0]+=1
        if band>580: raise ValueError('Too many elbow calls; align supports under their callers or merge them.')
        tx=a+c/2; port=tx-40 if tx>sx else tx+40
        return f'M {sx} {y+h} V {band} H {port} V {b}'
    raw_routes=[]
    def route(e,d,dashed=False):
        raw_routes.append((e,d)); path(d,dashed,e.get('accent',False))
    elements.append('<g data-layout-region="diagram">')
    # Routes are behind nodes. Local bends stay inside the reserved connector bands.
    for e in scene['edges']:
        x,y,w,h = boxes[e['from']]; a,b,c,d = boxes[e['to']]
        k=e['kind']
        if k=='flow':

            if abs((y+h/2)-(b+d/2)) < 1:
                if a <= x: raise ValueError('Flow must move left to right; use feedback for returns.')
                route(e,f'M {x+w} {y+h/2} H {a}')
                if e.get('accent') and e.get('label'):
                    elements.append(f'<text x="{(x+w+a)/2}" y="{y+h/2-14}" font-size="20" text-anchor="middle" fill="{INK["accent"]}" data-bounds="{x+w+8} {y+h/2-40} {a-x-w-16} 32">{html.escape(e["label"])}</text>')
            else:
                route(e,drop_route(e['from'],e['to']))
        elif k=='shortcut':
            path(f'M {x+w/2} {y} C {x+w/2} 250 {a+c/2} 250 {a+c/2} {b}',accent=e.get('accent',False))
            if e.get('label'):text((x+w/2+a+c/2)/2,240,e['label'],23)
        elif k=='call':
            route(e,drop_route(e['from'],e['to']),True)
        else:
            if y < b:
                raise ValueError('Feedback must return from support to main.')
            lane=feedback_lane(e['to'],ports); tx=a+c/2
            if lane is None:
                raise ValueError(f"No clear lane for the return to {e['to']}; reorder or merge supports.")
            if abs(lane-tx) < 1:
                route(e,f'M {x+w/2} {y+h} V 790 H {tx} V {b+d}')
            else:
                route(e,f'M {x+w/2} {y+h} V 790 H {lane} V 500 H {tx} V {b+d}')
    # Row labels sit above each row's first node; a connector must not cross one.
    label_boxes={}
    for row,label in scene.get('row_labels',{}).items():
        ids=[n['id'] for n in (main if row=='main' else support)]
        if not ids:
            raise ValueError(f'row_labels names the {row} row, which has no nodes.')
        lw=units(label)*20*1.1+8
        bx,by,bw,bh=min((boxes[i] for i in ids),key=lambda b:b[0])
        if row=='support' and bx-24-lw >= left:
            # Beside the row's first node, vertically centred, so the heading stays next to what it names.
            ex=bx-24
            label_boxes['row label '+row]=(ex-lw,by+bh/2-17,lw,26)
            elements.append(f'<text x="{ex}" y="{by+bh/2+7}" font-size="20" letter-spacing="0.8" text-anchor="end" fill="{INK["muted"]}" data-bounds="{ex-lw-40} {by+bh/2-24} {lw+44} 36">{html.escape(label)}</text>')
            continue
        lx=left; top=min(boxes[i][1] for i in ids)   # above the row, on the content edge, like a column heading
        label_boxes['row label '+row]=(lx,top-36,lw,26)
        elements.append(f'<text x="{lx}" y="{top-15}" font-size="20" letter-spacing="0.8" text-anchor="start" fill="{INK["muted"]}" data-bounds="{lx-4} {top-42} {lw+40} 36">{html.escape(label)}</text>')
    for e,d in raw_routes:
        near=hugging(route_points(d),{**boxes,**label_boxes},{e['from'],e['to']},CLEAR)
        if near:
            fix="shorten the row label or drop the support row's label" if near.startswith('row label') else 'reorder or merge supports'
            raise ValueError(f"Connector {e['from']} -> {e['to']} runs within {CLEAR} units of {near}; {fix}.")
    for e in scene['edges']:
        if e['kind']=='shortcut' and 'row label main' in label_boxes:
            lx,ly,lw,lh=label_boxes['row label main']
            ends=[boxes[e[k]][0]+boxes[e[k]][2]/2 for k in ('from','to')]   # the arc rises to y=250 between its ends
            if min(ends)-CLEAR < lx+lw and lx < max(ends)+CLEAR:
                raise ValueError(f"Shortcut {e['from']} -> {e['to']} arcs through the main row label; shorten the label.")
    for n in scene['nodes']:
        x,y,w,h=boxes[n['id']]
        fill,stroke,ink=PALETTE[n.get('kind','green')]
        outline=f'stroke="{INK["emphasis"]}" stroke-width="2.6"' if n.get('emphasis') else f'stroke="{stroke}" stroke-width="1.3"'
        elements.append(f'<path d="{soft_rect(x,y,w,h,n.get("pill",False))}" fill="{fill}" {outline} stroke-linejoin="round"/>')
        if n.get('sections'):
            sections = n['sections']
            sh = h/len(sections)
            for i, section in enumerate(sections):
                label_lines = wrap(section['label'],w-32,LABEL_SIZE)
                value_lines = wrap(section['value'],w-32,BODY_SIZE) if section.get('value') else []
                used = len(label_lines)*35+len(value_lines)*29
                if used > sh-12:
                    raise ValueError('Section text too long in '+n['id'])
                yy=y+i*sh+(sh-used)/2+28
                for ss in label_lines:
                    text(x+w/2,yy,ss,LABEL_SIZE,True,color=ink,limit=(x+12,y+i*sh+3,w-24,sh-6));yy+=35
                for ss in value_lines:
                    text(x+w/2,yy,ss,BODY_SIZE,limit=(x+12,y+i*sh+3,w-24,sh-6));yy+=29
                if i:
                    elements.append(f'<path d="M {x+18} {y+i*sh} H {x+w-18}" stroke="#b0b8a1" stroke-width="1"/>')
            continue
        labels=wrap(n['label'],w-32,LABEL_SIZE)
        body=wrap(n.get('value',''),w-32,BODY_SIZE) if n.get('value') else []
        used=len(labels)*35+(14 if body else 0)+len(body)*29
        if used > h-24:
            raise ValueError(f'Too much text in {n["id"]}; shorten text, increase its weight or reduce scope.')
        yy=y+(h-used)/2+29
        for s in labels:
            text(x+w/2,yy,s,LABEL_SIZE,True,color=ink,limit=(x+12,y+8,w-24,h-16));yy+=35
        yy+=9
        for s in body:
            text(x+w/2,yy,s,BODY_SIZE,limit=(x+12,y+8,w-24,h-16));yy+=29
    # Evidence cards: a row of measured before -> after under the diagram, each with its source.
    content_bottom=790
    cards=scene.get('evidence_cards',[])
    if cards:
        below=max(max(b[1]+b[3] for b in boxes.values()),790 if feedbacks else 0)
        cy=below+56; n=len(cards)
        cw=min(620,(W-90-CARD_GAP*(n-1))/n); cx=(W-n*cw-(n-1)*CARD_GAP)/2
        CARD_H=98+30*max(len(wrap_prose(c['note'],cw-48,22)) for c in cards)
        for c in cards:
            head=c['before']+'  →  '+c['after']
            if units(head)*34 > cw-48:
                raise ValueError(f"Evidence card {c['after']!r} is too wide; shorten its values or use fewer cards.")
            note_lines=wrap_prose(c['note'],cw-48,22)
            if len(note_lines)>2:
                raise ValueError(f"Evidence card note is longer than two lines: {c['note'][:30]}")
            fill,stroke,_=PALETTE['plain']
            elements.append(f'<path d="{soft_rect(cx,cy,cw,CARD_H)}" fill="{fill}" stroke="{stroke}" stroke-width="1.3" stroke-linejoin="round"/>')
            elements.append(f'<text x="{cx+24}" y="{cy+56}" font-size="34" text-anchor="start" fill="{INK["muted"]}" data-bounds="{cx+12} {cy+8} {cw-24} {CARD_H-16}">{html.escape(c["before"])}  →  <tspan font-weight="700" fill="{INK["accent"]}">{html.escape(c["after"])}</tspan></text>')
            yy=cy+98
            for line in note_lines:
                text(cx+24,yy,line,22,anchor='start',limit=(cx+12,cy+8,cw-24,CARD_H-16));yy+=30
            cx+=cw+CARD_GAP
        content_bottom=cy+CARD_H
    # The canvas grows below the 900-unit preset for cards and a reading note; text never shrinks.
    note=scene.get('reading_note')
    note_lines=wrap_prose(note['lead']+' '+note['body'],W-120,NOTE_SIZE) if note else []
    if len(note_lines)>3:
        raise ValueError('Reading note runs past three lines; cut it to the four moves in style.md.')
    note_h=(24+len(note_lines)*NOTE_LINE) if note else 0
    body_top=min([b[1] for b in boxes.values()]+[b[1] for b in label_boxes.values()]+([230] if any(e['kind']=='shortcut' for e in scene['edges']) else []))
    body_bottom=max([b[1]+b[3] for b in boxes.values()]+[content_bottom if cards else 0]+([792] if feedbacks else []))
    header_h=(52+(48 if scene.get('subtitle') else 0)) if scene.get('show_header',True) else 0
    used_kinds={n.get('kind','green') for n in scene['nodes']}
    footer_h=(30 if scene.get('footer_left') or scene.get('footer_right') or len(used_kinds)>1 else 0)+(60 if scene.get('footer_right') and len(used_kinds)>1 else 0)
    section=TOKENS['composition']['sectionGap']+24
    H=900 if not (cards or note) else max(900,math.ceil(2*TOKENS['composition']['outer']+header_h+section+(body_bottom-body_top)+section+footer_h+(24 if footer_h and note else 0)+note_h))
    title_sep='' if unicodedata.east_asian_width(scene['title'].rstrip()[-1]) in 'WF' else ' '
    elements.append('</g><g data-layout-region="header">')
    if scene.get('show_header',True):
        tail=f'<tspan fill="{INK["muted"]}">{title_sep}{html.escape(scene["title_tail"])}</tspan>' if scene.get('title_tail') else ''
        elements.append(f'<text x="50" y="66" font-size="42" font-weight="700" text-anchor="start" fill="#202020" data-bounds="40 15 2020 70">{html.escape(scene["title"])}{tail}</text>')
        if scene.get('subtitle'):text(50,110,scene['subtitle'],27,anchor='start',limit=(40,80,2020,45))
    elements.append('</g><g data-layout-region="footer">')
    note_top=H-40-note_h
    FY=note_top-24 if note else H-35
    # Footers never get a background badge.
    if scene.get('footer_left'):
        text(40,FY,scene['footer_left'],23,anchor='start',limit=(30,FY-40,990,60))
        elements[-1]=elements[-1].replace('<text ', '<text data-footer="left" ')
    if scene.get('footer_right'):
        text(2060,FY,scene['footer_right'],23,anchor='end',limit=(1080,FY-40,990,60))
        elements[-1]=elements[-1].replace('<text ', '<text data-footer="right" ')
    used = [kind for kind in PALETTE if any(n.get('kind', 'green') == kind for n in scene['nodes'])]
    if len(used) > 1:
        labels = {'green':'Workflow steps', 'purple':'Methods, checks & evidence',
                  'peach':'Start / end', 'gray':'Background context', 'yellow':'Conditions & risks', 'plain':'Steps'}
        labels.update(scene.get('legend_labels', {}))
        widths = {kind: units(labels[kind])*20+64 for kind in used}
        x = 2060-sum(widths.values())
        left_end = 40+units(scene.get('footer_left',''))*23
        if x < left_end+32 and not scene.get('footer_right'):
            raise ValueError('Footer note and legend do not fit on one line; shorten footer_left or the legend labels (the footer stays single-line and aligned).')
        legend_y = FY-60 if scene.get('footer_right') else FY   # above an explicit right note only
        for kind in used:
            fill,stroke,_ = PALETTE[kind]
            elements.append(f'<g data-legend-item="{kind}">')
            elements.append(f'<rect data-legend="{kind}" x="{x}" y="{legend_y-16}" width="18" height="18" rx="4" fill="{fill}" stroke="{stroke}"/>')
            text(x+28,legend_y,labels[kind],20,anchor='start',limit=(x+24,legend_y-22,widths[kind]-42,32))
            elements.append('</g>')
            x += widths[kind]
    if note:
        elements.append(f'<g data-reading-note=""><path d="M 40 {note_top} H {W-40}" stroke="#e1e3e6" stroke-width="1.5"/>')
        yy=note_top+24+NOTE_SIZE
        for i,line in enumerate(note_lines):
            body=html.escape(line)
            if i==0 and line.startswith(note['lead']):
                body=f'<tspan font-weight="700" fill="#202020">{html.escape(note["lead"])}</tspan>'+html.escape(line[len(note['lead']):])
            elements.append(f'<text x="40" y="{yy}" font-size="{NOTE_SIZE}" text-anchor="start" fill="{INK["muted"]}">{body}</text>')
            yy+=NOTE_LINE
        elements.append('</g>')
    elements.append('</g>')
    full_title=scene['title']+(title_sep+scene['title_tail'] if scene.get('title_tail') else '')
    accessible='<title id="'+prefix+'-title">'+html.escape(full_title)+'</title><desc id="'+prefix+'-desc">'+html.escape(scene.get('alt') or scene.get('description') or scene.get('subtitle') or 'Selected relationships and outcomes; see the accompanying source ledger for scope.')+'</desc>'
    marker=lambda mid,color:f'<marker id="{mid}" markerWidth="12" markerHeight="9" refX="11" refY="4.5" orient="auto" markerUnits="userSpaceOnUse"><polygon points="0 0, 12 4.5, 0 9" fill="{color}"/></marker>'
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="' + FONT_FAMILY + '"><defs>'+marker('arrow','#858585')+marker('arrow-accent',INK['accent'])+f'</defs><rect width="{W}" height="{H}" fill="white"/>'+''.join(elements)+'</svg>'
    svg=svg.replace('font-family="' + FONT_FAMILY + '">','font-family="' + FONT_FAMILY + '" role="img" aria-labelledby="'+prefix+'-title '+prefix+'-desc">'+accessible,1)
    for mid in ('arrow-accent','arrow'):
        svg=svg.replace(f'id="{mid}"',f'id="{prefix}-{mid}"').replace(f'url(#{mid})',f'url(#{prefix}-{mid})')
    return svg

CHECK_JS = '<script>'+Path(__file__).with_name('footer_layout.js').read_text()+Path(__file__).with_name('composition_layout.js').read_text()+'''

(async()=>{await document.fonts.ready;layoutDiagramFooter(document.querySelector('svg'), '''+json.dumps(TOKENS['footer'])+''');const composition=layoutDiagramComposition(document.querySelector('svg'), '''+json.dumps(TOKENS['composition'])+''');const errors=[...composition.errors];
for(const e of document.querySelectorAll('text[data-bounds]')){
const [x,y,w,h]=e.dataset.bounds.split(' ').map(Number), b=e.getBBox();
if(b.x<x-1||b.y<y-1||b.x+b.width>x+w+1||b.y+b.height>y+h+1)errors.push('Text overflow: '+e.textContent);
}
function box(e){const b=e.getBBox(),m=e.ownerSVGElement.getCTM().inverse().multiply(e.getCTM()),p=new DOMPoint(b.x,b.y).matrixTransform(m),q=new DOMPoint(b.x+b.width,b.y+b.height).matrixTransform(m);return {x:p.x,y:p.y,width:q.x-p.x,height:q.y-p.y};}
const ts=[...document.querySelectorAll('text')];
for(const e of ts){const b=box(e);const vb=document.querySelector('svg').viewBox.baseVal;if(b.x<0||b.y<0||b.x+b.width>vb.width||b.y+b.height>vb.height)errors.push('Text outside canvas: '+e.textContent);}
for(let i=0;i<ts.length;i++)for(let j=i+1;j<ts.length;j++){
let a=box(ts[i]),b=box(ts[j]);
if(a.width&&b.width&&Math.min(a.x+a.width,b.x+b.width)-Math.max(a.x,b.x)>2&&Math.min(a.y+a.height,b.y+b.height)-Math.max(a.y,b.y)>2)errors.push('Text collision: '+ts[i].textContent+' / '+ts[j].textContent);
}
const saved=document.createElement('pre');saved.id='rendered-svg';saved.style.display='none';saved.textContent=new XMLSerializer().serializeToString(document.querySelector('svg'));document.body.append(saved);
const p=document.createElement('pre');p.id='render-report';p.style.display='none';p.textContent=JSON.stringify({browser_checks:true,composition:composition.metrics,errors});document.body.append(p);
})();</script>'''


def browser_path(explicit):
    if explicit:
        return explicit
    for p in [os.environ.get('CHROME_BIN'),shutil.which('chromium'),shutil.which('chromium-browser'),shutil.which('google-chrome'),'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome']:
        if p and Path(p).is_file():return p
    return None


def run():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('scene',type=Path);ap.add_argument('--out',required=True,type=Path)
    ap.add_argument('--browser');ap.add_argument('--svg-only',action='store_true')
    a=ap.parse_args();scene=json.loads(a.scene.read_text());svg=svg_scene(scene)
    height=int(re.search(r'viewBox="0 0 \d+ (\d+)"',svg)[1])
    a.out.parent.mkdir(parents=True,exist_ok=True)
    paths={k:a.out.with_suffix('.'+k) for k in ('svg','png','report.json','alt.txt')}
    # Never silently replace an earlier deliverable.
    if any(p.exists() for p in paths.values()):raise ValueError('Output exists; choose a new output stem.')
    paths['svg'].write_text(svg)
    report={'source_coverage':True,'semantic_accuracy':'requires source review','browser_checks':False,'visual_review':'required','errors':[],'warnings':[]}
    if scene.get('alt'):paths['alt.txt'].write_text(scene['alt']+'\n')
    else:report['warnings'].append('No alt text: add `alt` (the claim and key numbers) before the image leaves as a file or link.')
    if not a.svg_only:
        chrome=browser_path(a.browser)
        if not chrome:raise ValueError('SVG written. Chrome/Chromium missing; PNG and browser checks not run. Use --browser or explicitly request --svg-only.')
        with tempfile.TemporaryDirectory(prefix='drawing-diagrams-') as tmp:
            page=Path(tmp)/'diagram.html'
            page.write_text('<!doctype html><meta charset="utf-8"><style>html,body{margin:0;width:2100px;height:'+str(height)+'px;overflow:hidden}</style>'+svg+CHECK_JS)
            cmd=[chrome,'--headless','--disable-gpu','--hide-scrollbars','--force-device-scale-factor=2','--window-size=2100,'+str(height),'--virtual-time-budget=1000','--user-data-dir='+tmp+'/profile','--screenshot='+str(paths['png'].resolve()),'--dump-dom',page.as_uri()]
            result=subprocess.run(cmd,capture_output=True,text=True,timeout=50)
            m=re.search(r'<pre id="render-report"[^>]*>(.*?)</pre>',result.stdout,re.S)
            if result.returncode or not m or not paths['png'].exists():raise ValueError('Browser rendering failed: '+result.stderr[-800:])
            report.update(json.loads(html.unescape(m[1])))
            final_svg=re.search(r'<pre id="rendered-svg"[^>]*>(.*?)</pre>',result.stdout,re.S)
            if not final_svg:raise ValueError('Final footer geometry was not serialized.')
            paths['svg'].write_text(html.unescape(final_svg[1]))
    paths['report.json'].write_text(json.dumps(report,ensure_ascii=False,indent=2))
    print(json.dumps({'files':{k:str(v) for k,v in paths.items() if v.exists()},'checks':report},ensure_ascii=False))
    return 1 if report['errors'] else 0


if __name__=='__main__':
    try:sys.exit(run())
    except KeyError as e:
        print('ERROR: scene is missing field '+str(e),file=sys.stderr);sys.exit(2)
    except FileNotFoundError as e:
        print('ERROR: file not found: '+str(e.filename or e),file=sys.stderr);sys.exit(2)
    except (ValueError,TypeError,subprocess.TimeoutExpired) as e:
        print('ERROR: '+str(e),file=sys.stderr);sys.exit(2)
