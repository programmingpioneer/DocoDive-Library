"""Deterministic practice sessions: exact topic coverage and first-attempt grading."""
from pathlib import Path
import shutil,subprocess,unittest

ROOT=Path(__file__).resolve().parents[1]

@unittest.skipUnless(shutil.which('node'),'Node is required')
class TopicPracticeEngineTests(unittest.TestCase):
    def test_levels_topics_grading_and_session_boundaries(self):
        code=r'''
const assert=require('node:assert/strict'),p=require('./static/js/topic-practice.js');
const bank=Array.from({length:60},(_,i)=>({id:'subject-'+i,topic:'Topic '+i,level:['beginner','intermediate','advanced'][Math.floor(i/20)],question:'Which answer?',options:['A','B','C'],answer_index:i%3,explanation:'An explained result.',hint:'Consider the rule.',walkthrough:'Check the result.',guide_url:'/learn/subject/beginner#lesson-1'}));
assert.equal(p.normalize(bank).length,60);for(const level of ['beginner','intermediate','advanced'])assert.equal(p.filter(bank,level,'').length,20);assert.equal(p.filter(bank,'all','subject-25').length,1);
const s=new p.Session(bank,60,()=>0);assert.equal(new Set(s.pool.map(q=>q.id)).size,60);assert.equal(s.next(),false,'Cannot skip an unanswered question silently');
const first=s.current;let r=s.answer(first.answer_index);assert.equal(r.correct,true);assert.equal(s.answer(first.answer_index),null,'Double click must not award another attempt');assert.equal(s.results.length,1);s.next();assert.equal(s.answered,false);s.answer((s.current.answer_index+1)%3);assert.equal(s.summary().correct,1);assert.equal(s.summary().attempts,2);assert.equal(s.summary().accuracy,50);s.finish();assert.equal(s.answer(0),null);assert.equal(s.summary().attempts,2);
assert.throws(()=>new p.Session([],10));assert.throws(()=>p.normalize([{...bank[0],answer_index:3}]));assert.throws(()=>p.normalize([bank[0],bank[0]]));
let stats=p.sanitizeStats({'subject-0':{correct:2,wrong:1},'not-in-bank':{correct:999,wrong:0},'subject-1':{correct:-1,wrong:'bad'}},bank);assert.equal(stats['subject-0'].correct,2);assert.equal(stats['not-in-bank'],undefined);assert.equal(stats['subject-1'].wrong,0);
const bounded=new p.Session(bank,10,()=>0);assert.equal(bounded.pool.length,10);for(let i=0;i<10;i++){bounded.answer(bounded.current.answer_index);bounded.next();}assert.equal(bounded.current,undefined);assert.equal(bounded.summary().accuracy,100);assert.equal(bounded.summary().attempts,10);
console.log('60-topic coverage, all levels, unique sessions, grading/retry boundaries and safe progress passed');
'''
        result=subprocess.run(['node','-e',code],cwd=ROOT,text=True,capture_output=True)
        self.assertEqual(result.returncode,0,result.stderr)

    def test_controller_preserves_other_levels_and_handles_storage_failures(self):
        code=r'''
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
class E {
 constructor(){this.children=[];this.dataset={};this.handlers={};this.hidden=false;this.value='';this.textContent='';this.disabled=false;this.checked=false;}
 addEventListener(k,fn){this.handlers[k]=fn;}setAttribute(k,v){this[k]=v;}
 append(...items){this.children.push(...items);}replaceChildren(...items){this.children=items;this.value='';}
 get options(){return this.children;}focus(){this.focused=true;}
 querySelector(){return this.p||(this.p=new E());}
}
const bank=Array.from({length:20},(_,i)=>({id:'subject-beginner-'+i,topic:'Topic '+i,level:'beginner',question:'Which result?',options:['First','Second','Third'],answer_index:0,explanation:'<b>Reason</b>',hint:'Read the example',walkthrough:'Exact check',code:'x = 1',guide_url:'/learn/subject/beginner#lesson-1'}));
function fixture(blockStorage=false){
 const fields={},find=s=>fields[s]||(fields[s]=new E()),root=new E();root.dataset={practiceKey:'course-key',defaultLevel:'beginner'};
 const buttons=['all','beginner'].map(level=>{const b=new E();b.dataset.topicLevel=level;return b;});
 const inputs=()=>find('[data-topic-options]').children.flatMap(label=>label.children.filter(c=>c.type==='radio'));
 root.querySelector=s=>s==='input[name="topic-answer"]:checked'?inputs().find(i=>i.checked):find(s);
 root.querySelectorAll=s=>s==='[data-topic-level]'?buttons:inputs();
 find('[data-topic-data]').textContent=JSON.stringify(bank);
 find('[data-topic-progress-ids]').textContent=JSON.stringify([...bank.map(q=>q.id),'subject-advanced-1']);
 find('[data-topic-count]').value='10';
 const stored={'subject-advanced-1':{correct:3,wrong:1},'unknown':{correct:999}},writes=[],events=[];
 const storage={getItem(){if(blockStorage)throw Error('blocked');return JSON.stringify(stored);},setItem(k,v){if(blockStorage)throw Error('blocked');writes.push(JSON.parse(v));}};
 const document={readyState:'complete',querySelectorAll:()=>[root],createElement:()=>new E(),dispatchEvent:e=>events.push(e)};
 vm.runInNewContext(fs.readFileSync('static/js/topic-practice.js','utf8'),{document,localStorage:storage,location:{search:''},URLSearchParams,Date,Math,CustomEvent:class{constructor(type,args){this.type=type;this.detail=args.detail;}}});
 const submit=s=>find(s).handlers.submit({preventDefault(){}});
 submit('[data-topic-setup]');assert.equal(find('[data-topic-session]').hidden,false);assert.equal(find('[data-topic-code]').textContent,'x = 1');
 inputs()[0].checked=true;submit('[data-topic-answer]');submit('[data-topic-answer]');
 assert.equal(find('[data-topic-feedback]').textContent,'Correct. <b>Reason</b>');
 assert.equal(find('[data-topic-answer-button]').disabled,true);assert.equal(inputs().every(i=>i.disabled),true);
 assert.equal(find('[data-topic-walkthrough]').querySelector('p').textContent,'Exact check');
 find('[data-topic-finish]').handlers.click();assert.equal(find('[data-topic-complete]').hidden,false);
 assert.match(find('[data-topic-result-copy]').textContent,/1 of 10 questions attempted/);
 if(blockStorage){assert.equal(writes.length,0);assert.match(find('[data-topic-storage]').textContent,/Session only/);}
 else{assert.equal(writes.length,1);assert.equal(writes[0]['subject-advanced-1'].correct,3,'Guide attempts must preserve other levels');assert.equal(writes[0].unknown,undefined);assert.equal(Object.values(writes[0]).reduce((s,v)=>s+v.correct+v.wrong,0),5);}
 assert.equal(events.at(-1).detail.saved,!blockStorage);
 find('[data-topic-again]').handlers.click();assert.equal(find('[data-topic-setup]').hidden,false);
}
fixture();fixture(true);console.log('Controller: grading, no double-count, exact text, cross-level persistence and blocked storage passed');
'''
        result=subprocess.run(['node','-e',code],cwd=ROOT,text=True,capture_output=True)
        self.assertEqual(result.returncode,0,result.stderr)

if __name__=='__main__':unittest.main()
