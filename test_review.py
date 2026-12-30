from unittest import TestCase
from unittest.mock import patch
import buglens as b

class ReviewDesk(TestCase):
    @patch.object(b,'request')
    def test_inbox(self,req):
        def report(n,body):
            return dict(number=n,title='Report',html_url='https://github.com/a/b/issues/'+str(n),body=body,comments=1)
        req.return_value=[report(1,None),report(2,'Windows 11, version 2.0'),dict(pull_request={})]
        self.assertEqual([x['number'] for x in b.inbox('a/b')],[2,1])
    def test_bad_repo(self):
        with self.assertRaises(ValueError): b.inbox('a/b?url=example')
    @patch.object(b,'request')
    def test_only_github(self,req):
        req.return_value=dict(items=[dict(title='App closes',html_url='https://github.com/a/b/issues/2',body='ValueError on Linux 1.2')])
        result=b.triage(dict(repo='a/b',github=True,title='Loading data',body='ValueError on Windows 1.4'))
        self.assertEqual(req.call_count,1)
        self.assertEqual(result['status'],{'GitHub':'OK'})
        self.assertEqual(result['label'],'Possible duplicate')
        self.assertIn('1.4 and 1.2',result['reply'])
        self.assertIn('ValueError',result['reason'])
    def test_comparison(self):
        r=b.triage(dict(title='CSV export drops accented names',body='Windows 11 version 2.3.1',sample='export'))
        self.assertEqual(r['refs'][0]['compare'][0],('Versions','2.3.1','2.3.0'))
    @patch.object(b,'request')
    def test_own_issue(self,req):
        url='https://github.com/a/b/issues/7'
        req.return_value=dict(items=[dict(title='Loading data',html_url=url)])
        self.assertFalse(b.triage(dict(github=True,repo='a/b',title='Loading data',url=url))['refs'])
    def test_no_mixing(self):
        with self.assertRaises(ValueError): b.triage(dict(repo='a/b',github=True,title='test',sample='export'))
