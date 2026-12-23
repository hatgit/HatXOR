"""Public release check. Needs Python 3 only.

1. Rebuild every edition from the frozen v6.1 file in a temporary folder.
   Each build step checks the SHA-256 of the file it patches.
2. Require both shipped apps to match the rebuilt bytes and SHA256SUMS.
3. Run the standard-library verifiers against the published test vectors.
4. Require the Overleaf ZIP to contain exactly the published paper source.
5. If Node.js is installed, check the browser port of the 255-bit profile
   against the Python reference in both directions.
"""
from hashlib import sha256
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
CHAIN = ('7', '7_1', '7_1_1', '7_1_2', '7_2', '7_2_1', '7_2_2', '7_3', '7_4', '7_5', '7_5_1', '7_5_2', '7_6', '7_7', '7_8')
SHIPPED = ('hatxor_v7_8.html', 'hatxor_verify_v7_7.html')
SUMS = 'SHA256SUMS-7.8.0.txt'
VECTORS = ('tests/vectors.py', 'tests/exact_vectors.py', 'tests/exact_profile.py',
           'tests/exact_range.py', 'tests/legacy_window.py', 'tests/openings_v7_7.py',
           'tests/exact255_profile.py')


def run(cwd, *args, quiet=False):
    result = subprocess.run(args, cwd=cwd, capture_output=quiet, text=True)
    if result.returncode:
        if quiet:
            sys.stdout.write(result.stdout)
            sys.stderr.write(result.stderr)
        raise SystemExit('FAIL ' + ' '.join(map(str, args[1:])))
    return result.stdout if quiet else ''


def rebuild():
    pinned = dict(reversed(line.split('  ', 1)) for line in (ROOT/SUMS).read_text().splitlines())
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder)
        for name in ('app', 'verifier'):
            shutil.copytree(ROOT/name, tmp/name, ignore=shutil.ignore_patterns('__pycache__'))
        shutil.copyfile(ROOT/'xor_key_share_map_v6_1.html', tmp/'xor_key_share_map_v6_1.html')
        for version in CHAIN:
            run(tmp, sys.executable, '-B', f'app/v{version}/build.py', quiet=True)
        for name in SHIPPED:
            built = (tmp/name).read_bytes()
            digest = sha256(built).hexdigest()
            if built != (ROOT/name).read_bytes() or pinned.get(name) != digest:
                raise SystemExit('FAIL rebuilt ' + name + ' does not match the shipped file and ' + SUMS)
            print('PASS rebuilt', name, digest, flush=True)


def review_example():
    out = run(ROOT, sys.executable, '-B', 'examples/review_backup.py', quiet=True)
    if out.strip() != (ROOT/'tests/review-example.jsonl').read_text().strip():
        raise SystemExit('FAIL examples/review_backup.py output differs from tests/review-example.jsonl')
    print('PASS reviewer example matches tests/review-example.jsonl', flush=True)


def paper():
    for stem, archive in (('vxs_paper_v3_9_1', 'vxs_overleaf_v3_9_1.zip'),
                          ('vxs_paper_v3_9_1_extended', 'vxs_overleaf_v3_9_1_extended.zip')):
        tex = (ROOT/f'paper/{stem}.tex').read_bytes()
        with ZipFile(ROOT/f'paper/{archive}') as z:
            if z.namelist() != ['main.tex'] or z.read('main.tex') != tex:
                raise SystemExit(f'FAIL Overleaf ZIP does not match paper/{stem}.tex')
        print(f'PASS Overleaf ZIP matches paper/{stem}.tex', sha256(tex).hexdigest(), flush=True)


if __name__ == '__main__':
    rebuild()
    for test in VECTORS:
        run(ROOT, sys.executable, '-B', test)
    review_example()
    paper()
    run(ROOT, sys.executable, '-B', 'hosting/check.py')
    if shutil.which('node'):
        run(ROOT, 'node', 'app/v7_8/exact255-test.cjs')
    else:
        print('SKIP app/v7_8/exact255-test.cjs needs Node.js', flush=True)
    print('PASS public release checks')
