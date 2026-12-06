"""Reproducible source/render checks; never import configured app.py or connect services."""
from pathlib import Path
import json
import re
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'scripts')]
from studio_design_preview import create_preview_app, check_preview, SCREENS
from bs4 import BeautifulSoup


def audit():
    paths=list((ROOT/'templates/admin').glob('*.html'))
    paths += [ROOT/name for name in ('static/css/admin.css','static/css/workspace.css','static/js/admin.js','static/js/admin-chart.js')]
    encoding=[];colors=[];legacy=[];settings=[]
    for path in paths:
        source=path.read_text(encoding='utf-8-sig')
        if re.search(r'\u00c3|\u00e2\u20ac|\ufffd',source):encoding.append(str(path.relative_to(ROOT)))
        if re.search(r'#[0-9a-fA-F]{3,8}\b|rgba?\(|hsla?\(',source):colors.append(str(path.relative_to(ROOT)))
        if 'bi-' in source:legacy.append(str(path.relative_to(ROOT)))
        if any(term in source for term in ('admin.settings','admin/settings.html','Site content & settings','Site and content settings')):settings.append(str(path.relative_to(ROOT)))
    app=create_preview_app();render_checks=check_preview(app);client=app.test_client();pages=[]
    from flask import url_for
    with app.test_request_context():
        urls=[(name,endpoint,scope,url_for(endpoint,**params)) for name,endpoint,_template,scope,params in SCREENS]
    for name,endpoint,scope,url in urls:
        doc=BeautifulSoup(client.get(url+'?fixture=populated').get_data(as_text=True),'html.parser')
        main=doc.find('main')
        missing_headers=[h.get_text(' ',strip=True) for h in main.select('h2,h3') if not h.find('svg') and not h.find_parent(class_='studio-auth-story')]
        missing_actions=[el.get_text(' ',strip=True) for el in main.select('button,a.btn') if not el.find('svg')]
        pages.append(dict(page=name,url=url,graphs=len(main.select('[data-studio-chart]')),
                          skeleton=doc.select_one('#page-loader')['data-skeleton-layout'],
                          headers_without_icons=missing_headers,actions_without_icons=missing_actions))
    return dict(render_checks=render_checks,source=dict(mojibake=encoding,component_color_literals=colors,
                legacy_icon_fonts=legacy,removed_editor_runtime_refs=settings,
                palette_definitions='static/css/admin-tokens.css (literal colours are defined here only)',
                excluded='Historical supplied design exports, documentation and intentional removed-route regression tests'),pages=pages,
                browser_matrix='Not established by this script. Requires actual browser verification.',
                npm_checks='Not applicable: this Flask/Jinja project has no package.json.')


if __name__=='__main__':
    result=audit();print(json.dumps(result,indent=2,ensure_ascii=False))
    if any(result['source'][key] for key in ('mojibake','component_color_literals','legacy_icon_fonts','removed_editor_runtime_refs')):
        raise SystemExit(1)
    if any(p['headers_without_icons'] or p['actions_without_icons'] for p in result['pages']):raise SystemExit(1)
