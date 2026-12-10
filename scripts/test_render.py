"""Regression tests for evidence coverage, rendering safety and geometry boundaries."""
import copy
import importlib.util
from pathlib import Path
import json
import unittest
import xml.etree.ElementTree as ET
import tempfile
import subprocess
import re
import html
import sys

spec=importlib.util.spec_from_file_location('renderer',Path(__file__).with_name('render.py'))
r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
BASE=json.loads((Path(__file__).parents[1]/'assets/example.json').read_text())

class RenderTests(unittest.TestCase):
    def test_valid_scene_is_flat_svg(self):
        svg=r.svg_scene(BASE)
        self.assertIn('<svg',svg)
        self.assertNotIn('<linearGradient',svg)
        self.assertNotIn('<filter',svg)
        self.assertNotIn('http://fonts',svg)
    def test_rounding_preserves_route_endpoints(self):
        d=r.rounded_route('M 0 0 V 100 H 200')
        self.assertTrue(d.startswith('M 0.000 0.000'))
        self.assertTrue(d.endswith('L 200.000 100.000'))
        self.assertIn('Q 0.000 100.000',d)
    def test_connector_gaps_on_both_ends(self):
        self.assertEqual(r.gapped_route('M 0 0 H 100'), 'M 8.000 0.000 H 92.000')
        self.assertEqual(r.gapped_route('M 0 100 V 0'), 'M 0.000 92.000 V 8.000')
        self.assertEqual(r.gapped_route('M 0 0 C 0 30 100 30 100 0'),
                         'M 0.000 8.000 C 0.000 30.000 100.000 30.000 100.000 8.000')
    def test_semantic_color_library_and_legend(self):
        scene=copy.deepcopy(BASE)
        for n,kind in zip(scene['nodes'],['green','purple','peach','gray','yellow']):
            n['kind']=kind
        svg=r.svg_scene(scene)
        for kind in ['green','purple','peach','gray','yellow']:
            self.assertIn('data-legend="'+kind+'"',svg)
        for label in ['Workflow steps','Methods, checks &amp; evidence','Start / end','Background context','Conditions &amp; risks']:
            self.assertIn('>'+label+'</text>',svg)
    def test_legend_can_describe_actual_content(self):
        scene=copy.deepcopy(BASE);scene['legend_labels']={'purple':'Checks and evidence'}
        self.assertIn('>Checks and evidence</text>', r.svg_scene(scene))
    def test_empty_legend_name_rejected(self):
        scene=copy.deepcopy(BASE);scene['legend_labels']={'purple':''}
        with self.assertRaisesRegex(ValueError,'legend_labels'):r.svg_scene(scene)
    def test_support_sits_under_its_caller_whatever_the_listed_order(self):
        scene=copy.deepcopy(BASE)
        sup=[n for n in scene['nodes'] if n['row']=='support']; main=[n for n in scene['nodes'] if n['row']=='main']
        sup.insert(0,sup.pop([n['id'] for n in sup].index('tdd')))   # listed first, but build calls it
        scene['nodes']=main+sup
        svg=r.svg_scene(scene)
        # tdd is reached by a straight vertical line (no H segment) from build
        self.assertRegex(svg, r'<path class="connector" d="M ([0-9.]+) [0-9.]+ L \1 [0-9.]+" [^>]*stroke-dasharray')
        self.assertNotIn('Calls cross', svg)
    def test_connector_beside_a_node_is_detected(self):
        box={'n':(44,600,300,170)}
        self.assertEqual(r.hugging([(40,790),(40,500)],box,set(),16),'n')    # runs along its left edge
        self.assertEqual(r.hugging([(200,790),(200,500)],box,set(),16),'n')  # passes through it
        self.assertIsNone(r.hugging([(12,790),(12,500)],box,set(),16))
        self.assertIsNone(r.hugging([(40,790),(40,500)],box,{'n'},16))       # its own endpoint
    def test_feedback_return_never_runs_along_a_node(self):
        for target in ('idea','clarify','spec'):
            scene=copy.deepcopy(BASE)
            for e in scene['edges']:
                if e['kind']=='feedback': e['to']=target
            svg=r.svg_scene(scene)   # raises if any connector hugs a node
            self.assertNotRegex(svg,r'H 40\.000 ')
    def test_feedback_goes_straight_up_into_a_free_target(self):
        scene=copy.deepcopy(BASE)
        for e in scene['edges']:
            if e['kind']=='feedback': e['to']='tickets'   # nothing hangs under tickets
        svg=r.svg_scene(scene)
        self.assertRegex(svg,r'Q ([0-9.]+) 790\.000 [0-9.]+ [0-9.]+ L \1 [0-9.]+" fill="none" stroke="#858585" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" marker-end')
    def test_three_calls_from_one_node_rejected(self):
        scene=copy.deepcopy(BASE)
        scene['edges'].append({'from':'clarify','to':'tdd','kind':'call','evidence':['grill']})
        with self.assertRaisesRegex(ValueError,'calls 3 supports'):r.svg_scene(scene)
    def test_footer_note_and_legend_must_share_one_line(self):
        scene=copy.deepcopy(BASE); scene.pop('footer_right',None)
        scene['footer_left']='A very long footer note that keeps going and going so that the legend cannot sit beside it on the same baseline'
        with self.assertRaisesRegex(ValueError,'one line'):r.svg_scene(scene)
    def test_single_role_omits_redundant_legend(self):
        scene=copy.deepcopy(BASE)
        for n in scene['nodes']:n['kind']='green'
        self.assertNotIn('data-legend=',r.svg_scene(scene))
    @unittest.skipUnless(r.browser_path(None), 'Chrome unavailable for measured footer test')
    def test_browser_footer_has_equal_gaps_and_symmetric_margins(self):
        helper=Path(__file__).with_name('footer_layout.js').read_text()
        labels=['Start / End','Workflow steps','Methods, checks & evidence']
        groups=''.join('<g data-legend-item="'+str(i)+'"><rect x="0" y="838" width="23" height="19"/><text x="31" y="855">'+html.escape(label)+'</text></g>' for i,label in enumerate(labels))
        script=helper+"""
layoutDiagramFooter(document.querySelector('svg'));
const s=document.querySelector('svg'), items=[...s.querySelectorAll('[data-legend-item]')];
function box(e){const b=e.getBBox(),m=e.getCTM(),p=new DOMPoint(b.x,b.y).matrixTransform(m);return {x:p.x,y:p.y,w:b.width,h:b.height};}
const bs=items.map(box), left=box(s.querySelector('[data-footer]'));
const metrics={gaps:bs.slice(1).map((b,i)=>b.x-bs[i].x-bs[i].w),left:left.x,right:2100-bs.at(-1).x-bs.at(-1).w,bottom:900-Math.max(left.y+left.h,...bs.map(b=>b.y+b.h))};
const out=document.createElement('pre');out.id='metrics';out.textContent=JSON.stringify(metrics);document.body.append(out);
"""
        page='<svg xmlns="http://www.w3.org/2000/svg" width="2100" height="900" viewBox="0 0 2100 900" style="font:20px Arial"><text data-footer="left" x="80" y="855">Left note</text>'+groups+'</svg><script>'+script+'</script>'
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'test.html';path.write_text('<style>body{margin:0}</style>'+page)
            result=subprocess.run([r.browser_path(None),'--headless','--disable-gpu','--user-data-dir='+folder+'/profile','--virtual-time-budget=300','--dump-dom',path.as_uri()],capture_output=True,text=True,timeout=30)
            match=re.search(r'<pre id="metrics">(.*?)</pre>',result.stdout,re.S)
            self.assertIsNotNone(match, result.stderr[-300:])
            metrics=json.loads(html.unescape(match[1]))
        for gap in metrics['gaps']:self.assertAlmostEqual(gap,24,delta=.5)
        for side in ['left','right','bottom']:self.assertAlmostEqual(metrics[side],40,delta=.5)
    def test_accessible_metadata_preserves_text_and_unique_definitions(self):
        scene=copy.deepcopy(BASE);scene['title']='Draft < review & ship';scene['description']='Readable stages and review outcomes.'
        svg=r.svg_scene(scene);root=ET.fromstring(svg);ns={'s':'http://www.w3.org/2000/svg'}
        title=root.find('s:title',ns);desc=root.find('s:desc',ns)
        self.assertEqual(title.text,scene['title']);self.assertEqual(desc.text,scene['description'])
        self.assertEqual(root.attrib['role'],'img')
        self.assertEqual(root.attrib['aria-labelledby'],title.attrib['id']+' '+desc.attrib['id'])
        other=copy.deepcopy(scene);other['title']='Another subject'
        second=ET.fromstring(r.svg_scene(other))
        ids={e.attrib['id'] for e in root.iter() if 'id' in e.attrib}
        other_ids={e.attrib['id'] for e in second.iter() if 'id' in e.attrib}
        self.assertFalse(ids&other_ids)
    @unittest.skipUnless(r.browser_path(None), 'Chrome unavailable for composition test')
    def test_composition_balances_real_regions_without_shrinking(self):
        helper=Path(__file__).with_name('footer_layout.js').read_text()+Path(__file__).with_name('composition_layout.js').read_text()
        svg='''<svg xmlns="http://www.w3.org/2000/svg" width="2100" height="900" viewBox="0 0 2100 900" style="font:20px Arial"><g data-layout-region="header"><text x="80" y="105" font-size="44">A useful title</text><text x="80" y="165" font-size="24">A short explanation</text></g><g data-layout-region="diagram"><rect x="80" y="290" width="1940" height="490"/></g><g data-layout-region="footer"><text data-footer="left" x="80" y="855">Note</text></g></svg>'''
        script=helper+"""
const svg=document.querySelector('svg');layoutDiagramFooter(svg);const result=layoutDiagramComposition(svg);
function box(e){const b=e.getBBox(),m=e.getCTM(),p=new DOMPoint(b.x,b.y).matrixTransform(m);return{x:p.x,y:p.y,w:b.width,h:b.height};}
const head=box(svg.querySelector('[data-layout-region=header]')),body=box(svg.querySelector('[data-layout-region=diagram]')),foot=box(svg.querySelector('[data-layout-region=footer]'));
const checks={errors:result.errors,top:head.y,bottom:900-foot.y-foot.h,above:body.y-head.y-head.h,below:foot.y-body.y-body.h,transform:svg.querySelector('[data-layout-region=diagram]').getAttribute('transform'),font:svg.querySelector('text').getAttribute('font-size')};
svg.querySelector('[data-layout-region=header]').replaceChildren();svg.querySelector('[data-layout-region=footer]').replaceChildren();checks.optionalEmptyRegions=layoutDiagramComposition(svg).errors.length===0;
svg.querySelector('rect').setAttribute('height',820);checks.tooDense=layoutDiagramComposition(svg).errors.length>0;
const p=document.createElement('pre');p.id='composition';p.textContent=JSON.stringify(checks);document.body.append(p);
"""
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'test.html';path.write_text('<style>body{margin:0}</style>'+svg+'<script>'+script+'</script>')
            result=subprocess.run([r.browser_path(None),'--headless','--disable-gpu','--user-data-dir='+folder+'/profile','--virtual-time-budget=300','--dump-dom',path.as_uri()],capture_output=True,text=True,timeout=30)
            match=re.search(r'<pre id="composition">(.*?)</pre>',result.stdout,re.S)
            self.assertIsNotNone(match,result.stderr[-300:]);checks=json.loads(html.unescape(match[1]))
        self.assertEqual(checks['errors'],[])
        self.assertAlmostEqual(checks['above'],checks['below'],delta=.5)
        self.assertAlmostEqual(checks['top'],40,delta=.5);self.assertAlmostEqual(checks['bottom'],40,delta=.5)
        self.assertTrue(checks['transform'].startswith('translate('));self.assertEqual(checks['font'],'44')
        self.assertTrue(checks['tooDense']);self.assertTrue(checks['optionalEmptyRegions'])
    def test_embedded_asset_can_omit_visible_header_but_keep_accessibility(self):
        scene=copy.deepcopy(BASE);scene['show_header']=False
        root=ET.fromstring(r.svg_scene(scene));ns={'s':'http://www.w3.org/2000/svg'}
        self.assertEqual(root.find('s:title',ns).text,scene['title'])
        self.assertNotIn(scene['title'],[e.text for e in root.findall('.//s:text',ns)])
    def test_missing_evidence_rejected(self):
        scene=copy.deepcopy(BASE);scene['edges'][0]['evidence']=[]
        with self.assertRaisesRegex(ValueError,'evidence'):r.svg_scene(scene)
    def test_broken_relationship_rejected(self):
        scene=copy.deepcopy(BASE);scene['edges'][0]['to']='absent'
        with self.assertRaisesRegex(ValueError,'existing'):r.svg_scene(scene)
    def test_overlong_text_rejected_not_shrunk(self):
        scene=copy.deepcopy(BASE);scene['nodes'][1]['value']='a very long paragraph '*100
        with self.assertRaisesRegex(ValueError,'Too much text'):r.svg_scene(scene)
    def test_duplicate_node_rejected(self):
        scene=copy.deepcopy(BASE);scene['nodes'][1]['id']=scene['nodes'][0]['id']
        with self.assertRaisesRegex(ValueError,'Duplicate'):r.svg_scene(scene)
    def test_plain_text_escaped(self):
        scene=copy.deepcopy(BASE);scene['title']='<script>alert(1)</script>'
        svg=r.svg_scene(scene)
        self.assertNotIn('<script>',svg)
        self.assertIn('&lt;script&gt;',svg)
    def test_more_than_preset_capacity_rejected(self):
        scene=copy.deepcopy(BASE)
        for i in range(2):
            n=copy.deepcopy(scene['nodes'][0]);n['id']='extra'+str(i);scene['nodes'].append(n)
        with self.assertRaisesRegex(ValueError,'preset'):r.svg_scene(scene)

def ink_scene():
    """BASE in the ink-and-one-accent scheme with every new scene field."""
    scene=copy.deepcopy(BASE)
    for n in scene['nodes']: n['kind']='plain'
    scene['nodes'][1]['emphasis']=True
    next(e for e in scene['edges'] if e['kind']=='feedback')['accent']=True   # a return line: no main-row gap changes
    src=next(iter(scene['sources']))
    scene.update(title_tail='The context stays small.', alt='Claim and key numbers.',
                 row_labels={'main':'Every step'},
                 evidence_cards=[{'before':'274.7 KB','after':'3.4 KB','note':'Debugging session · g-session-total','evidence':[src]}],
                 reading_note={'lead':'Reading the figure.','body':'Top: the main path. Source: a test, 2026-12-10.'})
    return scene

class InkSchemeTests(unittest.TestCase):
    def test_ink_scheme_marks_emphasis_and_accent_without_a_legend(self):
        svg=r.svg_scene(ink_scene())
        self.assertIn('stroke="'+r.INK['emphasis']+'" stroke-width="2.6"',svg)
        self.assertIn('stroke="'+r.INK['accent']+'"',svg)
        self.assertRegex(svg,r'marker id="cw-[0-9a-f]+-arrow-accent"')
        self.assertNotIn('data-legend=',svg)
    def test_title_tail_is_muted_and_kept_in_accessible_title(self):
        scene=ink_scene();root=ET.fromstring(r.svg_scene(scene));ns={'s':'http://www.w3.org/2000/svg'}
        self.assertEqual(root.find('s:title',ns).text,scene['title']+' '+scene['title_tail'])
        self.assertEqual(root.find('s:desc',ns).text,scene['alt'])
        self.assertIn('<tspan fill="'+r.INK['muted']+'"> The context stays small.</tspan>',r.svg_scene(scene))
        cjk=ink_scene();cjk.update(title='会话越来越长。',title_tail='上下文一直很小。')
        self.assertEqual(ET.fromstring(r.svg_scene(cjk)).find('s:title',ns).text,'会话越来越长。上下文一直很小。')
    def test_shortcut_arc_through_main_row_label_rejected(self):
        scene=ink_scene();scene['row_labels']['main']='A main row label long enough to reach the arc'
        scene['edges'].append({'from':'clarify','to':'tickets','kind':'shortcut','evidence':scene['nodes'][1]['evidence']})
        with self.assertRaisesRegex(ValueError,'arcs through the main row label'):r.svg_scene(scene)
    def test_row_labels_render_and_must_name_a_filled_row(self):
        self.assertIn('>Every step</text>',r.svg_scene(ink_scene()))
        scene=ink_scene();scene['row_labels']['support']='Methods'   # the return to idea climbs through this label
        with self.assertRaisesRegex(ValueError,'row label support'):r.svg_scene(scene)
        scene=ink_scene();scene['nodes']=[n for n in scene['nodes'] if n['row']=='main']
        keep={n['id'] for n in scene['nodes']};scene['edges']=[e for e in scene['edges'] if e['from'] in keep and e['to'] in keep]
        scene['row_labels']['support']='Methods'
        with self.assertRaisesRegex(ValueError,'no nodes'):r.svg_scene(scene)
    def test_evidence_cards_need_evidence_and_grow_the_canvas(self):
        root=ET.fromstring(r.svg_scene(ink_scene()))
        self.assertGreater(int(root.attrib['height']),900)
        self.assertIn('3.4 KB',r.svg_scene(ink_scene()))
        scene=ink_scene();scene['evidence_cards'][0]['evidence']=['absent']
        with self.assertRaisesRegex(ValueError,'evidence'):r.svg_scene(scene)
        scene=ink_scene();scene['evidence_cards']*=4
        with self.assertRaisesRegex(ValueError,'1–3 cards'):r.svg_scene(scene)
    def test_reading_note_has_bold_lead_and_at_most_three_lines(self):
        svg=r.svg_scene(ink_scene())
        self.assertIn('data-reading-note',svg);self.assertIn('font-weight="700" fill="#202020">Reading the figure.</tspan>',svg)
        scene=ink_scene();scene['reading_note']['body']='word '*400
        with self.assertRaisesRegex(ValueError,'three lines'):r.svg_scene(scene)
    def test_accent_flow_gets_a_wider_gap_and_its_label(self):
        src={'s':'test source'}
        nodes=[{'id':k,'row':'main','kind':'plain','label':k.upper(),'evidence':['s']} for k in ('a','b','c')]
        edges=[{'from':'a','to':'b','kind':'flow','evidence':['s']},{'from':'b','to':'c','kind':'flow','accent':True,'label':'小回复','evidence':['s']}]
        svg=r.svg_scene({'title':'Gap','sources':src,'nodes':nodes,'edges':edges})
        self.assertIn('fill="'+r.INK['accent']+'" data-bounds',svg);self.assertIn('>小回复</text>',svg)
        d=re.search(r'<path class="connector" d="M ([0-9.]+) ([0-9.]+) L ([0-9.]+) \2" fill="none" stroke="'+r.INK['accent'],svg)
        self.assertGreaterEqual(float(d[3])-float(d[1]),r.ACCENT_GAP-16-1)   # gap minus the 8-unit clearance at each end
    def test_support_label_sits_beside_its_first_node_when_there_is_room(self):
        scene=copy.deepcopy(BASE);scene['row_labels']={'support':'按需调用'}
        for e in scene['edges']:
            if e['kind']=='feedback': e['to']='tickets'
        svg=r.svg_scene(scene)
        self.assertRegex(svg,r'<text x="[0-9.]+" y="[0-9.]+" font-size="20" letter-spacing="0.8" text-anchor="end"[^>]*>按需调用</text>')
    def test_preset_without_new_fields_keeps_its_canvas(self):
        self.assertEqual(ET.fromstring(r.svg_scene(BASE)).attrib['height'],'900')
    def test_prose_wrap_breaks_cjk_and_keeps_identifiers_whole(self):
        lines=r.wrap_prose('完整输出存进本机 context.db，压缩后再读回',8*20,20)
        self.assertTrue(all(r.units(l)*20<=8*20 for l in lines))
        self.assertTrue(any('context.db' in l for l in lines))
    def test_section_without_value_draws_no_empty_text(self):
        scene=copy.deepcopy(BASE);next(n for n in scene['nodes'] if n['id']=='spec')['sections']=[{'label':'A','value':'one'},{'label':'B'}]
        self.assertNotRegex(r.svg_scene(scene),r'<text [^>]*></text>')
    @unittest.skipUnless(r.browser_path(None), 'Chrome unavailable for end-to-end render')
    def test_full_render_is_clean_and_writes_alt_text(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'scene.json';path.write_text(json.dumps(ink_scene()))
            result=subprocess.run([sys.executable,str(Path(__file__).with_name('render.py')),str(path),'--out',folder+'/ink-v1'],capture_output=True,text=True,timeout=90)
            self.assertEqual(result.returncode,0,result.stdout[-400:]+result.stderr[-400:])
            self.assertEqual((Path(folder)/'ink-v1.alt.txt').read_text().strip(),'Claim and key numbers.')
            report=json.loads((Path(folder)/'ink-v1.report.json').read_text())
            self.assertEqual(report['errors'],[]);self.assertEqual(report['warnings'],[])

if __name__=='__main__':unittest.main()
