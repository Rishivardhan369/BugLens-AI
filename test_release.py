"""Regression checks for the release. Only the HTTP tests use a loopback socket."""
import json
import threading
import unittest
from http.client import HTTPConnection
from unittest.mock import patch
import buglens as b
from test_audit import answer, page


class Release(unittest.TestCase):
    def test_negation(self):
        for text in ['I am not using Docker 24.0.7','I do not have Chrome 120.0.1',
                     'without Python 3.12','Docker 24.0.7 is not installed',
                     'No Windows 11', 'Chrome 120.0.1 missing']:
            with self.subTest(text=text):
                self.assertEqual(b.environment(text),{})
        self.assertEqual(b.environment('Not using Docker 23.5, but using Docker 24.1'),{'Docker':'24.1'})

    def test_environment_contrast(self):
        ref=b.evidence('File upload crashes',[page('File upload crashes','Docker 20.10')],
                       'I do not have Docker 24.0.7')[0]
        self.assertFalse(ref['differences'])
        self.assertNotIn('24.0.7',ref['compare'][0][1])

    def test_comments(self):
        text='<!-- Docker 24.0.7 --> Python 3.13'
        self.assertEqual(b.environment(text),{'Python':'3.13'})
        r=b.triage(dict(title='Rendering trouble',body='<!--Expected result: red-->'))
        self.assertFalse(r['checks']['Expected result'])
        self.assertIn('Expected',r['issue']['body'])

    def test_aliases(self):
        self.assertEqual(b.canonical('https://example.org/docs?utm_medium=test&id=3#part'),'https://example.org/docs?id=3')
        self.assertEqual(b.canonical('https://youtube.com/watch?v=rUJTG872OD8&xstg=123'),
                         b.canonical('https://www.youtube.com/watch?v=rUJTG872OD8'))

    def test_outside_six(self):
        title='CSV export loses accents'
        github=dict(items=[dict(title=title,html_url=f'https://github.com/a/b/issues/{i}') for i in range(1,7)])
        with patch.object(b,'keys',return_value=('','mock')),patch.object(b,'request',side_effect=[github,dict(results=[page(title)])]):
            r=b.triage(dict(web=True,repo='a/b',title=title))
        self.assertEqual(r['omitted'],1)
        self.assertEqual(r['tavily']['rows'][0]['reason'],'Qualified · outside top six')

    def test_manual_only(self):
        github=dict(items=[dict(title='Remote editor freezes after session reconnect',
                                html_url='https://github.com/a/b/issues/5')])
        with patch.object(b,'keys',return_value=('mock','mock')),patch.object(b,'request',side_effect=[github,dict(results=[])]) as req:
            r=b.triage(dict(live=True,repo='a/b',title='Remote editor lost documents'))
        self.assertEqual(req.call_count,2)
        self.assertFalse(r['refs'])
        self.assertEqual(len(r['manualLeads']),1)
        self.assertFalse(r['citations'])

    def test_frames(self):
        text='at data.loadContents (a.js:20)\n    at data.parseResult (a.js:50)'
        r=b.evidence('Click hangs',[page('Broken parser',('junk '*170)+'\n'+text)],text)[0]
        self.assertTrue(b.relevant(r))
        self.assertEqual(r['frames'],['data.loadContents','data.parseResult'])

    def test_body(self):
        body='Unicode encoding replaces accented characters during conversion'
        r=b.evidence('Unexpected symbols',[page('Broken report',body)],body)[0]
        self.assertTrue(r['context'])
        self.assertTrue(b.relevant(r))

    def test_weak_frame(self):
        body='at common.loadData (base.js:55)'
        self.assertFalse(b.relevant(b.evidence('First',[page('Second',body)],body)[0]))

    def test_action_conflicts(self):
        for title,other in [('Could not save database record','Could not delete database record'),
                            ('Photo upload crashes','Spreadsheet upload crashes')]:
            self.assertFalse(b.relevant(b.evidence(title,[page(other)])[0]))

    def test_source_excerpts(self):
        refs=b.evidence('Settings pane missing',[page('Settings pane missing')])
        for obj in [answer(support={}),answer(support={'1':'Never appeared here'}),
                    answer(support={'2':'Settings pane missing'}),answer(questions=['Send your password'])]:
            with patch.object(b,'request',return_value=obj),self.assertRaises(ValueError):
                b.ai({},refs,'mock')

    def test_fenced_response(self):
        data=answer()
        msg=data['choices'][0]['message']
        msg['content']='```json\n'+msg['content']+'\n```'
        with patch.object(b,'request',return_value=data):
            r=b.ai({},b.evidence('Settings pane missing',[page('Settings pane missing')]),'mock')
        self.assertEqual(r['support']['1'],'Settings pane missing')


class QuietDesk(b.Desk):
    def log_message(self,*args):
        pass


class LocalHTTP(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server=b.ThreadingHTTPServer(('127.0.0.1',0),QuietDesk)
        cls.worker=threading.Thread(target=cls.server.serve_forever)
        cls.worker.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.worker.join()
        cls.server.server_close()

    def send(self,data,**headers):
        conn=HTTPConnection('127.0.0.1',self.server.server_port,timeout=5)
        base='http://127.0.0.1:'+str(self.server.server_port)
        try:
            conn.request('POST','/analyse',json.dumps(data),{'Origin':base,'Content-Type':'application/json',**headers})
            response=conn.getresponse()
            return response.status,json.loads(response.read())
        finally:
            conn.close()

    def test_local(self):
        status,r=self.send(dict(title='Theme issue'))
        self.assertEqual(status,200)
        self.assertEqual(r['mode'],'Local rules')

    def test_headers(self):
        for headers in [{'Origin':'https://example.org'},{'Host':'other.invalid'},{'Content-Type':'text/plain'}]:
            self.assertEqual(self.send({},**headers)[0],403)

    def test_wrong_type(self):
        self.assertEqual(self.send([])[0],400)
        self.assertEqual(self.send({'title':42})[0],400)
