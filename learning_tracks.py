"""Adapt the canonical lesson catalogue for guides and their exact topic practice.

This module imports data only; it never imports the configured application or
executes learner examples. Returned records are independent of the catalogue.
"""
from copy import deepcopy
from learning_catalog import CATALOG

TRACKS = CATALOG
LEVELS = ('beginner', 'intermediate', 'advanced')


def build_track(slug, module, category):
    source = TRACKS.get(slug, TRACKS['others'])
    level = module if module in LEVELS else 'beginner'
    lessons = deepcopy(source[level])
    for index, item in enumerate(lessons, 1):
        item['id'] = f'lesson-{index}'
        item['docs_label'], item['docs_url'] = item.get('reference', source['reference'])
    practice = []
    for tier in LEVELS:
        for index, lesson in enumerate(source[tier], 1):
            quiz = lesson['quiz']
            choices = list(quiz['options'])
            practice.append(dict(
                id=f'{slug}-{tier}-{index}', topic=lesson['title'], title=lesson['title'],
                level=tier, question=quiz['question'], options=choices,
                answer_index=quiz['answer'], answer=choices[quiz['answer']],
                explanation=quiz['explanation'], code=lesson['example'],
                hint=lesson['explanation'], walkthrough=lesson['check'],
                guide_url=f'/learn/{slug}/{tier}#lesson-{index}',
            ))
    return dict(
        subject=category, introduction=source['intro'], lessons=lessons,
        practice_items=practice,
        level_items=[deepcopy(item) for item in practice if item['level'] == level],
        practice_ids=[item['id'] for item in practice],
        practice_key=f'docodive_topics_v1_{slug}',
        reference=source['reference'], reviewed='12 November 2026', specific=slug in TRACKS,
    )
