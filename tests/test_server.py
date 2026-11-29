import unittest,tempfile,threading,json,urllib.request
from pathlib import Path
from unittest.mock import patch
from jarvis import server as j
class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.old=j.DB;j.DB=Path(self.tmp.name)/'memory.sqlite3'
        self.s=j.ThreadingHTTPServer(('127.0.0.1',0),j.Handler);self.t=threading.Thread(target=self.s.serve_forever,daemon=True);self.t.start()
    def tearDown(self):
        self.s.shutdown();self.s.server_close();self.t.join();j.DB=self.old;self.tmp.cleanup()
    def post(self,p,mode='fast',path='/api/chat'):
        r=urllib.request.Request('http://127.0.0.1:'+str(self.s.server_port)+path,data=json.dumps({'message':p,'mode':mode}).encode(),headers={'Host':'127.0.0.1:8090','Content-Type':'application/json'})
        with urllib.request.urlopen(r,timeout=3) as f:return [json.loads(x) for x in f]
    def test_greeting_all_modes(self):
        with patch.object(j,'ready',side_effect=AssertionError('AI health called')),patch.object(j,'ai_route',side_effect=AssertionError('AI router called')):
            for mode in ('fast','detail','command','cache'):
                r=self.post('Salom',mode);self.assertEqual(r[-1]['source'],'local');self.assertGreaterEqual(r[-1]['first_ms'],0)
    def test_youtube(self):
        with patch.object(j,'ready',side_effect=AssertionError('AI called')):
            for p in ('You tube ga kir','YouTubega kir','Google','Google Maps ni och'):
                self.assertEqual(self.post(p,'command')[-1]['source'],'rule')
    def test_calculation(self):
        with patch.object(j,'ready',side_effect=AssertionError('AI called')):
            self.assertEqual(self.post('12*5')[0]['text'],'Natija: 60')
    def test_ordinary_question(self):
        with patch.object(j,'ready',return_value=True),patch.object(j,'ai_route',side_effect=AssertionError('router called')),patch.object(j,'stream',return_value=iter(['Sinov ','javobi'])) as s:
            r=self.post('Python nima?','command');self.assertEqual(r[-1]['source'],'qwen');s.assert_called_once()
    def test_cache(self):
        with patch.object(j,'ready',return_value=True),patch.object(j,'stream',return_value=iter(['Sinov javobi'])):
            self.assertEqual(self.post('Python nima?','cache')[-1]['source'],'qwen')
        with patch.object(j,'ready',side_effect=AssertionError('AI called')):
            self.assertEqual(self.post('Python nima?','cache')[-1]['source'],'cache')
    def test_cache_not_used_standard(self):
        j.cache_save('Python nima?','OLD')
        with patch.object(j,'ready',return_value=True),patch.object(j,'stream',return_value=iter(['NEW'])):
            self.assertEqual(self.post('Python nima?')[0]['text'],'NEW')
    def test_clear(self):
        j.cache_save('a','b');j.save('a','b');self.post('','fast','/api/clear');self.assertIsNone(j.cached('a'));self.assertEqual(j.history(),[])
    def test_history(self):
        j.save('old','answer');self.post('Salom');self.assertEqual(j.history()[0]['content'],'old')

    def get(self,path,headers=None):
        req=urllib.request.Request('http://127.0.0.1:'+str(self.s.server_port)+path,headers=headers or {'Host':'127.0.0.1:8090'})
        with urllib.request.urlopen(req,timeout=3) as r:return r.read(),r.headers
    def test_static(self):
        for path,needle in [('/',b'JARVIS AI PRO'),('/static/style.css',b'--a:'),('/static/app.js',b'chatForm')]:
            body,h=self.get(path);self.assertIn(needle,body);self.assertIn("frame-ancestors 'none'",h['Content-Security-Policy'])
    def test_reject_host(self):
        from urllib.error import HTTPError
        with self.assertRaises(HTTPError) as e:self.get('/api/history',{'Host':'example.com'})
        self.assertEqual(e.exception.code,403)
    def test_reject_origin(self):
        from urllib.error import HTTPError
        with self.assertRaises(HTTPError) as e:self.get('/api/history',{'Host':'127.0.0.1:8090','Origin':'https://example.com'})
        self.assertEqual(e.exception.code,403)
    def test_no_file_serving(self):
        from urllib.error import HTTPError
        for path in ('/memory/jarvis.sqlite3','/models/qwen.gguf','/static/../server.py'):
            with self.assertRaises(HTTPError) as e:self.get(path)
            self.assertEqual(e.exception.code,404)
    def test_calculator_rejects_code(self):
        for expr in ('__import__("os")','2**100','[1,2]','1/0'):
            with self.assertRaises((ValueError,ArithmeticError)):j.calculate(expr)
    def test_allowlisted_commands(self):
        self.assertIsNone(j.command_site('YouTube nima?'))
        self.assertIsNone(j.command_site('https://example.com'))
        self.assertIsNone(j.command_site('YouTube ni ochma'))
    def test_ai_offline(self):
        from urllib.error import HTTPError
        with patch.object(j,'ready',return_value=False):
            with self.assertRaises(HTTPError) as e:self.post('Python nima?')
            self.assertEqual(e.exception.code,503)
    def test_stream_protocol(self):
        from io import BytesIO
        mock=BytesIO(b'data: {"choices":[{"delta":{"content":"Hello"}}]}\n\ndata: [DONE]\n')
        with patch.object(j.urllib.request,'urlopen',return_value=mock):
            self.assertEqual(list(j.stream('test')),['Hello'])
    def test_v5_assets(self):
        for path,needle in [('/static/logo.svg',b'<svg'),('/static/workspace.js',b'highlightCode'),('/',b'id="benchRun"')]:
            self.assertIn(needle,self.get(path)[0])
    def test_benchmark_endpoint(self):
        with patch.object(j,'ready',return_value=True),patch.object(j,'benchmark',return_value={'first_ms':5,'elapsed_ms':10}):
            self.assertEqual(self.post('',path='/api/benchmark')[0]['first_ms'],5)
    def test_benchmark_offline(self):
        from urllib.error import HTTPError
        with patch.object(j,'ready',return_value=False):
            with self.assertRaises(HTTPError) as e:self.post('',path='/api/benchmark')
            self.assertEqual(e.exception.code,503)
    def test_model_endpoint(self):
        result=json.loads(self.get('/api/models')[0]);self.assertTrue(result['switch_at_startup']);self.assertIn('available',result)
if __name__=='__main__':unittest.main()
