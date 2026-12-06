"""Page-owned loading lifecycle, with a deterministic clock and no browser/services."""
from pathlib import Path
import shutil,subprocess,unittest
ROOT=Path(__file__).resolve().parents[1]
CHECKS=r"""
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
function setup({layout='reviews',reduced=false,raf=true}={}){
 let now=0,id=0;const timers=new Map(),frames=[],events={},classes=new Set(),storage=new Map();
 class E{constructor(){this.dataset={};this.style={};this.attrs={};this.hidden=false;this.children=[];this.classList={add:(...xs)=>xs.forEach(x=>classes.add(x)),remove:(...xs)=>xs.forEach(x=>classes.delete(x)),contains:x=>classes.has(x)};}setAttribute(k,v){this.attrs[k]=String(v);}removeAttribute(k){delete this.attrs[k];}append(...xs){this.children.push(...xs);}replaceChildren(...xs){this.children=xs;}querySelectorAll(){return [];}}
 const root=new E(),loader=new E(),body=new E();loader.dataset.skeletonLayout=layout;
 const document={readyState:'complete',documentElement:root,body,getElementById:x=>x==='page-loader'?loader:null,querySelectorAll:()=>[],createElement:()=>new E(),addEventListener:(n,f)=>events[n]=f,dispatchEvent(){}};
 const window={location:{href:'http://local.test/reviews'},performance:{now:()=>now},localStorage:{getItem:k=>storage.get(k)||null},matchMedia:q=>({matches:q.includes('reduced-motion')?reduced:false,addEventListener(){}}),addEventListener:(n,f)=>events[n]=f,setTimeout:(fn,delay=0)=>{const key=++id;timers.set(key,{at:now+delay,fn});return key;},clearTimeout:key=>timers.delete(key)};
 if(raf)window.requestAnimationFrame=f=>frames.push(f);
 const ctx={window,document,URL,CustomEvent:class {constructor(type,options){this.type=type;this.detail=options?.detail;}},Date};vm.createContext(ctx);vm.runInContext(fs.readFileSync(process.argv[1],'utf8'),ctx);
 const tick=ms=>{const end=now+ms;for(;;){let next=[...timers].filter(([,t])=>t.at<=end).sort((a,b)=>a[1].at-b[1].at)[0];if(!next)break;now=next[1].at;timers.delete(next[0]);next[1].fn();}now=end;};
 const frame=()=>{now+=16;frames.splice(0).forEach(f=>f(now));};const ready=()=>{frame();frame();tick(300);};
 return{root,loader,events,classes,storage,window,timers,frame,tick,ready};
}
for(const options of [{},{reduced:true},{raf:false},{layout:'inbox'}]){
 const x=setup(options);
 assert.equal(x.loader.hidden,true,'Ready HTML is visible immediately');
 assert.equal(x.root.dataset.siteReady,'true');
 assert.equal(x.timers.size,0,'Server-rendered pages have no loading delay');
 x.events.pagehide?.({persisted:true});
 assert.equal(x.loader.hidden,true,'The cached document keeps its ready state');
 x.storage.set('docodive_theme','dark');
 x.events.pageshow({persisted:true});
 assert.equal(x.loader.hidden,true,'History restores the content without a skeleton flash');
 assert.equal(x.root.dataset.bsTheme,'dark','History restores the current theme preference');
 x.events.pageshow({persisted:false});
 assert.equal(x.loader.hidden,true);
 x.events.click?.({button:0,defaultPrevented:false});
 x.events.submit?.({defaultPrevented:false});
 assert.equal(x.loader.hidden,true,'Links and pending forms keep the current page visible');
}
"""
class NavigationLoadingTests(unittest.TestCase):
    def test_page_owned_initial_and_history_loading(self):
        r=subprocess.run([shutil.which('node'),'-e',CHECKS,str(ROOT/'static/js/site-experience.js')],capture_output=True,text=True,timeout=20)
        self.assertEqual(r.returncode,0,r.stdout+r.stderr)
if __name__=='__main__':unittest.main()
