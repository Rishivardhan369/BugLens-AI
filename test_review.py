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

class GithubLimits(TestCase):
    def check(self,headers,msg):
        import io,json
        err=b.HTTPError('https://api.github.com/',403,'Forbidden',headers,io.BytesIO(json.dumps({'message':msg}).encode()))
        return b.diagnosis(err,1000)
    def test_reset(self):
        msg,end=self.check({'X-RateLimit-Remaining':'0','X-RateLimit-Reset':'1100'},'API rate limit exceeded for 192.0.2.2')
        self.assertEqual(end,1101)
        self.assertIn('IST',msg)
        self.assertNotIn('192.0.2.2',msg)
    def test_retry(self):
        self.assertEqual(self.check({'Retry-After':'90'},'Secondary rate limit')[1],1090)
    def test_permission(self):
        msg,end=self.check({},'Resource not accessible')
        self.assertEqual(end,0)
        self.assertIn('Resource not accessible',msg)
    @patch.object(b,'build_opener')
    def test_cache(self,opener):
        with patch.object(b,'cache',{}):
            opener.return_value.open.return_value.__enter__.return_value.read.return_value=b'[]'
            for i in range(2): b.request('https://api.github.com/repos/a/b/issues')
            self.assertEqual(opener.return_value.open.call_count,1)
    @patch.object(b,'build_opener')
    def test_cooldown(self,opener):
        with patch.object(b,'blocked_until',b.time.time()+10):
            with self.assertRaises(b.GithubProblem): b.request('https://api.github.com/repos/a/c/issues')
            opener.assert_not_called()

class Proposals(TestCase):
    def test_shell_history_title(self):
        r=b.triage(dict(title='Maintain a readline history file for the flask shell'))
        self.assertEqual(r['label'],'Feature request')
        self.assertIn('Proposed change',r['checks'])
        self.assertIn('history',r['reply'])
        self.assertNotIn('operating system',r['reply'])
    def test_regression(self):
        r=b.triage(dict(title='Add contact button crashes on save'))
        self.assertIn('Environment',r['checks'])
        self.assertNotEqual(r['label'],'Feature request')
    def test_body(self):
        r=b.triage(dict(title='Theme picker',body='Please add more themes so that I can see menus.'))
        self.assertTrue(r['checks']['Use case'])
        self.assertNotIn('version',r['reply'])
    @patch.object(b,'request',return_value=dict(items=[]))
    def test_query(self,_):
        r=b.triage(dict(title='Add a theme picker',repo='a/b',github=True))
        self.assertEqual(r['refs'],[])
        self.assertEqual(len(r['searches']),1)
        self.assertEqual(r['status']['GitHub'],'OK')

class RegressionReview(TestCase):
    report=dict(title='GitHub environments: every remote client connection is read-only since 1.151.0 ("This connection is read-only")',
                repo='microsoft/vscode',url='https://github.com/microsoft/vscode/issues/353796',github=True)
    @patch.object(b,'request')
    def test_incidental_matches(self,req):
        titles=['Ensure Automation run on remote scenarios regardless of client connection',
                'Copilot Chat cannot send messages in offline remote environments',
                'GitHub Mobile cannot drive GitHub Environments agent sessions',
                'Unable to select Dev Container from Agents Window']
        req.side_effect=[dict(items=[dict(html_url=self.report['url'])]),dict(items=[
            dict(title=t,html_url='https://github.com/microsoft/vscode/issues/'+str(i+1),body='Different symptom') for i,t in enumerate(titles)])]
        r=b.triage(self.report)
        self.assertEqual(r['label'],'Possible regression')
        self.assertIn('"This connection is read-only"',r['searches'][0])
        self.assertEqual(r['excluded'],4)
        self.assertEqual(r['refs'],[])
        self.assertIn('remote host',r['reply'])
    @patch.object(b,'request')
    def test_exact_message(self,req):
        req.return_value=dict(items=[dict(title='Unable to type',html_url='https://github.com/microsoft/vscode/issues/2',body='x '*500+'This connection is read-only')])
        r=b.triage(self.report)
        self.assertTrue(r['refs'][0]['phrase_match'])
        self.assertEqual(req.call_count,1)
        self.assertIn('This connection is read-only',r['refs'][0]['text'])
    def test_known_good(self):
        r=b.regression('Editor freezes since 3.0','Last known good build 2.8')
        self.assertNotIn('last worked',r['reply'])
    def test_no_version_boundary(self):
        self.assertIsNone(b.regression('Version 1.2.3 on Windows',''))

class IndependentTavily(TestCase):
    @patch.object(b,'keys',return_value=('','test'))
    def test_web_only(self,_):
        with patch.object(b,'request',return_value={'results':[dict(url='https://example.org/doc',title='CSV export docs')]}) as call:
            r=b.triage(dict(web=True,title='CSV export issue',body='do not send my body'))
            self.assertEqual(call.call_count,1)
            self.assertEqual(call.call_args.args[0],'https://api.tavily.com/search')
            self.assertNotIn('do not send',str(call.call_args))
            self.assertEqual(r['mode'],'Local rules')
            self.assertEqual(r['refs'][0]['provider'],'Tavily')
            self.assertEqual(r['tavily']['retained'],1)
            self.assertNotIn('Nebius',r['status'])
    @patch.object(b,'keys',return_value=('nebius','test'))
    def test_failure_no_nebius(self,_):
        with patch.object(b,'request',side_effect=TimeoutError) as call:
            r=b.triage(dict(web=True,title='Export issue'))
            self.assertEqual(call.call_count,1)
            self.assertNotEqual(r['status']['Tavily'],'OK')
            self.assertNotIn('Nebius',r['status'])
    @patch.object(b,'keys',return_value=('',''))
    def test_no_key(self,_):
        with self.assertRaisesRegex(ValueError,'TAVILY_API_KEY'):
            b.triage(dict(web=True,title='test'))
    def test_no_sample(self):
        with self.assertRaises(ValueError):
            b.triage(dict(web=True,title='test',sample='export'))

class SearchAudit(TestCase):
    @patch.object(b,'keys',return_value=('','test'))
    def test_five_results(self,_):
        report=RegressionReview.report
        hit='https://github.com/microsoft/vscode/issues/353668'
        pages=[dict(url=report['url']+'?test=1'),dict(url=hit+'#comment'),dict(url=hit),
               dict(url='https://example.org/docs',title='remote client setup',content='context'),
               dict(url='https://example.org/other',title='unrelated')]
        responses=[dict(items=[dict(html_url=hit,title='Related',body='This connection is read-only')]),dict(results=pages)]
        with patch.object(b,'request',side_effect=responses):
            out=b.triage(dict(report,github=False,web=True))
        self.assertEqual(len(out['refs']),1)
        self.assertEqual(out['refs'][0]['provider'],'GitHub + Tavily')
        audit=out['tavily']
        self.assertEqual(audit['retained'],1)
        self.assertEqual(audit['returned'],5)
        self.assertIn('"This connection is read-only"',audit['query'])
        self.assertEqual([x['reason'] for x in audit['rows']],['Original report','Also found by GitHub [1]','Repeated link','Background only','Below evidence threshold or rank cutoff'])
    def test_untrusted_url(self):
        row=b.audit_web('hello','',[dict(url='https://bad site/x')],[],'test')['rows'][0]
        self.assertEqual(row['url'],'')
