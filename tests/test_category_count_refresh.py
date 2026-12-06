"""Live counts must match their subject even when an empty subject is omitted."""
from pathlib import Path
import subprocess
import unittest

ROOT=Path(__file__).resolve().parents[1]


class CategoryCountRefreshTests(unittest.TestCase):
    def test_counts_are_matched_to_categories_not_rendered_position(self):
        harness=r'''
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const section={};
const cards=['Python','IELTS'].map(category=>({dataset:{category},badge:{textContent:'unchanged'},querySelector(){return this.badge;},closest(){return section;}}));
const document={querySelector(s){return s==='.home-category-tile'?cards[0]:null;},querySelectorAll(s){return s==='.home-category-tile'?cards:[];},getElementById(){return null;}};
const rows=[{level:'Python',count:16},{level:'Others',count:0},{level:'IELTS',count:9}];
let refresh, observe, calls=0;
const context={document,window:{addEventListener(){}},fetch:async()=>{calls++;return {ok:true,json:async()=>rows}},setInterval(callback){refresh=callback;},
 IntersectionObserver:class{constructor(callback){observe=callback;} observe(target){assert.equal(target,section);}}};
vm.runInNewContext(fs.readFileSync(process.argv[1],'utf8'),context);
(async()=>{
 observe([{isIntersecting:false}]);refresh();assert.equal(calls,0);
 observe([{isIntersecting:true}]);refresh();await new Promise(resolve=>setImmediate(resolve));
 assert.equal(calls,1);assert.equal(cards[0].badge.textContent,'16 books');assert.equal(cards[1].badge.textContent,'9 books');
 document.hidden=true;refresh();assert.equal(calls,1);
})().catch(e=>{console.error(e);process.exitCode=1;});
'''
        result=subprocess.run(['node','-e',harness,str(ROOT/'static/js/library-home.js')],cwd=ROOT,capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stderr)


if __name__=='__main__':unittest.main()
