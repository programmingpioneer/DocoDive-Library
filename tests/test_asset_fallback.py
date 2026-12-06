"""Image recovery must retain slots and terminate after a failed local fallback."""
from pathlib import Path
import shutil
import subprocess
import unittest

ROOT=Path(__file__).resolve().parents[1]
CHECK=r"""
const vm=require('node:vm'),fs=require('node:fs'),assert=require('node:assert/strict');
for(const [context,expected] of [['.shared-preview-cover img','book-cover-fallback.svg'],['.studio-member-avatar img','avatar-fallback.svg']]){
  class Image{
    constructor(){this.nodeType=1;this.dataset={};this.complete=false;this.hidden=true;this.writes=0;this._src='/broken';this.attrs=new Map([['src','/broken']]);this.style={display:'none',removeProperty(name){delete this[name]}};this.onerror=()=>{throw Error('Legacy handler must be removed')};}
    matches(selector){return selector==='img'||selector.split(',').some(value=>value===context);}
    querySelectorAll(){return [];}
    hasAttribute(name){return this.attrs.has(name);}
    getAttribute(name){return this.attrs.get(name);}
    removeAttribute(name){this.attrs.delete(name);}
    set src(value){this._src=value;this.writes++;}get src(){return this._src;}
  }
  const img=new Image(),events={};
  const document={readyState:'complete',currentScript:{src:'https://local.test/static/js/asset-fallback.js?v=1'},
    addEventListener(name,fn){events[name]=fn},body:{nodeType:1,matches(){return false},querySelectorAll(){return [img]}}};
  vm.runInNewContext(fs.readFileSync(process.argv[1],'utf8'),{document,URL,location:{href:'https://local.test/'},HTMLImageElement:Image,MutationObserver:class{observe(){}}});
  const width=img.width,height=img.height;let stopped=0;
  events.error({target:img,stopImmediatePropagation(){stopped++}});
  assert.ok(img.src.endsWith(expected));assert.equal(img.writes,1);assert.equal(img.hidden,false);assert.equal(img.onerror,null);
  assert.equal(img.style.display,undefined);assert.ok(stopped);
  events.error({target:img,stopImmediatePropagation(){}});
  assert.equal(img.writes,1,'Failed fallback must not request itself recursively');
  assert.equal(img.width,width);assert.equal(img.height,height);assert.equal(img.dataset.fallbackFailed,'true');
}
console.log('image recovery boundaries passed');
"""

class AssetFallbackTests(unittest.TestCase):
    def test_preview_and_studio_avatar_recovery_never_collapse_or_loop(self):
        result=subprocess.run([shutil.which('node'),'-e',CHECK,str(ROOT/'static/js/asset-fallback.js')],capture_output=True,text=True,timeout=15)
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)
        self.assertIn('image recovery boundaries passed',result.stdout)

if __name__=='__main__':unittest.main()
