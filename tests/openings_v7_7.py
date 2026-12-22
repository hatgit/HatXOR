"""v7.7 derived share openings: vectors, required properties and JS cross-check.

python3 -B tests/openings_v7_7.py           check
python3 -B tests/openings_v7_7.py --write   regenerate specification/v7_7/openings.json
"""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'app'/'v7_7'))
import opening as o

VECTORS = ROOT/'specification'/'v7_7'/'openings.json'
WORDS = (ROOT/'app'/'v6_1'/'english.txt').read_text().split()
assert len(WORDS) == 2048


def mnemonic(share, width):
    b = share.to_bytes(width // 8, 'big')
    bits = bin(share)[2:].zfill(width) + bin(hashlib.sha256(b).digest()[0])[2:].zfill(8)[:width // 32]
    return ' '.join(WORDS[int(bits[i:i + 11], 2)] for i in range(0, len(bits), 11))


def entropy(words, width):
    bits = ''.join(bin(WORDS.index(w))[2:].zfill(11) for w in words.split())
    share = int(bits[:width], 2)
    assert mnemonic(share, width) == words, 'checksum'
    return share


def eid(label):
    return hashlib.sha256(label.encode()).hexdigest()


CASES = [
    (128, eid('HatXOR test enrollment 1'), 1, 'A', int.from_bytes(bytes(range(16)), 'big')),
    (128, eid('HatXOR test enrollment 1'), 1, 'B', (1 << 128) - 1),
    (128, eid('HatXOR test enrollment 1'), 8, 'A', 0),
    (256, eid('HatXOR test enrollment 2'), 2, 'A', int.from_bytes(bytes(range(32)), 'big')),
    (256, eid('HatXOR test enrollment 2'), 2, 'B', (1 << 256) - 1),
]


def vector(width, enrollment, route, role, share):
    D = width // 128
    return {
        'width': width, 'enrollment': enrollment, 'route': route, 'role': role,
        'share': share.to_bytes(width // 8, 'big').hex(), 'words': mnemonic(share, width),
        'messages': [o.message(width, enrollment, route, role, i, share).hex() for i in range(D)],
        'openings': ['%064x' % r for r in o.openings(width, enrollment, route, role, share)],
        'commitments': o.commitments(width, enrollment, route, role, share),
    }


def document():
    return {
        'format': 'hatxor-share-openings-vectors-1',
        'derivation': 'r[i] = int(SHA512("HatXOR/share-opening/1" || 0x00 || u16(width) || enrollment(32) || u8(route) || role || u8(i) || share)) mod n',
        'vectors': [vector(*c) for c in CASES],
    }


def check(name, ok):
    print(('PASS ' if ok else 'FAIL ') + name)
    if not ok:
        sys.exit(1)


def main():
    doc = document()
    text = json.dumps(doc, indent=2) + '\n'
    if '--write' in sys.argv:
        VECTORS.parent.mkdir(parents=True, exist_ok=True)
        VECTORS.write_text(text)
        print('wrote', VECTORS.relative_to(ROOT))
        return
    check('vectors reproduce from the Python reference', VECTORS.read_text() == text)
    for v in doc['vectors']:
        check('words decode to the share (%d, %s, route %d)' % (v['width'], v['role'], v['route']),
              entropy(v['words'], v['width']) == int(v['share'], 16))

    width, e, route, role, share = CASES[3]
    C = o.commitments(width, e, route, role, share)
    hi = share ^ (1 << 200)
    check('whole share: changing the high limb changes the low opening',
          o.openings(width, e, route, role, hi)[0] != o.openings(width, e, route, role, share)[0])
    check('whole share: low limb commitment changes with the high limb',
          o.commitments(width, e, route, role, hi)[0] != C[0])
    lo = share ^ 1
    check('whole share: changing the low limb changes the high opening',
          o.openings(width, e, route, role, lo)[1] != o.openings(width, e, route, role, share)[1])

    full = C + o.commitments(width, e, route, 'B', share ^ 12345)
    check('holder check accepts the right words', o.check_holder(full, width, e, route, role, share))
    check('holder check rejects one wrong bit', not o.check_holder(full, width, e, route, role, share ^ 1))
    check('holder check rejects another route', not o.check_holder(full, width, e, route + 1, role, share))
    check('holder check rejects another enrollment', not o.check_holder(full, width, eid('other'), route, role, share))
    check('holder check rejects a swapped role', not o.check_holder(full, width, e, route, 'B', share))
    base = o.openings(width, e, route, role, share)
    others = [o.openings(width, eid('other'), route, role, share), o.openings(width, e, route + 1, role, share),
              o.openings(width, e, route, 'B', share)]
    check('context: enrollment, route and role each change every opening',
          all(a != b for x in others for a, b in zip(x, base)))
    check('limbs: the two openings of one share differ', base[0] != base[1])
    w128 = o.openings(128, e, route, role, share & ((1 << 128) - 1))[0]
    check('width is bound: the 12-word opening differs from the 24-word low opening', w128 != base[0])
    for bad in [(128, e, 0, 'A', 0), (128, e, 9, 'A', 0), (128, e, 1, 'C', 0), (128, e.upper(), 1, 'A', 0),
                (128, e, 1, 'A', 1 << 128), (192, e, 1, 'A', 0)]:
        try:
            o.openings(*bad)
            check('rejects %r' % (bad[2:4],), False)
        except Exception:
            pass
    check('malformed inputs rejected', True)

    if not shutil.which('node'):
        print('SKIP JavaScript cross-check, node not installed')
        return
    run = subprocess.run(['node', str(ROOT/'app'/'v7_7'/'opening-test.cjs')], capture_output=True, text=True)
    print(run.stdout.strip() or run.stderr.strip())
    check('JavaScript cross-check', run.returncode == 0)


if __name__ == '__main__':
    main()
