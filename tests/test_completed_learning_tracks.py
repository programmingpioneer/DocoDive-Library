"""Exercise actual fallback route rendering without configured services."""
from pathlib import Path
from html import unescape
from html.parser import HTMLParser
import json
from types import SimpleNamespace
import unittest
from jinja2 import ChoiceLoader, DictLoader, Environment, FileSystemLoader
from test_learning_experience import render_module
from learning_tracks import TRACKS, build_track
from learning_content import GENERIC_MODULES

ROOT=Path(__file__).resolve().parents[1]

class PracticeData(HTMLParser):
    def __init__(self, html):
        super().__init__(); self.reading=False; self.raw=''; self.feed(html)
    def handle_starttag(self,tag,attrs):
        if tag=='script' and 'data-topic-data' in dict(attrs):self.reading=True
    def handle_data(self,data):
        if self.reading:self.raw+=data
    def handle_endtag(self,tag):
        if tag=='script':self.reading=False
    @property
    def items(self):return json.loads(self.raw)

class CompletedTrackTests(unittest.TestCase):
    def environment(self):
        env=Environment(loader=ChoiceLoader([DictLoader({'user/base.html': '{% block title %}{% endblock %}{% block meta_description %}{% endblock %}{% block extra_css %}{% endblock %}{% block content %}{% endblock %}{% block scripts %}{% endblock %}'}),FileSystemLoader(ROOT/'templates')]),autoescape=True)
        env.globals.update(url_for=lambda endpoint,**kw:'/static/'+kw.get('filename',''),request=SimpleNamespace(path='/learn/devops/beginner',base_url='https://example.test/learn/devops/beginner',host_url='https://example.test/'))
        return env

    def test_every_new_subject_and_level_renders_worked_lessons_through_the_real_route(self):
        for slug in TRACKS:
            for level in ('beginner','intermediate','advanced'):
                with self.subTest(slug=slug,level=level):
                    html=render_module(slug,level)
                    self.assertNotIn('Coming Soon',html)
                    self.assertIn('Worked example',html)
                    self.assertIn('Check your understanding',html)
                    track=build_track(slug,level,slug)
                    self.assertEqual(len(track['lessons']),20)
                    self.assertEqual([q['topic'] for q in PracticeData(html).items],[x['title'] for x in track['lessons']])
                    for item in track['lessons']:
                        self.assertIn(item['title'],unescape(html))

    def test_practice_covers_exactly_the_sixty_guide_topics_with_explained_answers(self):
        for slug in TRACKS:
            with self.subTest(slug=slug):
                html=render_module(slug,'practice')
                self.assertIn('data-topic-practice',html)
                self.assertNotIn('data-practice-step',html)
                self.assertNotIn('data-track-quiz',html)
                items=PracticeData(html).items
                self.assertEqual(len(items),60)
                self.assertEqual(len({q['id'] for q in items}),60)
                for level in ('beginner','intermediate','advanced'):
                    guide=build_track(slug,level,slug)['lessons']
                    selected=[q for q in items if q['level']==level]
                    self.assertEqual([q['topic'] for q in selected],[x['title'] for x in guide])
                    for index,(question,lesson) in enumerate(zip(selected,guide),1):
                        self.assertEqual(question['guide_url'],f'/learn/{slug}/{level}#lesson-{index}')
                        self.assertEqual(question['question'],lesson['quiz']['question'])
                        self.assertEqual(question['explanation'],lesson['quiz']['explanation'])
                        self.assertEqual(question['walkthrough'],lesson['check'])
                        self.assertEqual(question['code'],lesson['example'])
                        self.assertEqual(question['answer'],question['options'][question['answer_index']])
                self.assertIn('Check answer',html)
                self.assertTrue('No account or leaderboard points are awarded.' in html,'Local-only progress must be explicit.')

    def test_catalogue_has_substantive_unique_lessons_and_valid_questions(self):
        self.assertEqual(len(TRACKS),8)
        for slug,source in TRACKS.items():
            lessons=[item for level in ('beginner','intermediate','advanced') for item in source[level]]
            with self.subTest(slug=slug):
                self.assertEqual(len(lessons),60)
                for field in ('title','explanation','example','task','check'):
                    self.assertEqual(len({item[field] for item in lessons}),60,field)
                self.assertEqual(len({item['quiz']['question'] for item in lessons}),60)
                for item in lessons:
                    self.assertTrue(45<=len(item['explanation'].split())<=80,item['title'])
                    quiz=item['quiz'];self.assertEqual(len(set(quiz['options'])),3)
                    self.assertIn(quiz['answer'],(0,1,2));self.assertTrue(quiz['explanation'].strip())

    def test_copy_and_unknown_subject_fallback_do_not_share_mutable_data(self):
        first=build_track('mathematics','beginner','Maths')
        first['lessons'][0]['title']='Changed'
        self.assertNotEqual(build_track('mathematics','beginner','Maths')['lessons'][0]['title'],'Changed')
        self.assertFalse(build_track('new-subject','advanced','New subject')['specific'])
        first['practice_items'][0]['options'][0]='Changed option'
        self.assertNotEqual(build_track('mathematics','practice','Maths')['practice_items'][0]['options'][0],'Changed option')

    def test_lesson_and_json_rendering_escape_untrusted_markup(self):
        track=build_track('devops','beginner','DevOps')
        hostile='</script><img src=x onerror=alert(1)>'
        track['lessons'][0]['title']=hostile
        track['level_items'][0]['topic']=hostile
        html=self.environment().get_template('user/_structured_track.html').render(
            category='DevOps',category_slug='devops',info=next(m for m in GENERIC_MODULES if m['slug']=='beginner'),track=track)
        self.assertNotIn('<img src=x',html)
        self.assertEqual(PracticeData(html).items[0]['topic'],hostile)

if __name__=='__main__':unittest.main()
