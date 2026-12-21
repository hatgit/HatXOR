"""Time the Python reference for Paper I v3.4. CSV on stdout.

Verification of the three retained public fixtures, and proving with the exact
profile (the only Python prover). Generators are derived before the first run
and timed separately. Synthetic keys only; no private file is written.
"""
import argparse, csv, hashlib, platform, secrets, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from verifier.check import verify, read_proof, n, bp_bases
from verifier import exact
from verifier.prove_exact import prove

def cpu():
    if platform.system() == 'Darwin':
        import shutil, subprocess
        if not shutil.which('node'): return platform.processor() or 'unknown'
        info = subprocess.run(['node','-p',"require('os').cpus()[0].model"], capture_output=True, text=True)
        if info.returncode == 0: return info.stdout.strip().replace(',', ' ')
    try:
        for line in open('/proc/cpuinfo'):
            if line.startswith('model name'):
                return line.split(':', 1)[1].strip().replace(',', ' ')
    except OSError:
        pass
    return platform.processor() or 'unknown'

parser = argparse.ArgumentParser()
parser.add_argument('--runs', type=int, default=20)
args = parser.parse_args()
if args.runs < 1: parser.error('runs must be positive')
w = csv.writer(sys.stdout, lineterminator='\n')
env = ['python ' + platform.python_version(), platform.system(), platform.machine(), cpu()]
w.writerow(['engine','system','architecture','cpu','profile','stage','run','seconds','payload_bytes','fixture_sha256'])
exact.digest()
t = time.perf_counter(); bp_bases()
w.writerow(env + ['bulletproofs-v1','generators',0,'%.6f' % (time.perf_counter()-t),'',''])
t = time.perf_counter(); exact.bases()
w.writerow(env + ['vxs-bp-exact-1','generators',0,'%.6f' % (time.perf_counter()-t),'',''])
fixtures = [('sigma-v2','test_vectors/sigma.json',123744), ('bulletproofs-v1','test_vectors/bp.json',1149),
            ('vxs-bp-exact-1','specification/exact/public.json',1215)]
for profile, path, size in fixtures:
    raw = (ROOT/path).read_bytes(); digest = hashlib.sha256(raw).hexdigest()
    proof = read_proof(ROOT/path)
    for i in range(1, args.runs+1):
        t = time.perf_counter(); verify(proof)
        w.writerow(env + [profile,'verify',i,'%.6f' % (time.perf_counter()-t),size,digest]); sys.stdout.flush()
for i in range(1, args.runs+1):
    while True:
        k, x = secrets.randbelow(n), secrets.randbelow(n)
        if k and x and 0 < (k ^ x) < n: break
    t = time.perf_counter(); prove(k, x, 'route 1')
    w.writerow(env + ['vxs-bp-exact-1','prove',i,'%.6f' % (time.perf_counter()-t),1215,'']); sys.stdout.flush()
