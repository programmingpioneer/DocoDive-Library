"""Real directory and canonical behavior with isolated request boundaries."""
from pathlib import Path
from types import SimpleNamespace
import unittest
from jinja2 import Environment, ChoiceLoader, DictLoader, FileSystemLoader
from test_security_regressions import load_function

ROOT=Path(__file__).resolve().parents[1]

class LearningDiscoveryTests(unittest.TestCase):
    def test_directory_reads_existing_subjects_and_always_closes_cursor(self):
        class Cursor:
            def __init__(self):self.closed=False;self.statements=[]
            def execute(self,sql):self.statements.append(sql)
            def fetchall(self):return [('Python',),('C / C++',)]
            def close(self):self.closed=True
        cursor=Cursor()
        slug=load_function('category_to_slug',dict(re=__import__('re')))
        view=load_function('learning_directory',dict(mysql=SimpleNamespace(connection=SimpleNamespace(cursor=lambda:cursor)),category_to_slug=slug,render_template=lambda name,**kw:(name,kw)))
        name,context=view()
        self.assertEqual(name,'user/learning_directory.html')
        self.assertEqual(context['subjects'],[dict(name='Python',slug='python'),dict(name='C / C++',slug='c-c')])
        self.assertTrue(cursor.closed)
        self.assertEqual(cursor.statements,['SELECT level FROM categories ORDER BY level'])

    def test_real_hub_template_preserves_preferred_origin_and_page_two_canonical(self):
        env=Environment(loader=ChoiceLoader([DictLoader({'user/base.html':'{% block canonical %}{% endblock %}'}),FileSystemLoader(ROOT/'templates')]))
        canonical='https://preferred.example/learn/python?page=2'
        actual=env.get_template('user/learning_hub.html').render(seo_canonical=canonical,request=SimpleNamespace(base_url='https://alias.example/learn/python'))
        self.assertEqual(actual.strip(),canonical)

if __name__=='__main__':unittest.main()
