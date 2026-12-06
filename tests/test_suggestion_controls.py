"""Regression checks for public suggestion and discussion controls."""
from pathlib import Path
import shutil
import subprocess
import unittest

ROOT=Path(__file__).resolve().parents[1]
NODE=shutil.which('node') or str(Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe')
CHECKS=r"""
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
assert.ok(fs.existsSync(process.argv[1]),'Suggestion controller is not implemented');
const source=fs.readFileSync(process.argv[1],'utf8');
function browser(ok=true, delayed=false){
 const records={count:7},messages=[],calls=[];let resets=0, release;
 const gate=new Promise(resolve=>release=resolve);
 const button={disabled:false,attrs:{},classes:new Set(),setAttribute(k,v){this.attrs[k]=v;},querySelector(s){return s==='.like-count'?{get textContent(){return records.count;},set textContent(v){records.count=v;}}:null;}};
 button.classList={add:c=>button.classes.add(c),remove:c=>button.classes.delete(c),contains:c=>button.classes.has(c)};
 const field={value:'A revised suggestion'},message={textContent:'Original suggestion',classList:{remove(){},add(){}}};
 const document={querySelectorAll:()=>[],addEventListener(){},getElementById:id=>id==='suggestions-config'?{textContent:JSON.stringify({loggedIn:true,userId:1,moderator:false,ids:[]})}:id==='edit-textarea-7'?field:id==='message-7'?message:{classList:{add(){},remove(){}}}};
 const scope={document,window:{location:{href:'http://127.0.0.1/feedback'}},console,URLSearchParams,encodeURIComponent,alert:m=>messages.push(m),setButtonLoading(){},resetButton(){resets++;},showAuthModal(){},fetch:async(url,options)=>{calls.push({url,options});if(delayed)await gate;return {ok,redirected:false,json:async()=>({liked:true,count:8})};}};
 vm.createContext(scope);vm.runInContext(source,scope);
 return{release,scope,button,records,messages,calls,message,get resets(){return resets;}};
}
(async()=>{
 let b=browser(false);await b.scope.toggleLike(7,b.button);assert.equal(b.records.count,7);assert.equal(b.button.classes.has('liked'),false);assert.ok(b.messages.length);assert.equal(b.button.disabled,false);
 b=browser();await b.scope.toggleLike(7,b.button);assert.equal(b.records.count,8);assert.equal(b.button.attrs['aria-pressed'],'true');
 b=browser();await b.scope.saveEditFeedback({target:{closest:()=>b.button}},7);assert.equal(b.calls[0].url,'/feedback/7/edit');assert.equal(b.message.textContent,'A revised suggestion');assert.equal(b.resets,1);
 b=browser(false);await b.scope.saveEditFeedback({target:{closest:()=>b.button}},7);assert.equal(b.message.textContent,'Original suggestion');assert.equal(b.resets,1);
 b=browser(true,true);const pending=b.scope.toggleLike(7,b.button);
 assert.equal(b.records.count,8);assert.equal(b.button.attrs['aria-pressed'],'true');
 await b.scope.toggleLike(7,b.button);assert.equal(b.calls.length,1);
 b.release();await pending;assert.equal(b.records.count,8);assert.equal(b.button.disabled,false);
 b=browser(false,true);b.button.classes.add('liked');const failed=b.scope.toggleReplyLike(9,b.button);
 assert.equal(b.records.count,6);b.release();await failed;
 assert.equal(b.records.count,7);assert.equal(b.button.attrs['aria-pressed'],'true');
 console.log('6 suggestion vote/edit scenarios passed');
})().catch(e=>{console.error(e);process.exitCode=1;});
"""

DISCUSSION_CHECKS = r"""
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const source = fs.readFileSync(process.argv[1], 'utf8');

function element() {
  const attributes = new Map();
  return {
    hidden: true, dataset: {}, textContent: '', innerHTML: '', events: {},
    getAttribute: key => attributes.get(key),
    setAttribute: (key, value) => attributes.set(key, value),
    addEventListener(name, callback) { this.events[name] = callback; },
    focus() { this.focused = true; }
  };
}

function browser(responses) {
  const discussion = element();
  discussion.dataset.suggestionDiscussion = '7';
  discussion.setAttribute('aria-expanded', 'false');
  const panel = element();
  const status = element();
  const content = element();
  const retry = element();
  retry.dataset.discussionRetry = '7';
  panel.querySelector = selector => ({
    '[data-discussion-status]': status, '[data-discussion-replies]': content,
    '[data-discussion-retry]': retry
  })[selector];
  const composer = element();
  composer.dataset.feedbackId = '7';
  const submitButton = Object.assign(element(), {disabled: false});
  const draft = Object.assign(element(), {value: 'A discussion reply.'});
  const composerError = element();
  composer.querySelector = selector => ({
    'button[type="submit"]': submitButton, textarea: draft,
    '[data-discussion-reply-error]': composerError
  })[selector];
  const search = Object.assign(element(), { value: '' });
  const count = element();
  const empty = element();
  const board = element();
  board.querySelector = selector => ({
    '[data-suggestion-search]': search, '[data-suggestion-count]': count,
    '[data-suggestion-empty]': empty
  })[selector];
  board.querySelectorAll = () => [];
  const ready = {};
  const document = {
    getElementById: id => ({
      'replies-7': panel,
      'suggestions-config': {textContent: '{"loggedIn":false}'}
    })[id],
    querySelector: selector => selector === '[data-suggestion-board]' ? board : discussion,
    querySelectorAll: selector => selector === '[data-discussion-reply-form]' ? [composer] : [],
    addEventListener: (name, listener) => { ready[name] = listener; }
  };
  const requests = [];
  const scope = {
    document, location: {hash: ''}, window: {}, console, URLSearchParams,
    setButtonLoading: button => { button.disabled = true; },
    resetButton: button => { button.disabled = false; },
    fetch: async url => {
      requests.push(url);
      return responses.shift();
    }
  };
  vm.runInNewContext(source, scope);
  ready.DOMContentLoaded();
  const click = target => board.events.click({target: {
    closest: selector => ({
      '[data-suggestion-discussion]': discussion,
      '[data-discussion-retry]': retry
    })[selector] === target ? target : null
  }});
  return {discussion, panel, status, retry, requests, submitButton, draft, composerError,
    click: () => click(discussion),
    retryClick: () => click(retry),
    submit: () => composer.events.submit.call(composer, {preventDefault() {}})
  };
}

const emptyResponse = {ok: true, json: async () => []};
const failure = {ok: false};

(async () => {
  let page = browser([emptyResponse]);
  await page.click();
  assert.equal(page.panel.hidden, false);
  assert.equal(page.discussion.getAttribute('aria-expanded'), 'true');
  assert.equal(page.status.textContent, 'No discussion replies yet.', 'A successful empty response needs a visible state');
  await page.click();
  assert.equal(page.panel.hidden, true);
  await page.click();
  assert.deepEqual(page.requests, ['/api/feedback/7/replies'], 'An empty success can be reused');

  page = browser([failure, emptyResponse]);
  await page.click();
  assert.match(page.status.textContent, /temporarily unavailable/);
  assert.equal(page.retry.hidden, false);
  await page.click();
  await page.click();
  assert.equal(page.status.textContent, 'No discussion replies yet.', 'A failed response must not be cached');
  assert.equal(page.retry.hidden, true);

  page = browser([failure, emptyResponse]);
  await page.click();
  await page.retryClick();
  assert.equal(page.status.textContent, 'No discussion replies yet.');
  assert.equal(page.discussion.focused, true, 'Retry keeps focus on a visible control');

  let release;
  page = browser([new Promise(resolve => { release = resolve; }), emptyResponse]);
  const loading = page.click();
  assert.match(page.status.textContent, /Loading discussion/);
  await page.click();
  const reopened = page.click();
  assert.equal(page.requests.length, 1, 'A request in flight is reused on reopen');
  await page.click();
  release(emptyResponse);
  await Promise.all([loading, reopened]);
  assert.equal(page.panel.hidden, true, 'A completed request never reopens a collapsed discussion');
  assert.equal(page.discussion.getAttribute('aria-expanded'), 'false');

  page = browser([
    new Promise(resolve => { release = resolve; }),
    {ok: true, json: async () => ({success: true, reply_id: 12})},
    emptyResponse
  ]);
  const posting = page.submit();
  assert.equal(page.submitButton.disabled, true);
  await page.submit();
  assert.deepEqual(page.requests, ['/feedback/7/reply'], 'Submitting twice sends only one request while busy');
  release(failure);
  await posting;
  assert.equal(page.draft.value, 'A discussion reply.', 'A failed post preserves the draft');
  assert.match(page.composerError.textContent, /Could not post your reply/);
  assert.equal(page.submitButton.disabled, false);
  await page.submit();
  assert.deepEqual(page.requests, ['/feedback/7/reply', '/feedback/7/reply', '/api/feedback/7/replies']);
  assert.equal(page.draft.value, '');
  assert.equal(page.panel.hidden, false, 'A successful post opens and refreshes the discussion');
})().catch(error => { console.error(error); process.exitCode = 1; });
"""


class SuggestionControlsTests(unittest.TestCase):
    def test_vote_failure_and_explicit_edit_event(self):
        result=subprocess.run([NODE,'-e',CHECKS,str(ROOT/'static/js/suggestions.js')],cwd=ROOT,capture_output=True,text=True,timeout=20)
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)

    def test_discussion_empty_failure_retry_and_in_flight_reopen(self):
        result = subprocess.run(
            [NODE, '-e', DISCUSSION_CHECKS, str(ROOT / 'static/js/suggestions.js')],
            cwd=ROOT, capture_output=True, text=True, timeout=20,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
