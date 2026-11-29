import io,json,unittest,tempfile
from pathlib import Path
from unittest.mock import patch
from jarvis import server as j

class V5(unittest.TestCase):
    def test_inventory_excludes_private_paths(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); (root/'models').mkdir();(root/'models'/'sample.gguf').write_bytes(b'x'*1024);(root/'models'/'secret.txt').write_text('secret')
            with patch.object(j,'ROOT',root): result=j.model_inventory()
            self.assertEqual([m['name'] for m in result['available']],['sample.gguf']);self.assertNotIn(d,json.dumps(result))
    def test_benchmark_isolated(self):
        data=b'data: {"choices":[{"delta":{"content":"one, two"}}]}\n\ndata: {"timings":{"predicted_per_second":12.5,"predicted_n":3}}\n\ndata: [DONE]\n'
        with patch.object(j.urllib.request,'urlopen',return_value=io.BytesIO(data)) as call,patch.object(j,'db',side_effect=AssertionError('Private DB used')):
            result=j.benchmark();self.assertEqual(result['tokens_per_second'],12.5);self.assertEqual(result['generated_tokens'],3);self.assertGreaterEqual(result['elapsed_ms'],result['first_ms']);self.assertEqual(result['characters'],8)
            req=call.call_args.args[0];body=json.loads(req.data);self.assertEqual(body['max_tokens'],64);self.assertEqual(len(body['messages']),1);self.assertFalse(body['cache_prompt'])
    def test_benchmark_incomplete(self):
        with patch.object(j.urllib.request,'urlopen',return_value=io.BytesIO(b'data: {"choices":[{"delta":{"content":"x"}}]}\n')):
            with self.assertRaises(ValueError):j.benchmark()
    def test_v5_version(self):self.assertEqual(j.VERSION,'5.0.0')
