"""Offline tests for reader tabs, password controls and signup privacy."""
from pathlib import Path
import shutil
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
CHECKS = r"""
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
assert.ok(fs.existsSync(process.argv[1]),'Reader auth controller has not been implemented');
const source=fs.readFileSync(process.argv[1],'utf8');
const fields=fs.readFileSync(process.argv[2],'utf8');
class Element{
 constructor(dataset={}){this.dataset=dataset;this.events={};this.attrs={};this.hidden=false;this.value='';this.type='password';this.textContent='';}
 addEventListener(k,v){this.events[k]=v;}setAttribute(k,v){this.attrs[k]=String(v);}removeAttribute(k){delete this.attrs[k];}focus(){this.focused=true;}
}
const body=new Element({authMode:'login'}),title=new Element(),description=new Element(),password=new Element(),eye=new Element(),closedEye=new Element();
const tabs=['login','signup'].map(v=>new Element({authTab:v})),panels={login:new Element(),signup:new Element()};
const toggle=new Element({authPassword:'login-password'});toggle.querySelector=s=>s==='[data-eye-open]'?eye:closedEye;
body.querySelector=()=>null;
const switches=['login','signup'].map(v=>new Element({authSwitch:v}));
const requests=[];
const document={title:'Sign in · DocoDive',querySelector:s=>s==='[data-reader-auth]'?body:null,
 querySelectorAll:s=>s==='[data-auth-tab]'?tabs:s==='[data-auth-switch]'?switches:s==='[data-auth-password]'?[toggle]:[],
 getElementById:id=>id==='reader-auth-title'?title:id==='reader-auth-description'?description:id==='login-password'?password:panels[id.replace('-tab','')]};
const context={document,fetch:url=>requests.push(url)};
vm.runInNewContext(source,context);
vm.runInNewContext(fields,context);
const event=extra=>Object.assign({preventDefault(){this.prevented=true;}},extra);
(()=>{
 assert.equal(requests.length,0,'Loading sign-in must not trigger availability calls');
 let e=event({key:'ArrowRight'});tabs[0].events.keydown(e);assert.equal(e.prevented,true);assert.equal(panels.login.hidden,true);assert.equal(panels.signup.hidden,false);assert.equal(tabs[1].attrs['aria-selected'],'true');assert.equal(tabs[1].focused,true);assert.match(title.textContent,/Create your account/);assert.match(document.title,/Create/);
 e=event({ctrlKey:true});tabs[0].events.click(e);assert.equal(e.prevented,undefined,'Modified link clicks retain normal navigation');
 switches[0].events.click(event());assert.equal(panels.signup.hidden,true);assert.match(document.title,/Sign in/);
 password.value='synthetic value only';toggle.events.click();assert.equal(password.type,'text');assert.equal(toggle.attrs['aria-pressed'],'true');assert.equal(eye.hidden,true);toggle.events.click();assert.equal(password.type,'password');assert.equal(password.value,'synthetic value only');assert.equal(closedEye.hidden,true);
 assert.equal(requests.length,0,'Signup tabs no longer make availability requests');
 assert.ok(!source.includes('/api/check-availability'));
})();
"""


class ReaderAuthControlTests(unittest.TestCase):
    def test_tabs_password_toggle_and_no_signup_availability_calls(self):
        node = shutil.which('node')
        self.assertIsNotNone(node, 'Node is required to verify browser controls')
        result = subprocess.run([node, '-e', CHECKS, str(ROOT/'static/js/reader-auth.js'),
                                 str(ROOT/'static/js/reader-auth-fields.js')],
                                capture_output=True, text=True, timeout=20)
        self.assertEqual(result.returncode, 0, result.stdout+result.stderr)
