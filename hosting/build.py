"""Build a new, allowlisted static Vercel project. No network or dependencies."""
from base64 import b64encode
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
APP = 'hatxor_v7_8.html'
VERIFY = 'hatxor_verify_v7_7.html'
SUMS = 'SHA256SUMS-7.8.0.txt'
# Guided-journeys design prototype, served as the front page. The download-and-verify page
# moves to /download.html. Not a release file: it is not in the checksums.
JOURNEYS = 'prototypes/journeys/hatxor_journeys_prototype.html'
JOURNEYS_NAME = Path(JOURNEYS).name
LANDING = 'download.html'


def script_policy(html, classic=False):
    sources = [html]
    if classic:
        child, _ = json.JSONDecoder().raw_decode(html.split('const classicSource=', 1)[1])
        sources.append(child)
    hashes = []
    for source in sources:
        scripts = re.findall(r'<script>(.*?)</script>', source, re.S)
        if not scripts or len(scripts) != len(re.findall(r'<script\b', source, re.I)):
            raise ValueError('Review script tags before publishing')
        for script in scripts:
            digest = sha256(script.replace('\r\n', '\n').encode()).digest()
            hashes.append("'sha256-" + b64encode(digest).decode() + "'")
    return ' '.join(hashes)


def build(target):
    data = {name: (ROOT/name).read_bytes() for name in (APP, VERIFY)}
    hashes = {name: sha256(raw).hexdigest() for name, raw in data.items()}
    pinned = (ROOT/SUMS).read_text().splitlines()
    checksums = ''.join(f'{digest}  {name}\n' for name, digest in hashes.items())
    if not all(line in pinned for line in checksums.splitlines()):
        raise ValueError('Release checksum mismatch')
    template = Path(__file__).with_name('index.html').read_text()
    index = (template.replace('{{APP}}', hashes[APP]).replace('{{VERIFY}}', hashes[VERIFY])
             .replace('{{SIZE}}', str(round(len(data[APP])/1000))))
    data.update({LANDING: index.encode(), SUMS: checksums.encode(),
                 'index.html': (ROOT/JOURNEYS).read_bytes()})
    common = {
        'X-Content-Type-Options': 'nosniff', 'Referrer-Policy': 'no-referrer',
        'X-Frame-Options': 'DENY', 'Cross-Origin-Opener-Policy': 'same-origin',
        'Permissions-Policy': 'camera=(), microphone=(), geolocation=(), payment=()',
        'Cache-Control': 'no-store, no-transform',
    }
    def rule(path, headers):
        return {'source': path, 'headers': [{'key': k, 'value': v} for k,v in headers.items()]}
    rules = [rule('/(.*)', common)]
    for name in (LANDING, APP, VERIFY, 'index.html'):
        scripts = "'none'" if name == LANDING else script_policy(data[name].decode(), name == APP)
        csp = ("default-src 'none'; base-uri 'none'; object-src 'none'; connect-src 'none'; "
               "form-action 'none'; frame-ancestors 'none'; style-src 'unsafe-inline'; "
               "script-src-attr 'none'; script-src " + scripts)
        if name == APP:
            csp += "; img-src data:; frame-src about:"
        elif name == VERIFY:
            csp += "; img-src blob:"
        elif name == 'index.html':
            csp += "; img-src data:"
        for path in (['/', '/index.html'] if name == 'index.html' else ['/'+name]):
            rules.append(rule(path, {'Content-Security-Policy': csp}))
    # Short address for the verifier. A redirect keeps one canonical file, name and CSP.
    redirects = [{'source': '/verify', 'destination': '/'+VERIFY, 'permanent': False},
                 {'source': '/journeys', 'destination': '/', 'permanent': False},
                 {'source': '/'+JOURNEYS_NAME, 'destination': '/', 'permanent': False},
                 {'source': '/download', 'destination': '/'+LANDING, 'permanent': False}]
    config = {'framework': None, 'outputDirectory':'public', 'cleanUrls':False, 'headers':rules,
              'redirects': redirects}
    # Never merge with an existing site or copy unrelated material.
    target.mkdir()
    public = target/'public'
    public.mkdir()
    for name, raw in data.items():
        (public/name).write_bytes(raw)
    (target/'vercel.json').write_text(json.dumps(config, indent=2)+'\n')


# Vercel can deploy straight from the public repository. The root vercel.json runs this
# builder there and serves only the generated public/ folder, with the same headers.
SITE = 'hatxor-site'


def repo_config():
    from tempfile import TemporaryDirectory
    with TemporaryDirectory() as temp:
        build(Path(temp)/'site')
        config = json.loads((Path(temp)/'site'/'vercel.json').read_text())
    config.update({'buildCommand': f'python3 -B hosting/build.py {SITE}',
                   'outputDirectory': f'{SITE}/public'})
    return json.dumps(config, indent=2)+'\n'


if __name__ == '__main__':
    if sys.argv[1:] == ['--repo-config']:
        (ROOT/'vercel.json').write_text(repo_config())
        print('Wrote', ROOT/'vercel.json')
        sys.exit()
    target = Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/SITE
    build(target)
    print('Static project ready:', target)
