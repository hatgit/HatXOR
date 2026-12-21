"""Run frozen fixtures without treating software errors as expected rejections."""
from pathlib import Path
import sys, hashlib, time
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from verifier import check as v
folder = ROOT / "test_vectors"
def check(ok, name):
    if not ok:
        raise RuntimeError(name)
def generators():
    data = v.read_proof(folder/'generators.json')
    points = {}
    for letter in 'gh':
        for i in range(1024):
            points[f'{letter}_{i}'] = v.enc(v.hash_to_curve(f'XORShareMap/BP/{letter}/{i}'))
    points['u'] = v.enc(v.hash_to_curve('XORShareMap/BP/u'))
    digest = hashlib.sha256(b''.join(points.values())).hexdigest()
    points['H'] = v.enc(v.H)
    for label, value in data.items():
        actual = digest if label.startswith('sha256(') else points[label].hex()
        check(actual == value, label)
    print('PASS  generator samples and ordered digest')
def run():
    generators()
    files = sorted(set(folder.glob('*.json')) - {folder/'generators.json'})
    check(len(files)==12, 'expected twelve frozen proof files')
    for path in files:
        d = v.read_proof(path)
        expected = path.stem in ('sigma','bp')
        start = time.perf_counter()
        try:
            v.verify(d)
            accepted = True
        except v.InvalidProof as err:
            if expected: raise
            accepted = False
            print('      ',err)
        check(accepted == expected, path.name)
        print('PASS ',path.name, 'ACCEPT' if accepted else 'REJECT', round(time.perf_counter()-start,3))
    d = v.read_proof(folder/'bp.json')
    for options in [{'expected_key':v.enc(v.G).hex()}, {'expected_context':'unexpected'}]:
        try: v.verify(d,**options)
        except v.InvalidProof: continue
        raise RuntimeError(options)
    print('PASS  key and context mismatch checks')
if __name__ == '__main__':
    run()
