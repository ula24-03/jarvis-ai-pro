import base64, json, os, unittest, urllib.request, threading, tempfile
from io import BytesIO
from pathlib import Path
from unittest.mock import patch
from jarvis import features as f, server as j

class FeatureTests(unittest.TestCase):
    def test_text(self):
        r=f.extract_document('sample.txt',base64.b64encode('Salom dunyo'.encode()).decode())
        self.assertEqual(r['text'],'Salom dunyo'); self.assertFalse(r['truncated'])
    def test_truncate(self):
        self.assertTrue(f.extract_document('a.md',base64.b64encode(b'x'*13000).decode())['truncated'])
    def test_bad_document(self):
        for n,d in [('x.exe','YQ=='),('x.txt','!'),('x.pdf','YQ==')]:
            with self.assertRaises(ValueError): f.extract_document(n,d)
    def test_pdf_mock(self):
        with patch.object(f.shutil,'which',return_value='/usr/bin/pdftotext'),patch.object(f.subprocess,'run') as run:
            run.return_value.stdout=b'PDF text';r=f.extract_document('x.pdf',base64.b64encode(b'%PDF-1.4 fake').decode());self.assertEqual(r['text'],'PDF text');self.assertEqual(r['page_limit'],12)
    def test_wiki_mock(self):
        response=BytesIO(json.dumps({'query':{'pages':[{'pageid':4,'title':'Example','extract':'Content','index':1,'fullurl':'https://evil.test'}]}}).encode())
        with patch.object(f.urllib.request,'build_opener') as op:
            op.return_value.open.return_value=response
            r=f.wiki_search('test','en');self.assertEqual(r[0]['url'],'https://en.wikipedia.org/?curid=4')
    def test_invalid_search(self):
        with self.assertRaises(ValueError): f.wiki_search('x','evil')
    def test_cloud_disabled(self):
        with patch.dict(os.environ,{},clear=True): self.assertIsNone(f.cloud_config())
    def test_cloud_reject_insecure(self):
        with patch.dict(os.environ,{'JARVIS_CLOUD_URL':'http://example.com','JARVIS_CLOUD_KEY':'test','JARVIS_CLOUD_MODEL':'m'}): self.assertIsNone(f.cloud_config())
    def test_cloud_stream_single_prompt(self):
        response=BytesIO(b'data: {"choices":[{"delta":{"content":"ok"}}]}\n\ndata: [DONE]\n')
        with patch.dict(os.environ,{'JARVIS_CLOUD_URL':'https://example.com/v1/chat/completions','JARVIS_CLOUD_KEY':'fake','JARVIS_CLOUD_MODEL':'m'}),patch.object(f.urllib.request,'build_opener') as op:
            op.return_value.open.return_value=response
            self.assertEqual(list(f.cloud_stream('question','system')),['ok']); req=op.return_value.open.call_args.args[0];self.assertEqual(len(json.loads(req.data)['messages']),2)

class RouteTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.old=j.DB; j.DB=Path(self.tmp.name)/'x.db'; self.s=j.ThreadingHTTPServer(('127.0.0.1',0),j.Handler); self.t=threading.Thread(target=self.s.serve_forever,daemon=True);self.t.start()
    def tearDown(self):
        self.s.shutdown();self.s.server_close();self.t.join();j.DB=self.old;self.tmp.cleanup()
    def post(self,path,data):
        req=urllib.request.Request('http://127.0.0.1:'+str(self.s.server_port)+path,data=json.dumps(data).encode(),headers={'Host':'127.0.0.1:8090','Content-Type':'application/json'})
        with urllib.request.urlopen(req,timeout=4) as r: return r.read()
    def test_cloud_needs_consent(self):
        with patch.object(f,'cloud_config',return_value=('a','b','c')):
            with self.assertRaises(urllib.error.HTTPError) as err: self.post('/api/chat',{'message':'x','mode':'cloud'})
            self.assertEqual(err.exception.code,400)
    def test_cloud_no_history(self):
        j.save('secret','old')
        with patch.object(f,'cloud_config',return_value=('a','b','c')),patch.object(f,'cloud_stream',return_value=iter(['remote'])) as m,patch.object(j,'ready',side_effect=AssertionError('local AI called')):
            data=self.post('/api/chat',{'message':'question','mode':'cloud','consent':True});self.assertIn(b'remote',data); self.assertEqual(m.call_args.args[0],'question');self.assertEqual(len(j.history()),2)
    def test_document_no_history(self):
        with patch.object(j,'ready',return_value=True),patch.object(j,'stream',return_value=iter(['analysis'])):
            data=self.post('/api/chat',{'message':'document text','mode':'document'});self.assertIn(b'analysis',data);self.assertEqual(j.history(),[])
    def test_document_endpoint(self):
        data=self.post('/api/document',{'name':'doc.txt','data':'aGVsbG8='});self.assertEqual(json.loads(data)['text'],'hello')
    def test_search_endpoint(self):
        with patch.object(f,'wiki_search',return_value=[{'title':'x'}]) as m:
            self.assertEqual(json.loads(self.post('/api/search',{'query':'x','language':'en'}))['results'][0]['title'],'x');m.assert_called_once_with('x','en')
