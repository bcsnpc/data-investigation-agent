"""Course verification. This outer test may read Git; every lab runs in its I/O cage."""
import hashlib,json,re,subprocess,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];L=ROOT/'learn'
sys.path.insert(0,str(L))
from course import PIN

class CourseTests(unittest.TestCase):
    def test_all_core_labs_and_exercises_match_captured_output(self):
        for exercise,name in [(False,'lab-results'),(True,'exercise-results')]:
            run=subprocess.run([sys.executable,'-B',str(L/'labs/run.py'),'--all','--json']+(['--exercise'] if exercise else []),cwd=ROOT,capture_output=True,text=True,timeout=180)
            self.assertEqual(run.returncode,0,run.stdout+run.stderr)
            result=json.loads(run.stdout);expected=json.loads((L/'data'/f'{name}.json').read_text(encoding='utf-8-sig'))
            self.assertEqual(len(result['labs']),68)
            for a,b in zip(result['labs'],expected['labs']):
                self.assertEqual(a['status'],'PASS');self.assertEqual(a['output'],b['output'],a['id'])
            self.assertEqual(result['actual_network_calls'],0);self.assertEqual(result['actual_filesystem_writes'],0)
            self.assertGreater(result['denied_attempts']['network_denied'],0)

    def test_excerpts_links_and_runtime_pin(self):
        cache={}
        for e in json.loads((L/'data/excerpts.json').read_text(encoding='utf-8-sig')):
            if e['file'] not in cache:cache[e['file']]=subprocess.check_output(['git','show',PIN+':'+e['file']],cwd=ROOT).decode('utf-8-sig')
            self.assertEqual(e['text'],'\n'.join(cache[e['file']].splitlines()[e['start']-1:e['end']]))
            self.assertEqual(hashlib.sha256(e['text'].encode()).hexdigest(),e['sha256'])
            self.assertIn('/blob/'+PIN+'/'+e['file']+'#L'+str(e['start']),e['url'])
            for n in e['notes']:self.assertTrue(e['start']<=n['line']<=e['end'])
        names=set(subprocess.check_output(['git','ls-tree','-r','--name-only',PIN],cwd=ROOT,text=True).splitlines())
        for p in L.glob('*.md'):
            for f in re.findall(r'https://github.com/bcsnpc/data-investigation-agent/blob/'+PIN+r'/([^\s)#]+)',p.read_text(encoding='utf-8')):self.assertIn(f,names)
        for name,expected in json.loads((L/'data/runtime-hashes.json').read_text(encoding='utf-8-sig')).items():
            self.assertEqual(hashlib.sha256((ROOT/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest(),expected,name)

    def test_course_structure_and_output(self):
        data=json.loads((L/'data/course.json').read_text(encoding='utf-8-sig'));self.assertEqual(len(data['paths']),4);self.assertEqual(len(data['modules']),17);self.assertEqual(len(data['units']),68)
        outputs={r['id']:r['output'].rstrip() for r in json.loads((L/'data/lab-results.json').read_text(encoding='utf-8-sig'))['labs']}
        for u in data['units']:
            text=(L/'units'/f'{u["id"]}.md').read_text(encoding='utf-8');self.assertEqual(text,u['text']);self.assertIn(outputs[u['id']],text)
            for heading in ['Objectives','Understand','Real code','Try it','Change and observe','If someone asks','Key terms']:self.assertIn('## '+heading,text)
            self.assertGreater(u['minutes'],0)
        for m in data['modules']:self.assertEqual(len(m['units']),4);self.assertTrue(5<=len(m['quiz'])<=8)

    def test_secret_signatures_and_offline_page(self):
        # Concrete secret formats; names, dummy fixtures and code identifiers are not values.
        forbidden=[r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----',r'\bsk-ant-[A-Za-z0-9_-]{20,}',r'\bsk-proj-[A-Za-z0-9_-]{20,}',r'AccountKey=[A-Za-z0-9+/]{20,}',r'SharedAccessSignature=sv=',r'(?i)(?:password|client_secret)\s*[:=]\s*["\'][^"\'\n]{20,}["\']']
        for p in L.rglob('*'):
            if p.suffix not in ('.md','.html','.json'):continue
            text=p.read_text(encoding='utf-8-sig')
            for pattern in forbidden:self.assertIsNone(re.search(pattern,text),str(p)+' matched '+pattern)
        site=(L/'site/dia-learn.html').read_text(encoding='utf-8');self.assertIn("connect-src 'none'",site)
        self.assertNotRegex(site,r'<(?:script|link|iframe)[^>]+(?:src|href)=["\']https?://')
        self.assertNotIn('/*COURSE_DATA*/',site)

if __name__=='__main__':unittest.main(verbosity=2)
