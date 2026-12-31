from unittest import TestCase
from unittest.mock import patch

import buglens as b


class PatternTests(TestCase):
    title = 'Application crashes when uploading large files'
    other = 'Uploading a 100 MB document causes the app to close'

    def test_offline(self):
        with patch.object(b, 'request') as req:
            review = b.triage(dict(title=self.title, sample='upload',
                                   body='Windows 11 · Python 3.12 · Package 2.3.1'))
            req.assert_not_called()
        match = review['refs'][review['citations'][0]-1]
        self.assertEqual(review['label'], 'Possible duplicate')
        self.assertLess(match['score'], 15)
        self.assertEqual(match['pattern'], ['upload', 'crash'])
        self.assertEqual(match['differences'], [('OS','Windows 11','Ubuntu 22.04'),
                                                ('Python','3.12','3.10'),('Package','2.3.1','2.3.0')])
        self.assertIn('Ubuntu', review['reply'])
        self.assertTrue(any(r['lead'] for r in review['refs']))

    def test_conflicting_wording(self):
        for alternate in ['Application freezes when uploading large files',
                          'Application crashes when downloading large files',
                          'Application no longer crashes when uploading large files']:
            refs = b.evidence(self.title, [dict(title=alternate)])
            self.assertTrue(refs[0]['conflict'])
            self.assertNotEqual(b.local(self.title,'',refs)['label'], 'Possible duplicate')

    def test_ambiguous(self):
        self.assertEqual(b.environment('Linux or Windows 11, Python 3.11 and Python 3.12'), {})
        self.assertFalse(b.fingerprint('Upload and download both freeze'))
        self.assertEqual(b.environment('Node.js v20.1.2 since 1.9'), {'Node.js':'20.1.2'})

    @patch.object(b,'request')
    def test_expanded(self,req):
        req.side_effect=[dict(items=[]),dict(items=[dict(title=self.other,html_url='https://github.com/a/b/issues/2')])]
        review=b.triage(dict(title=self.title,github=True,repo='a/b'))
        self.assertEqual(review['label'],'Possible duplicate')
        self.assertIn('upload in:title',review['searches'][1])

    @patch.object(b,'keys',return_value=('','fake'))
    @patch.object(b,'request')
    def test_web_excerpt(self,req,keys):
        text='Check the upload limit before retrying.'
        req.return_value=dict(results=[dict(title=self.other,content=text,url='https://example.org/upload')])
        review=b.triage(dict(title=self.title,web=True))
        self.assertEqual(review['refs'][0]['lead'],text)
        self.assertNotEqual(review['label'],'Possible duplicate')
        self.assertNotIn(text,review['reply'])

    def test_weak_or_unsafe_extracts(self):
        for title,content in [('Unrelated settings','Check the upload limit.'),
                              (self.other,'Check the password and run this command.')]:
            self.assertFalse(b.evidence(self.title,[dict(provider='Tavily',title=title,content=content)])[0]['lead'])

    def test_empty_missing_fields(self):
        self.assertFalse(b.evidence(self.title,[dict(title=self.other)],'Windows 11')[0]['differences'])

    def test_upload_line_breaks(self):
        import ast
        line = next(x for x in b.PAGE.splitlines() if x.startswith('upload:'))
        _, body = ast.literal_eval(line.partition(':')[2].rstrip(','))
        self.assertNotIn(r'\n', body)
        self.assertIn('\n\nSteps to reproduce\n1. Select a 100 MB document.\n2. Click Upload.\n\nExpected:', body)
        self.assertIn('\nActual:', body)
