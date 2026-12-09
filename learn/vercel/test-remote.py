import subprocess,sys,json,time
from pathlib import Path
url=sys.argv[1]; results=[]
for path in ['/','/index.html','/dia-learn.html','/unit/01_01','/assets/app.js','/private/course.html','/api/site','/robots.txt','/random','/login']:
 p=subprocess.run(['npx.cmd','vercel','curl',path,'--deployment',url,'--','-sS','-i'],capture_output=True,text=True,encoding='utf-8',errors='replace',cwd=Path(__file__).parent)
 body=p.stdout
 assert p.returncode==0,(path,'CLI failed')
 assert not any(x in body for x in ['COURSE_DATA','Objectives','function show(','import unittest']),path
 assert '303' in body or 'DIA Learn, private' in body,(path,body[:100])
 results.append({'path':path,'protected':True})
print(json.dumps(results))
