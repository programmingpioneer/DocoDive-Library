"""Loopback-only UI preview. Synthetic test data; never imports app.py or reads configuration."""
import ast
import sys
from pathlib import Path
from flask import render_template, session, redirect, url_for
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'tests')]
from test_admin_studio import StudioTests
from seo import register_seo
case=StudioTests();case.setUp();app=case.app
app.config.update(UI_PREVIEW=True,DEBUG=False,SESSION_COOKIE_NAME='docodive_preview')
register_seo(app,case.svc)
app.jinja_env.filters['slugify']=lambda value:str(value).lower().replace(' ','-')
source=ast.parse((ROOT/'tests/test_admin_studio.py').read_text(encoding='utf-8'))
method=next(n for n in ast.walk(source) if isinstance(n,ast.FunctionDef) and n.name=='test_public_pages_render_metadata_and_javascript')
context={}
for n in method.body:
    if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id in ('book','context'):
        exec(compile(ast.Module(body=[n],type_ignores=[]),'preview-context','exec'),context)
values=context['context']
@app.get('/preview/studio')
def preview_studio():
    session.update(studio_user_id=1,studio_token='test-session')
    return redirect(url_for('admin.admin_dashboard'))
@app.get('/preview/public')
def preview_public():
    session.pop('user_id',None)
    return redirect('/')
app.view_functions['home']=lambda:render_template('user/index.html',**values)
app.view_functions['user_login']=lambda:render_template('user/auth.html',mode='login')
app.view_functions['user_signup']=lambda:render_template('user/auth.html',mode='signup')
@app.get('/preview/verify')
def preview_verify():return render_template('admin/admin_verify.html')
if __name__=='__main__':
    print('Synthetic UI preview: http://127.0.0.1:5011 | no real database/email/configuration')
    app.run(host='127.0.0.1',port=5011,use_reloader=False,debug=False,load_dotenv=False)
