"""Public-only integration example. Run from any directory, no wallet or network."""
from pathlib import Path
from hashlib import sha256
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from verifier import check

def review(path, target):
    """Return a minimal decision record. Authenticate target separately in a real design."""
    with path.open('rb') as fh:
        content = fh.read(2_000_001)
    result = {
        "record_sha256": sha256(content).hexdigest() if len(content)<=2_000_000 else None,
        "public_review": "invalid_input",
        "holder_checks": "unobserved",
        "recovery": "untested",
    }
    if len(content)>2_000_000:
        return result
    try:
        d = json.loads(content.decode('utf-8'), object_pairs_hook=check.unique_fields)
        if not isinstance(d,dict) or not all(isinstance(d.get(k),str) for k in ("ctx","Q")):
            return result
        if d['Q'].lower()!=target['Q'].lower():
            result['public_review']='unexpected_key'
        elif d['ctx']!=target['context']:
            result['public_review']='unexpected_route'
        else:
            check.verify(d, expected_key=target['Q'], expected_context=target['context'])
            result['public_review']='accepted'
    except check.InvalidProof:
        result['public_review']='rejected'
    except (ValueError, KeyError, RecursionError):
        pass
    return result

def main():
    target=json.loads((ROOT/'examples/test_inventory.json').read_text())
    queue=[
        ('bp.json',target,'accepted'),
        ('bp.json',dict(target,context='route 2'),'unexpected_route'),
        ('bp.json',dict(target,Q=check.enc(check.G).hex()),'unexpected_key'),
        ('bp_neg_zq.json',target,'rejected'),
    ]
    for name,expected,want in queue:
        decision=review(ROOT/'test_vectors'/name,expected)
        print(json.dumps(dict(fixture=name,**decision)))
        if decision['public_review']!=want:
            raise SystemExit('Unexpected fixture decision')
if __name__=='__main__':
    main()
