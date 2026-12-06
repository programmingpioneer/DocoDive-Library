"""Navigation timing and notification rendering at isolated browser boundaries."""
from pathlib import Path
import shutil,subprocess,unittest
ROOT=Path(__file__).resolve().parents[1]
HOVER=r"""
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');assert.ok(fs.existsSync(process.argv[1]),'Navigation controller missing');
class E{constructor(){this.events={};this.attrs={};}addEventListener(k,f){this.events[k]=f;}contains(e){return e===this.inside||e===this.trigger;}closest(){return this.parent;}getAttribute(k){return this.attrs[k];}focus(){document.activeElement=this;}}
const parent=new E(),trigger=new E(),second=new E();trigger.parent=parent;parent.trigger=trigger;second.parent=new E();const docEvents={},timers=new Map();let id=0,shown=0,hidden=0,toggled=0;
const dropdown={show(){shown++;trigger.attrs['aria-expanded']='true';document.activeElement=trigger;},hide(){hidden++;trigger.attrs['aria-expanded']='false';},toggle(){toggled++;}};
const document={readyState:'interactive',activeElement:null,getElementById:k=>k==='learningDropdown'?trigger:k==='communityDropdown'?second:null,querySelectorAll:()=>[trigger,second],addEventListener:(k,f)=>docEvents[k]=f};
const window={addEventListener(){}};
vm.runInNewContext(fs.readFileSync(process.argv[1],'utf8'),{document,window,matchMedia:()=>({matches:true}),setTimeout:f=>{timers.set(++id,f);return id;},clearTimeout:i=>timers.delete(i)});
assert.equal(typeof docEvents.DOMContentLoaded,'function','Deferred controller must wait for later Bootstrap before initialization');window.bootstrap={Dropdown:{getOrCreateInstance:()=>dropdown}};docEvents.DOMContentLoaded();
const flush=()=>{for(const [i,f]of [...timers]){timers.delete(i);f();}};
parent.events.mouseenter();assert.equal(shown,0);parent.events.mouseleave();flush();assert.equal(shown,0,'Passing over a menu must not flash it');
parent.events.mouseenter();flush();assert.equal(shown,1);parent.events.mouseleave();flush();assert.equal(trigger.attrs['aria-expanded'],'false','Bootstrap focuses the trigger on hover; pointer exit must still close it');
parent.events.mouseenter();flush();parent.inside={};document.activeElement=parent.inside;parent.events.mouseleave();flush();assert.equal(trigger.attrs['aria-expanded'],'true','Keyboard-focused menu content stays open');document.activeElement=null;parent.events.mouseleave();flush();assert.equal(trigger.attrs['aria-expanded'],'false');
let prevented=false;trigger.events.keydown({key:'Enter',preventDefault(){prevented=true;}});assert.equal(prevented,true);assert.equal(toggled,1);console.log('7 menu timing/keyboard scenarios passed');
"""
NOTIFICATIONS=r"""
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
class E{
 constructor(){this.children=[];this.dataset={};this.attrs={};this.hidden=false;this.textContent='';}
 append(...x){this.children.push(...x);}
 replaceChildren(...x){this.children=[...x];}
 setAttribute(k,v){this.attrs[k]=String(v);}
 getAttribute(k){return this.attrs[k];}
 addEventListener(k,f){this[k]=f;}
 focus(){document.activeElement=this;}
}
const bell=new E(),list=new E(),status=new E(),badge=new E(),button=new E(),close=new E(),requests=[],events={};
const nodes={notificationBell:bell,notifList:list,notifStatus:status,notifBadge:badge,notifMarkAll:button,notifClose:close};
const document={readyState:'complete',getElementById:id=>nodes[id]||null,createElement:()=>new E(),
 querySelector:()=>({content:'test-csrf'}),dispatchEvent:e=>{events[e.type]=e.detail;}};
const window={addEventListener(){}};
vm.runInNewContext(fs.readFileSync(process.argv[1],'utf8'),{document,window,Number,String,Array,
 CustomEvent:class{constructor(type,options){this.type=type;this.detail=options.detail;}},
 setInterval(){throw Error('The bell should not poll');},
 fetch:(url,options)=>new Promise(resolve=>requests.push({url,options,resolve}))});
const tick=()=>new Promise(r=>setImmediate(r));const ok=data=>({ok:true,redirected:false,json:async()=>data});
(async()=>{
 assert.equal(requests.length,1);
 assert.equal(requests[0].url,'/api/notifications/unread-count');
 requests[0].resolve(ok({count:8}));await tick();
 const old=window.updateNotifications(), current=window.updateNotifications();
 requests[2].resolve(ok({count:2}));await current;
 requests[1].resolve(ok({count:7}));await old;
 assert.equal(badge.textContent,'2');
 bell.setAttribute('aria-expanded','true');
 const opening=bell['show.bs.dropdown']();
 assert.equal(requests[3].url,'/api/notifications?view=preview');
 const record={id:4,title:'Library update',message:'<img src=x onerror=bad()>',link:'https://evil.test/',is_read:false};
 requests[3].resolve(ok({items:[record],unread:2}));await opening;
 assert.equal(list.children[0].href,'/user/notifications/4');
 assert.match(list.children[0].className,/dropdown-item/);
 assert.equal(list.children[0].children[1].children[1].textContent,record.message);
 bell['shown.bs.dropdown']();assert.equal(document.activeElement,close);
 const failed=window.markAllRead();
 requests[4].resolve({ok:false,status:503});await failed;
 assert.equal(badge.textContent,'2');assert.match(list.children[0].className,/is-unread/);
 const read=window.markAllRead();
 assert.equal(requests[5].options.headers['X-CSRF-Token'],'test-csrf');
 requests[5].resolve(ok({success:true,unread:0}));await read;
 assert.equal(events['docodive:notifications-read-all'].unread,0);
 assert.equal(badge.hidden,true);
 assert.doesNotMatch(list.children[0].className,/is-unread/);
 assert.equal(requests.length,6,'Confirmed mutation should not refetch history or count');
})().catch(error=>{console.error(error);process.exitCode=1;});
"""
class ReaderNavigationTests(unittest.TestCase):
    def run_check(self,code,name):
        result=subprocess.run([shutil.which('node'),'-e',code,str(ROOT/'static/js'/name)],capture_output=True,text=True,timeout=20)
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)
    def test_hover_keyboard_coordination(self):self.run_check(HOVER,'navigation.js')
    def test_notification_safe_rendering_empty_and_stale_counts(self):self.run_check(NOTIFICATIONS,'notification-menu.js')
