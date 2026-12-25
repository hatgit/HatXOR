"""Check the static release and optionally compare a deployed HTTPS origin."""
from html.parser import HTMLParser
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit
from urllib.error import HTTPError
from urllib.request import build_opener, HTTPRedirectHandler
from build import APP, VERIFY, SUMS, JOURNEYS, JOURNEYS_NAME, LANDING, ROOT, build, repo_config


class Landing(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if tag in ('script','iframe','object','embed','form','link','base') or any(
                key.startswith('on') or key in ('src','srcset') for key in attrs):
            raise ValueError('Unexpected active content: '+tag)
        if tag == 'a':
            self.links.append((attrs['href'], 'download' in attrs))


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def check(site, origin=None):
    public = site/'public'
    assert {f.name for f in public.iterdir()} == {'index.html',LANDING,APP,VERIFY,SUMS}
    index = (public/LANDING).read_text()
    parser = Landing()
    parser.feed(index)
    assert parser.links == [('./',False),(APP,True),(APP,False),(VERIFY,False),(VERIFY,True),(SUMS,True)]
    assert index.index('Download and verify') < index.index('Try it online')
    assert '{{' not in index and 'https://' not in index
    lines = (public/SUMS).read_text().splitlines()
    assert len(lines)==2 and all(line.split()[0] in index for line in lines)
    for name in (APP,VERIFY):
        assert (public/name).read_bytes()==(ROOT/name).read_bytes()
    assert (public/'index.html').read_bytes()==(ROOT/JOURNEYS).read_bytes()
    config = json.loads((site/'vercel.json').read_text())
    assert config['redirects'] == [{'source': '/verify', 'destination': '/'+VERIFY, 'permanent': False},
                                   {'source': '/journeys', 'destination': '/', 'permanent': False},
                                   {'source': '/'+JOURNEYS_NAME, 'destination': '/', 'permanent': False},
                                   {'source': '/download', 'destination': '/'+LANDING, 'permanent': False}]
    rules = config['headers']
    for path, count in [('/',1),('/index.html',1),('/'+LANDING,0),('/'+APP,4),('/'+VERIFY,1),('/'+SUMS,None)]:
        headers = {h['key']: h['value'] for r in rules if r['source'] in ('/(.*)',path)
                   for h in r['headers']}
        if count is not None:
            csp = headers['Content-Security-Policy']
            scripts = csp.split('script-src ')[1].split(';')[0]
            assert scripts.count("'sha256-")==count
            assert (scripts=="'none'" if count==0 else len(scripts.split())==count)
            assert "connect-src 'none'" in csp and "frame-ancestors 'none'" in csp
        if origin:
            with build_opener(NoRedirect).open(origin+path, timeout=20) as response:
                if response.read() != (public/(path[1:] or 'index.html')).read_bytes():
                    raise ValueError('Changed content at '+path)
                for key,value in headers.items():
                    if key != 'Cache-Control' and response.headers.get_all(key) != [value]:
                        raise ValueError('Check '+key+' at '+path)
                if count is not None and response.headers.get_content_type() != 'text/html':
                    raise ValueError('Unexpected MIME type at '+path)
        print('PASS', (origin or 'local')+path)
    for short, name in (('/verify', VERIFY), ('/journeys', ''), ('/'+JOURNEYS_NAME, ''), ('/download', LANDING)) if origin else ():
        try:
            build_opener(NoRedirect).open(origin+short, timeout=20)
            raise ValueError(short+' did not redirect')
        except HTTPError as e:
            if e.code not in (307, 308) or e.headers['Location'] not in ('/'+name, origin+'/'+name):
                raise ValueError(short+' redirects to '+str(e.headers['Location']))
        print('PASS', origin+short, '->', '/'+name)


if __name__ == '__main__':
    origin = sys.argv[1].rstrip('/') if len(sys.argv)>1 else None
    if origin is not None:
        u = urlsplit(origin)
        if u.scheme!='https' or not u.hostname or u.username or u.password or u.path or u.query or u.fragment:
            raise ValueError('Supply just an HTTPS origin')
    if (ROOT/'vercel.json').read_text() != repo_config():
        raise SystemExit('FAIL vercel.json is stale. Run python3 -B hosting/build.py --repo-config')
    print('PASS vercel.json matches the release')
    with TemporaryDirectory() as temp:
        target = Path(temp)/'site'
        build(target)
        check(target, origin)
