"""Time existing public fixtures in one Python process. CSV on stdout."""
import argparse, csv, platform, sys, time, hashlib
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from verifier.check import verify, read_proof, bp_bases
parser = argparse.ArgumentParser()
parser.add_argument('--runs', type=int, default=3)
args=parser.parse_args()
if args.runs < 1: parser.error('runs must be positive')
w = csv.writer(sys.stdout,lineterminator='\n')
w.writerow(['python','system','architecture','fixture','sha256','json_bytes','payload_bytes','run','verification_seconds'])
for stem in ('bp','sigma'):
    path=ROOT/'test_vectors'/(stem+'.json')
    proof=read_proof(path)
    for i in range(1,args.runs+1):
        # The historical v2 table includes a fresh BP setup on every call.
        if stem == 'bp':
            bp_bases.cache_clear()
        start=time.perf_counter()
        verify(proof)
        duration=time.perf_counter()-start
        w.writerow([platform.python_version(),platform.system(),platform.machine(),path.name,
                    hashlib.sha256(path.read_bytes()).hexdigest(),path.stat().st_size,
                    proof['bytes'],i,f'{duration:.6f}'])
        sys.stdout.flush()
