"""Exercise the bell renderer with legacy stored text and an inert offline DOM."""
import json
import shutil
import subprocess
import unittest
from pathlib import Path
from jinja2 import ChoiceLoader, DictLoader, Environment, FileSystemLoader, select_autoescape
from notification_text import notification_text

ROOT = Path(__file__).resolve().parents[1]
NODE = shutil.which('node') or str(Path.home() / '.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe')
CHECKS = r'''
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
class Element {
  constructor(tag){this.tagName=tag;this.children=[];this.dataset={};this.style={};this.textContent='';}
  append(...children){this.children.push(...children);} replaceChildren(...children){this.children=children;}
  setAttribute(){} addEventListener(){} getAttribute(){return 'true';}
  set innerHTML(value){throw Error('Notification data must never use innerHTML');}
}
const list=new Element('div'),status=new Element('p'),badge=new Element('span'),mark=new Element('button'),bell=new Element('button');
badge.dataset.unreadCount='1';
const nodes={notifList:list,notifStatus:status,notifBadge:badge,notifMarkAll:mark,notificationBell:bell};
const document={readyState:'complete',getElementById:id=>nodes[id]||null,createElement:tag=>new Element(tag),addEventListener(){}};
const notifications=JSON.parse(process.argv[2]).map((message,i)=>({id:i+1,type:'approval',message,is_read:i>0}));
const window={addEventListener(){}};
vm.runInNewContext(fs.readFileSync(process.argv[1],'utf8'),{document,window,
  fetch:async()=>({ok:true,status:200,redirected:false,json:async()=>({items:notifications,unread:1})})});
function find(node,cls){if(node.className===cls)return node;for(const child of node.children){const match=find(child,cls);if(match)return match;}}
(async()=>{
 await window.updateNotifications();
 assert.equal(list.children.length,5);
 const messages=list.children.map(row=>find(row,'notif-dd-status').textContent);
 assert.deepEqual(messages,['A & B has been approved','A book was not approved','Reader replied Nice “book”','C++ <T> & 2 < 3','Book approved']);
 console.log('PASS legacy approval/rejection/reply text stays readable without HTML rendering');
})().catch(error=>{console.error(error);process.exitCode=1;});
'''


class NotificationPreviewTextTests(unittest.TestCase):
    def test_legacy_messages_are_cleaned_before_text_content_rendering(self):
        messages = [
            '<strong>A &amp; B</strong> has been approved',
            '&lt;strong&gt;A book&lt;/strong&gt; was not approved',
            '<strong>Reader</strong> replied<br><small>Nice &ldquo;book&rdquo;</small>',
            'C++ <T> & 2 < 3',
            'Book<script>alert(1)</script><img src=x onerror=alert(1)> approved',
        ]
        payload = json.dumps([notification_text(message) for message in messages])
        result = subprocess.run([NODE, '-e', CHECKS, str(ROOT / 'static/js/notification-menu.js'), payload],
                                cwd=ROOT, capture_output=True, text=True, encoding='utf-8', timeout=20)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_inbox_autoescapes_normalized_text_without_dropping_angle_bracket_titles(self):
        env = Environment(loader=ChoiceLoader([
            DictLoader({'user/base.html': '{% block content %}{% endblock %}'}),
            FileSystemLoader(ROOT / 'templates')]), autoescape=select_autoescape(['html']))
        messages = [notification_text('<strong>A &amp; B</strong> has been approved'),
                    notification_text('C++ <T> & 2 < 3'),
                    notification_text('<reader-note onclick="bad()">Plain text</reader-note>')]
        notifications = [dict(id=index, is_read=False, type='approval', created_at=None,
                              actor_name='DocoDive', message=text, link='/books')
                         for index, text in enumerate(messages)]
        html = env.get_template('user/notifications.html').render(notifications=notifications)
        self.assertIn('A &amp; B has been approved', html)
        self.assertIn('C++ &lt;T&gt; &amp; 2 &lt; 3', html)
        self.assertIn('&lt;reader-note', html)
        self.assertNotIn('<reader-note', html)


if __name__ == '__main__':
    unittest.main()
