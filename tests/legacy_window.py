"""Check the exact-word window for legacy sigma-v2 holder checks. Synthetic data only.

A dishonest dealer proves with the witness k + n but gives holder 1 the stored
word k. The unchanged verifier accepts the record and a residue-only opening
check passes, yet the stored pair does not recover the key. The window check in
verifier/legacy_holder.py rejects that stored word and accepts an honest split.
"""
from pathlib import Path
import secrets
import sys

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from verifier import check as c
from verifier.legacy_holder import WINDOW_LOW, check_holder

n, G, H = c.n, c.G, c.H


def rnd():
    return secrets.randbelow(n - 1) + 1


def prove_sigma(K, X, Q, P, ctx):
    """Honest sigma-v2 prover for 256-bit witness words K and X with K ^ X = P."""
    add, neg, mul, enc = c.jadd, c.jneg, c.mul, c.enc
    G2 = c.jdbl(G)
    tr = b'XORShareMap/xor-proof/v2' + bytes([len(ctx)]) + ctx.encode() + enc(Q)
    bits, rk_s, rx_s, rp_s = [], 0, 0, 0
    for i in range(256):
        kb, xb = (K >> i) & 1, (X >> i) & 1
        pb = kb ^ xb
        rk, rx, rp = rnd(), rnd(), rnd()
        rk_s = (rk_s + (rk << i)) % n
        rx_s = (rx_s + (rx << i)) % n
        rp_s = (rp_s + (rp << i)) % n
        Ck, Cx, Cp = (add(mul(b, G), mul(r, H)) for b, r in ((kb, rk), (xb, rx), (pb, rp)))
        Cs = add(add(Ck, Cx), neg(Cp))
        tr += enc(Ck) + enc(Cx) + enc(Cp)
        ors = []
        for C, B, v, r in [(Ck, G, kb, rk), (Cx, G, xb, rx), (Cp, G, pb, rp),
                           (Cs, G2, (kb + xb - pb) // 2, (rk + rx - rp) % n)]:
            kk, es, zs = rnd(), rnd(), rnd()
            if v == 0:
                A0, A1 = mul(kk, H), add(mul(zs, H), neg(mul(es, add(C, neg(B)))))
            else:
                A1, A0 = mul(kk, H), add(mul(zs, H), neg(mul(es, C)))
            tr += enc(A0) + enc(A1)
            ors.append((v, r, kk, es, zs))
        bits.append(({'Ck': enc(Ck).hex(), 'Cx': enc(Cx).hex(), 'Cp': enc(Cp).hex()}, ors))
    kf, kq = rnd(), rnd()
    tr += enc(mul(kf, H)) + enc(mul(kq, G))
    e = int.from_bytes(c.tagged('XORShareMap/xor-proof', tr), 'big') % n
    out = []
    for b, ors in bits:
        b['or'] = []
        for v, r, kk, es, zs in ors:
            if v == 0:
                e0 = (e - es) % n
                z0, z1 = (kk + e0 * r) % n, zs
            else:
                e0 = es
                z0, z1 = zs, (kk + (e - es) * r) % n
            b['or'].append({'e0': '%064x' % e0, 'z0': '%064x' % z0, 'z1': '%064x' % z1})
        out.append(b)
    record = {'curve': 'secp256k1', 'system': 'sigma-v2', 'ctx': ctx, 'Q': enc(Q).hex(),
              'CK': enc(add(mul(K, G), mul(rk_s, H))).hex(), 'CX': enc(add(mul(X, G), mul(rx_s, H))).hex(),
              'e': '%064x' % e, 'bits': out,
              'zf': '%064x' % ((kf + e * rp_s) % n), 'zq': '%064x' % ((kq + e * P) % n)}
    return record, rk_s, rx_s


def rejected(fn, *args):
    try:
        fn(*args)
    except c.InvalidProof:
        return True
    return False


def main():
    ctx = 'route 1'
    # Dishonest dealer: witness k + n, stored word k.
    P = rnd()
    Q = c.mul(P, G)
    k = secrets.randbits(120) | 1
    X = (k + n) ^ P
    assert 0 < X < n
    record, rK, rX = prove_sigma(k + n, X, Q, P, ctx)
    key = record['Q']
    c.verify(record, key, ctx)
    residue_ok = c.jeq(c.dec(record['CK']), c.jadd(c.mul(k, G), c.mul(rK, H)))
    if not residue_ok or (k ^ X) % n == P:
        raise ValueError('forged record did not behave as expected')
    if not rejected(check_holder, record, 'K', '%064x' % k, '%064x' % rK, key, ctx):
        raise ValueError('window check accepted a word below 2^256 - n')
    print('PASS forged record accepted by the verifier, residue check passes, window check rejects holder K', flush=True)
    # Honest dealer: both stored words in the window, so they equal the witness words.
    while True:
        P, K = rnd(), rnd()
        X = K ^ P
        if WINDOW_LOW <= min(K, X) and max(K, X) < n:
            break
    Q = c.mul(P, G)
    record, rK, rX = prove_sigma(K, X, Q, P, ctx)
    key = record['Q']
    check_holder(record, 'K', '%064x' % K, '%064x' % rK, key, ctx)
    check_holder(record, 'X', '%064x' % X, '%064x' % rX, key, ctx)
    if (K ^ X) % n != P:
        raise ValueError('honest pair did not recover P')
    for args in [('X', '%064x' % K, '%064x' % rK), ('K', '%064x' % K, '%064x' % ((rK + 1) % n)),
                 ('K', '%064x' % (K + 1), '%064x' % rK), ('K', '%064x' % K, '%064x' % n)]:
        if not rejected(check_holder, record, *args, key, ctx):
            raise ValueError('window check accepted an altered receipt')
    if not rejected(check_holder, record, 'K', '%064x' % K, '%064x' % rK, key, 'route 2'):
        raise ValueError('window check accepted the wrong context')
    print('PASS honest record, both holders in the window, altered role, opening, word and context rejected')


if __name__ == '__main__':
    main()
