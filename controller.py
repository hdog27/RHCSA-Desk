"""Optional local controller. Run on your workstation, never on the guests."""
import hmac
import re
import secrets
import subprocess
import sys
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

HOST = '127.0.0.1:8731'
TOKEN = secrets.token_hex(32)
PAGE = Path(__file__).with_name('Desk.html').read_bytes()


def qm(*args):
    result = subprocess.run(['ssh', '-T', '-oBatchMode=yes', '-oStrictHostKeyChecking=yes',
                             '-oConnectTimeout=6', 'desk-pve', 'qm', *args],
                            capture_output=True, text=True, timeout=180, check=True)
    return result.stdout


def pair(ids, body):
    if len(ids) != 2 or len(set(ids)) != 2 or not all(re.fullmatch('[1-9][0-9]{2,8}', v) for v in ids):
        raise ValueError('Supply two distinct numeric VM IDs in A B order.')
    if not re.fullmatch(r'(capture|restore) desk(base|(exam|study)(q[0-9]{1,3}|m[A-Za-z]{1,40}))', body):
        raise ValueError('Invalid operation.')
    op, name = body.split()
    for vm, label in zip(ids, ('desk-a','desk-b')):
        config = qm('config', vm)
        if 'name: '+label not in config.splitlines() or 'tags: desk-disposable' not in config.splitlines():
            raise ValueError('Expected '+label+' with only the desk-disposable tag.')
        if qm('status', vm).strip() != 'status: stopped':
            raise ValueError('Shut down both clones first.')
        exists = re.search(r'(?<![\w-])'+name+r'(?![\w-])', qm('listsnapshot', vm))
        if bool(exists) != (op == 'restore'):
            raise ValueError('Checkpoint missing for restore or existing for capture. Inspect both snapshot trees.')
    for vm in ids:
        qm('snapshot' if op == 'capture' else 'rollback', vm, name)
    return 'Completed '+op+' of '+name+'. Start both clones from Proxmox when ready.'


def storage():
    try:
        result = subprocess.run(['ssh','-T','-oBatchMode=yes','-oStrictHostKeyChecking=yes',
                                 '-oConnectTimeout=6','desk-b','python3','-'],
                                input=Path(__file__).with_name('storage.py').read_bytes(),
                                capture_output=True,timeout=20,check=True)
        code = result.stdout.strip()
        if re.fullmatch(rb'LVM1-[01?]{16}',code):
            return 200,code
    except (OSError,subprocess.SubprocessError):
        pass
    return 503,b'Check the desk-b SSH alias, key, python3 and single 4 GiB disk. Offline mode works without SSH.'


class Handler(BaseHTTPRequestHandler):
    def reply(self, code, data, mime='text/plain'):
        self.send_response(code)
        self.send_header('Content-Type', mime+'; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Frame-Options','DENY')
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('Content-Length',str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path != '/' or self.headers.get('Host') != HOST:
            return self.reply(404,b'Unknown page')
        self.reply(200,PAGE,'text/html')

    def do_POST(self):
        if (self.path not in ('/checkpoint','/storage') or self.headers.get('Host') != HOST
                or self.headers.get('Origin') != 'http://'+HOST
                or not hmac.compare_digest(self.headers.get('X-Desk','').encode(),TOKEN.encode())):
            return self.reply(403,b'Denied')
        try:
            size = int(self.headers.get('Content-Length','0'))
            if not 0 < size < 80:
                raise ValueError('Invalid length')
            body=self.rfile.read(size).decode('ascii')
            if self.path=='/storage':
                if body!='storage':
                    raise ValueError('Unexpected request')
                return self.reply(*storage())
            msg = pair(sys.argv[1:],body)
        except ValueError as e:
            return self.reply(400,str(e).encode())
        except (OSError,subprocess.SubprocessError):
            return self.reply(500,b'SSH or qm failed. Operations are sequential. Inspect BOTH clones for partial changes before retrying.')
        self.reply(200,msg.encode())


if __name__ == '__main__':
    if len(sys.argv) not in (1,3):
        sys.exit('Usage: python controller.py A_ID B_ID')
    with HTTPServer(('127.0.0.1',8731),Handler) as server:
        webbrowser.open('http://'+HOST+'/'+('?snapshots' if len(sys.argv)==3 else '')+'#'+TOKEN)
        server.serve_forever()
