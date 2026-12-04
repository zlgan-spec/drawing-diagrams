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

if __name__=='__main__':unittest.main()
