import json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parent
class DeploymentTests(unittest.TestCase):
 def test_snapshot_matches_course(self):
  d=json.loads((ROOT/'data/azure-deployment-snapshot.json').read_text());text=(ROOT/'deployment.md').read_text(encoding='utf-8');course=json.loads((ROOT/'data/course.json').read_text(encoding='utf-8'))
  web=next(a for a in d['apps'] if a['name']=='dia-demo-web');live=next(t['revisionName'] for t in web['traffic'] if t['weight']==100)
  self.assertIn(live,text);self.assertNotEqual(live,web['latest']);self.assertIn(d['confirmed_worker']['image'][0],text)
  for app in d['apps'][1:]:self.assertIn(app['ready'],text);self.assertIn(app['image'][0],text)
  self.assertIn('BadGateway',text);self.assertIn('not freshly tested',text);self.assertIn('approved=false',text)
  self.assertIn('What is deployed',course['deployment'])
  for unit in course['units']:self.assertIn('Azure deployment snapshot',unit['text']);self.assertNotIn('Current deployment is unverified.',unit['text'])
 def test_no_environment_payloads(self):
  d=json.loads((ROOT/'data/azure-deployment-snapshot.json').read_text());self.assertNotIn('DIA_WEB_SETTINGS=',json.dumps(d));self.assertNotIn('password',json.dumps(d).lower());self.assertNotIn('connectionstring',json.dumps(d).lower())
if __name__=='__main__':unittest.main()
