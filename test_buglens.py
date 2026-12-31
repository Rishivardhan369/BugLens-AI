import unittest
from unittest.mock import patch
import buglens as b

class Review(unittest.TestCase):
    def test_sample(self):
        r=b.triage(dict(title='CSV export drops accented names',sample='export'))
        self.assertEqual(r['label'],'Possible duplicate')
        self.assertEqual(r['citations'],[1])
    def test_missing(self):
        r=b.triage(dict(title='Oops'))
        self.assertEqual(r['label'],'Needs details')
        self.assertFalse(any(r['checks'].values()))
    def test_env(self):
        self.assertEqual(b.triage(dict(title='Reset',body='Only on Windows'))['label'],'Environment difference')
    def test_private(self):
        self.assertEqual(b.clean('a@example.org token=secret'), '[removed] [removed]')
    def test_import(self):
        with patch.object(b,'request',return_value=dict(title='test',body=None)):
            self.assertEqual(b.read_issue('https://github.com/a/b/issues/1')['body'],'')
        with self.assertRaises(ValueError): b.read_issue('https://example.org/a/b/issues/1')
    def test_links(self):
        self.assertFalse(b.evidence('x',[dict(url='javascript:alert(1)')]))
    @patch.object(b,'keys',return_value=('fake','fake'))
    def test_services(self,_):
        issue='https://github.com/a/b/issues/1'
        def mock(url,data=None,token=''):
            if 'api.github' in url: return dict(items=[dict(html_url=issue,title='test')])
            if 'api.tavily' in url: return dict(results=[dict(title='Settings pane missing',url='https://example.org/settings')])
            self.assertIn('Settings',data['messages'][1]['content'])
            obj=dict(label='Needs details',reason='Missing version.',reply='Which version?',questions=['Version?'],support={'1':'Settings pane missing'},citations=[1])
            return dict(choices=[dict(message=dict(content=b.json.dumps(obj)))])
        with patch.object(b,'request',side_effect=mock):
            r=b.triage(dict(title='Settings pane missing',live=True,repo='a/b',url=issue))
            self.assertEqual(r['mode'],'Nebius')
            self.assertEqual(r['citations'],[1])
            self.assertEqual(len(r['refs']),1)
    @patch.object(b,'keys',return_value=('fake','fake'))
    def test_outage(self,_):
        with patch.object(b,'request',side_effect=TimeoutError):
            r=b.triage(dict(title='test',live=True))
            self.assertEqual(r['mode'],'Local rules')
            self.assertNotEqual(r['status']['Nebius'],'OK')
if __name__=='__main__': unittest.main()
