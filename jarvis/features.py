"""Bounded optional document, web and remote inference helpers."""
import base64
import binascii
import json
import os
import re
import shutil
import subprocess
import tempfile
import urllib.parse
import urllib.request
from pathlib import Path

MAX_FILE = 3 * 1024 * 1024
MAX_TEXT = 12000

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def extract_document(name, encoded):
    if not isinstance(name, str) or not isinstance(encoded, str):
        raise ValueError('Fayl noto‘g‘ri')
    if len(encoded) > (MAX_FILE + 2) // 3 * 4:
        raise ValueError('Fayl 3 MiB dan oshmasin')
    try:
        data = base64.b64decode(encoded, validate=True)
    except (ValueError, binascii.Error) as e:
        raise ValueError('Fayl kodlanishi noto‘g‘ri') from e
    if not data or len(data) > MAX_FILE:
        raise ValueError('Fayl 1 baytdan 3 MiB gacha bo‘lsin')
    suffix = Path(name).suffix.lower()
    if suffix in ('.txt', '.md', '.py', '.js', '.json', '.csv', '.html', '.css', '.log'):
        try:
            content = data.decode('utf-8-sig')
        except UnicodeError as e:
            raise ValueError('UTF-8 matn fayli kerak') from e
    elif suffix == '.pdf':
        if not data.startswith(b'%PDF-'):
            raise ValueError('PDF formati noto‘g‘ri')
        if not shutil.which('pdftotext'):
            raise ValueError('PDF uchun pdftotext (Termux: pkg install poppler) kerak')
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'input.pdf'
            path.write_bytes(data)
            try:
                r = subprocess.run(['pdftotext', '-f', '1', '-l', '12', '-enc', 'UTF-8', str(path), '-'], capture_output=True, timeout=15, check=True)
            except (OSError, subprocess.SubprocessError) as e:
                raise ValueError('PDF matnini olish imkoni bo‘lmadi') from e
            content = r.stdout.decode('utf-8', errors='replace')
    else:
        raise ValueError('PDF yoki UTF-8 matn/kod fayli kerak')
    if not content.strip():
        raise ValueError('Matn topilmadi; skanerlangan PDF uchun OCR mavjud emas')
    return {'text': content[:MAX_TEXT], 'truncated': len(content) > MAX_TEXT, 'page_limit': 12 if suffix == '.pdf' else None}


def wiki_search(query, language='uz'):
    if not isinstance(query, str) or not 1 <= len(query.strip()) <= 160 or language not in ('uz', 'en'):
        raise ValueError('Qidiruv 1–160 belgi, til uz yoki en bo‘lsin')
    host = language + '.wikipedia.org'
    params = urllib.parse.urlencode({'action':'query', 'generator':'search', 'gsrsearch':query.strip(), 'gsrlimit':5, 'prop':'extracts|info', 'exintro':1, 'explaintext':1, 'exchars':500, 'inprop':'url', 'format':'json', 'formatversion':2})
    req = urllib.request.Request('https://' + host + '/w/api.php?' + params, headers={'User-Agent':'JARVIS-AI-PRO/4.0 (local user-requested encyclopedia search)'})
    try:
        with urllib.request.build_opener(NoRedirect()).open(req, timeout=12) as r:
            raw = r.read(512001)
        if len(raw)>512000: raise ValueError('Response too large')
        pages = json.loads(raw).get('query', {}).get('pages', [])
    except (OSError, ValueError, TypeError) as e:
        raise ValueError('Wikipedia qidiruvi ishlamadi; internetni tekshiring') from e
    out = []
    for page in sorted(pages, key=lambda p:p.get('index',999))[:5]:
        pid = page.get('pageid')
        if type(pid) is not int or pid<=0: continue
        out.append({'title':str(page.get('title',''))[:200], 'extract':str(page.get('extract',''))[:500], 'url':f'https://{host}/?curid={pid}'})
    return out


def cloud_config():
    """Configured by operator only. No browser-supplied URL, key, or model."""
    url=os.environ.get('JARVIS_CLOUD_URL','').strip()
    key=os.environ.get('JARVIS_CLOUD_KEY','').strip()
    model=os.environ.get('JARVIS_CLOUD_MODEL','').strip()
    if not (url and key and model): return None
    parsed=urllib.parse.urlsplit(url)
    if parsed.scheme!='https' or not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment:
        return None
    return url,key,model


def cloud_stream(prompt, system):
    config=cloud_config()
    if not config: raise ValueError('Cloud sozlanmagan')
    url,key,model=config
    req=urllib.request.Request(url, data=json.dumps({'model':model,'messages':[{'role':'system','content':system},{'role':'user','content':prompt}],'stream':True,'max_tokens':512}).encode(), headers={'Content-Type':'application/json','Authorization':'Bearer '+key})
    with urllib.request.build_opener(NoRedirect()).open(req, timeout=90) as res:
        for line in res:
            if not line.startswith(b'data:'): continue
            raw=line[5:].strip()
            if raw==b'[DONE]': return
            obj=json.loads(raw)
            if obj.get('error'): raise ValueError('Cloud xatosi')
            choices=obj.get('choices') or []
            if choices:
                t=choices[0].get('delta',{}).get('content')
                if isinstance(t,str) and t: yield t
    raise ValueError('Cloud oqimi yakunlanmadi')
