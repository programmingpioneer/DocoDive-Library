"""Opening one contributor must not open or stretch the other disclosures."""
from pathlib import Path
import shutil,subprocess,unittest

ROOT=Path(__file__).resolve().parents[1]

@unittest.skipUnless(shutil.which('node'),'Node is required')
class LeaderboardDisclosureTests(unittest.TestCase):
    def test_each_member_disclosure_closes_the_previous_member(self):
        code=r'''
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const panels=Array.from({length:3},()=>({open:false,summary:{attrs:{},setAttribute(k,v){this.attrs[k]=v}},addEventListener(k,f){this[k]=f},querySelector(){return this.summary}}));
vm.runInNewContext(fs.readFileSync('static/js/leaderboard.js','utf8'),{document:{querySelectorAll:()=>panels}});
for(let i=0;i<3;i++){panels[i].open=true;panels[i].toggle();assert.equal(panels.filter(p=>p.open).length,1);assert(panels[i].open);assert.equal(panels[i].summary.attrs['aria-expanded'],'true');}
panels[2].open=false;panels[2].toggle();assert.equal(panels.filter(p=>p.open).length,0);assert.equal(panels[2].summary.attrs['aria-expanded'],'false');
console.log('exclusive per-member disclosures and close state passed');
'''
        result=subprocess.run(['node','-e',code],cwd=ROOT,text=True,capture_output=True)
        self.assertEqual(result.returncode,0,result.stderr)

if __name__=='__main__':unittest.main()
