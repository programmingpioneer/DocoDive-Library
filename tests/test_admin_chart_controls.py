"""Graph controls reject malformed data and keep exact retained values."""
import pathlib
import shutil
import subprocess
import unittest

ROOT=pathlib.Path(__file__).resolve().parents[1]

@unittest.skipUnless(shutil.which('node'),'Node is required for browser-independent chart checks')
class AdminChartControlTests(unittest.TestCase):
    def test_overview_comparison_preserves_missing_dates_and_explicit_zeroes(self):
        result = subprocess.run(['node', '-e', r'''
const assert=require('node:assert/strict');
const {comparison}=require('./static/js/admin-chart.js');
const registrations={key:'signups',label:'Registrations',labels:['2026-11-05','2026-11-01'],values:[4,3]};
const uploads={key:'uploads',label:'Books added',labels:['2026-11-03','2026-11-05'],values:[0,2]};
const combined=comparison([registrations,uploads]);
assert.deepEqual(combined.labels,['2026-11-01','2026-11-03','2026-11-05']);
assert.deepEqual(combined.lines.map(line=>line.values),[[3,null,4],[null,0,2]]);
assert.deepEqual(combined.values,[3,0,4]);
assert.equal(comparison([registrations]),null);
'''], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_fetch_races_keyboard_navigation_and_svg_visibility(self):
        result=subprocess.run(['node','-e',r'''
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
class E{
 constructor(tag='div'){this.tagName=tag;this.children=[];this.attrs={};this.handlers={};this.dataset={};this.value='';this.hidden=false;this.clientWidth=320;this.clientHeight=210;this._text='';}
 set textContent(v){this._text=String(v);this.children=[];}get textContent(){return this._text+this.children.map(n=>n.textContent).join('');}
 append(...nodes){this.children.push(...nodes);if(this.tagName==='select'&&!this.value)this.value=nodes[0]?.value||'';}
 replaceChildren(...nodes){this.children=[];this._text='';if(this.tagName==='select')this.value='';this.append(...nodes);}
 setAttribute(k,v){this.attrs[k]=String(v);}removeAttribute(k){delete this.attrs[k];}getAttribute(k){return this.attrs[k]??null;}
 addEventListener(k,f){this.handlers[k]=f;}querySelector(s){return this.map?.[s]||null;}focus(){this.focused=true;this.handlers.focus?.();}
 closest(){return null;}
}
const section=new E(),metric=new E('select'),period=new E('select'),svg=new E('svg'),plot=new E(),skeleton=new E(),message=new E(),retry=new E(),rows=new E(),status=new E(),tip=new E(),messageText=new E(),note=new E(),description=new E();
svg.setAttribute('hidden','');period.value='30';section.dataset.studioChart='activity';section.dataset.userId='7';message.map={'[data-chart-message]':messageText};
section.map={'[data-chart-metric]':metric,'[data-chart-period]':period,'svg.studio-chart-svg':svg,'.studio-chart-plot':plot,'.studio-chart-skeleton':skeleton,'.studio-chart-message':message,'[data-chart-retry]':retry,'[data-chart-rows]':rows,'[data-chart-status]':status,'.studio-chart-tooltip':tip,'[data-chart-note]':note,'.studio-chart-description':description};
const requests=[],document={querySelectorAll:()=>[section],createElement:tag=>new E(tag),createElementNS:(_,tag)=>new E(tag)};
vm.runInNewContext(fs.readFileSync('static/js/admin-chart.js','utf8'),{document,AbortController,URLSearchParams,Intl,console,setTimeout,clearTimeout,ResizeObserver:class{observe(){}},fetch:(url,options)=>new Promise(resolve=>requests.push({url,options,resolve}))});
const tick=()=>new Promise(r=>setImmediate(r));const payload=n=>({title:'Activity',description:'Recorded values',metrics:[{key:'pages',label:'Pages',labels:['<img src=x>','Day 2'],values:[n,0]},{key:'reads',label:'Reading',labels:[],values:[]}],note:'Retained records'});const ok=data=>({ok:true,redirected:false,json:async()=>data});
(async()=>{
 assert.match(requests[0].url,/user_id=7/);requests[0].resolve(ok(payload(5)));await tick();
 assert.equal(svg.getAttribute('hidden'),null,'SVG hidden is an attribute, not an HTMLElement property');assert.equal(section.dataset.chartState,'ready');assert.equal(rows.children[0].children[0].textContent,'<img src=x>');assert.equal(rows.children[0].children[0].children.length,0);
 const points=svg.children.filter(n=>n.attrs.class==='studio-chart-point');assert.equal(points.length,2);points[0].focus();let prevented=false;points[0].handlers.keydown({key:'ArrowRight',preventDefault(){prevented=true;}});assert(prevented);assert(points[1].focused);assert.equal(points[1].attrs.tabindex,'0');assert.match(tip.textContent,/Day 2/);
 metric.value='reads';metric.handlers.change();assert.equal(section.dataset.chartState,'empty');assert.equal(svg.getAttribute('hidden'),'');assert.equal(rows.children.length,0);metric.value='pages';metric.handlers.change();
 period.value='7';const old=period.handlers.change();period.value='90';const current=period.handlers.change();assert(requests[1].options.signal.aborted);requests[2].resolve(ok(payload(90)));await current;requests[1].resolve(ok(payload(7)));await old;assert.equal(rows.children[0].children[1].textContent,'90');
 const failed=retry.handlers.click();requests[3].resolve({ok:false,status:503,redirected:false});await failed;assert.equal(section.dataset.chartState,'error');assert.equal(retry.hidden,false);assert.equal(svg.getAttribute('hidden'),'');
 const expired=retry.handlers.click();requests[4].resolve({ok:true,redirected:true});await expired;assert.match(messageText.textContent,/session has expired/);
 const malformed=retry.handlers.click();requests[5].resolve(ok({metrics:[{key:'x',label:'x',labels:['one'],values:['unsafe']}],note:'x'}));await malformed;assert.equal(section.dataset.chartState,'error');
 console.log('visible SVG, exact/empty data, keyboard, scoped fetch, stale response, retry and session checks passed');
})().catch(e=>{console.error(e);process.exitCode=1;});
'''],cwd=ROOT,capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stderr)

    def test_validation_and_geometry_handle_empty_zero_negative_and_malformed_series(self):
        result=subprocess.run(['node','-e',r'''
const assert=require('node:assert/strict');
const chart=require('./static/js/admin-chart.js');
assert.deepEqual(chart.series({key:'activity',label:'Page responses',labels:[],values:[]}).values,[]);
assert.deepEqual(chart.series({key:'points',label:'Points',labels:['a','b','c'],values:[0,-4,12]}).values,[0,-4,12]);
for(const invalid of [null,{}, {key:'x',label:'x',labels:['x'],values:[]}, {key:'x',label:'x',labels:['x'],values:['4']}, {key:'x',label:'x',labels:['x'],values:[Infinity]}]) assert.throws(()=>chart.series(invalid));
let g=chart.geometry([0,-4,12],300,210);
assert.equal(g.bars.length,3);assert(g.baseline>g.top&&g.baseline<g.bottom);
assert(g.bars[1].y>=g.baseline);assert(g.bars[2].y<g.baseline);
for(const b of g.bars)assert(b.x>=g.left&&b.x+b.width<=g.right&&Number.isFinite(b.height));
assert.equal(chart.geometry([],300,210).bars.length,0);
assert.equal(chart.geometry([0],300,210).bars[0].height,2);
assert.equal(chart.series({key:'x',label:'x',labels:['<script>'],values:[2]}).labels[0],'<script>');
console.log('chart value, range and empty-series checks passed');
'''],cwd=ROOT,capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stderr)

if __name__=='__main__':unittest.main()
