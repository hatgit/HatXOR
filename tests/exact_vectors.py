"""Replay public Exact serialization cases and pin the full vector basis."""
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from verifier import check, exact


def basis():
    g, h, u = exact.bases()
    points = (*g, *h, u)
    return dict(count=len(points), g2047=check.enc(g[2047]).hex(),
                h2047=check.enc(h[2047]).hex(),
                sha256=hashlib.sha256(b''.join(map(check.enc, points))).hexdigest())


if __name__ == '__main__':
    m = json.loads((ROOT/'test_vectors/exact/manifest.json').read_text())
    record = json.loads((ROOT/'specification/exact/public.json').read_text())
    if basis() != m['basis'] or len(m['reject']) != 12:
        raise ValueError('Exact vector manifest mismatch')
    check.verify(record, m['key'], m['context'])
    for name, patch in m['reject'].items():
        case = dict(record)
        for field, value in patch.items():
            if value is None:
                del case[field]
            else:
                case[field] = value
        try:
            check.verify(case, m['key'], m['context'])
        except check.InvalidProof:
            continue
        raise ValueError('Accepted invalid fixture ' + name)
    print('PASS Exact basis, public fixture and 12 rejected variants')
