"""Independent verifier for the XOR Share Map zero-knowledge proofs.

Plain Python integers and hashlib only; no code is shared with the web page.
Checks the two legacy browser systems and the two exact research profiles.

  vxs-bp-exact-1     exact scalar ranges and circuit-bound transcript (1,215 bytes)
  vxs-bp-exact255-1  experimental: nonzero 255-bit shares, no range block (1,149 bytes)

  sigma-v2         bit commitments + CDS OR-proofs, compact Fiat-Shamir   (~121 KB)
  bulletproofs-v1  arithmetic circuit + inner-product argument            (~1.1 KB)

The two legacy profiles concern public Q and Pedersen commitments C_K, C_X:
  exists K, X, r_K, r_X, q :  C_K = K*G + r_K*H,  C_X = X*G + r_X*H,
                              Q = q*G,  (K xor X) = q  (mod n)

Usage:  python3 verifier/check.py xor_share_zk_proof.json
"""
import argparse, json, hashlib, re, sys, time
from functools import lru_cache

class InvalidProof(ValueError):
    """A failed proof check or invalid proof encoding."""

def require(condition, reason):
    if not condition:
        raise InvalidProof(reason)

def sized(array, count, name):
    require(isinstance(array, list) and len(array) == count, 'invalid length for ' + name)
    return array

def unique_fields(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'duplicate JSON field')
        result[key] = value
    return result

def read_proof(path):
    with open(path, 'rb') as source:
        raw = source.read(2_000_001)
    require(len(raw) <= 2_000_000, 'proof exceeds review tool size limit')
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique_fields)


p = 2**256 - 2**32 - 977
n = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
Gx = 0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798
Gy = 0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8

# ---------- curve arithmetic, Jacobian coordinates (X, Y, Z), Z = 0 is infinity
INF = (1, 1, 0)
def jdbl(P1):
    X, Y, Z = P1
    if Z == 0 or Y == 0: return INF
    A = Y * Y % p; B = 4 * X * A % p; C = 8 * A * A % p; D = 3 * X * X % p
    X3 = (D * D - 2 * B) % p
    return (X3, (D * (B - X3) - C) % p, 2 * Y * Z % p)
def jadd(P1, P2):
    if P1[2] == 0: return P2
    if P2[2] == 0: return P1
    X1, Y1, Z1 = P1; X2, Y2, Z2 = P2
    Z1Z1 = Z1 * Z1 % p; Z2Z2 = Z2 * Z2 % p
    U1 = X1 * Z2Z2 % p; U2 = X2 * Z1Z1 % p
    S1 = Y1 * Z2 * Z2Z2 % p; S2 = Y2 * Z1 * Z1Z1 % p
    H = (U2 - U1) % p; r = (S2 - S1) % p
    if H == 0: return jdbl(P1) if r == 0 else INF
    HH = H * H % p; HHH = HH * H % p; V = U1 * HH % p
    X3 = (r * r - HHH - 2 * V) % p
    return (X3, (r * (V - X3) - S1 * HHH) % p, Z1 * Z2 * H % p)
def jneg(P1): return (P1[0], -P1[1] % p, P1[2])
def affine(P1):
    if P1[2] == 0: return None
    zi = pow(P1[2], -1, p); zi2 = zi * zi % p
    return (P1[0] * zi2 % p, P1[1] * zi2 * zi % p)
def is_inf(P1): return P1[2] == 0
def mul(k, P1):
    k %= n; R = INF
    for bit in bin(k)[2:] if k else '':
        R = jdbl(R)
        if bit == '1': R = jadd(R, P1)
    return R
def msm(pts, scs):
    """Pippenger bucket method: sum of k_i * P_i."""
    N = len(pts)
    if N == 0: return INF
    c = 2 if N < 16 else 4 if N < 64 else 6 if N < 512 else 7 if N < 1500 else 8
    ks = [s % n for s in scs]; nb = (1 << c) - 1; acc = INF
    for w in range((256 + c - 1) // c - 1, -1, -1):
        for _ in range(c): acc = jdbl(acc)
        bk = [None] * nb; sh = w * c
        for P1, k in zip(pts, ks):
            d = (k >> sh) & nb
            if d: bk[d - 1] = P1 if bk[d - 1] is None else jadd(bk[d - 1], P1)
        run = INF; tot = INF
        for j in range(nb - 1, -1, -1):
            if bk[j] is not None: run = jadd(run, bk[j])
            tot = jadd(tot, run)
        acc = jadd(acc, tot)
    return acc
def jeq(A, B): return (is_inf(A) and is_inf(B)) or (not is_inf(A) and not is_inf(B) and affine(A) == affine(B))

def lift(x, odd=0):
    if not 0 < x < p: return None
    c = (pow(x, 3, p) + 7) % p; y = pow(c, (p + 1) // 4, p)
    if y * y % p != c: return None
    return (x, y if (y & 1) == odd else p - y, 1)
def dec(h):
    require(isinstance(h, str) and re.fullmatch(r'0[23][a-fA-F0-9]{64}', h), 'invalid SEC1 encoding')
    require(int(h[2:], 16) < p, 'noncanonical x coordinate')
    b = bytes.fromhex(h); P1 = lift(int.from_bytes(b[1:], 'big'), b[0] & 1)
    require(P1 and b[0] in (2, 3), 'bad point encoding')
    return P1
def enc(P1):
    a = affine(P1); require(a, 'point at infinity')
    return bytes([2 + (a[1] & 1)]) + a[0].to_bytes(32, 'big')
be32 = lambda v: (v % n).to_bytes(32, 'big')
def tagged(tag, msg): t = hashlib.sha256(tag.encode()).digest(); return hashlib.sha256(t + t + msg).digest()
def hash_to_curve(tag):
    """try-and-increment: x = SHA256(tag || i) mod p, first i on the curve, even y"""
    for i in range(256):
        x = int.from_bytes(hashlib.sha256(tag.encode() + bytes([i])).digest(), 'big') % p
        P1 = lift(x, 0)
        if P1: return P1
    raise ValueError('hash to curve failed')
G = (Gx, Gy, 1)
H = hash_to_curve('XORShareMap/H/secp256k1')
def I(h):
    require(isinstance(h, str) and re.fullmatch(r'[0-9a-fA-F]{64}', h), 'invalid scalar encoding')
    value = int(h, 16)
    require(value < n, 'scalar outside field')
    return value

# ---------- sigma-v2
def verify_sigma(d):
    Q, CK, CX = dec(d['Q']), dec(d['CK']), dec(d['CX'])
    e, ctx = I(d['e']), d.get('ctx', '').encode()
    G2 = jdbl(G)
    tr = b'XORShareMap/xor-proof/v2' + bytes([len(ctx)]) + ctx + enc(Q)
    Ck_all, Cx_all, Cp_all = [], [], []
    for b in sized(d['bits'], 256, 'bits'):
        Ck, Cx, Cp = dec(b['Ck']), dec(b['Cx']), dec(b['Cp'])
        Ck_all.append(Ck); Cx_all.append(Cx); Cp_all.append(Cp)
        Cs = jadd(jadd(Ck, Cx), jneg(Cp))
        tr += enc(Ck) + enc(Cx) + enc(Cp)
        for (C, B), o in zip([(Ck, G), (Cx, G), (Cp, G), (Cs, G2)], sized(b['or'], 4, 'or')):
            e0, z0, z1 = I(o['e0']), I(o['z0']), I(o['z1']); e1 = (e - e0) % n
            A0 = jadd(mul(z0, H), jneg(mul(e0, C)))                     # A0 = z0*H - e0*C
            A1 = jadd(mul(z1, H), jneg(mul(e1, jadd(C, jneg(B)))))      # A1 = z1*H - e1*(C - B)
            tr += enc(A0) + enc(A1)
    def wsum(pts):
        acc = INF
        for P1 in reversed(pts): acc = jadd(jdbl(acc), P1)
        return acc
    S = wsum(Cp_all)
    Af = jadd(mul(I(d['zf']), H), jneg(mul(e, jadd(S, jneg(Q)))))       # S - Q = R*H
    Aq = jadd(mul(I(d['zq']), G), jneg(mul(e, Q)))                      # Q = q*G
    tr += enc(Af) + enc(Aq)
    require(int.from_bytes(tagged('XORShareMap/xor-proof', tr), 'big') % n == e, 'challenge does not match')
    require(jeq(wsum(Ck_all), CK), 'C_K is not the weighted sum of the k-bit commitments')
    require(jeq(wsum(Cx_all), CX), 'C_X is not the weighted sum of the x-bit commitments')

# ---------- bulletproofs-v1
NB, LOG, NQ = 1024, 10, 1539
@lru_cache(maxsize=1)
def bp_bases():
    """Immutable, public, profile-specific generators shared by verification calls."""
    g = [hash_to_curve('XORShareMap/BP/g/%d' % i) for i in range(NB)]
    h = [hash_to_curve('XORShareMap/BP/h/%d' % i) for i in range(NB)]
    u = hash_to_curve('XORShareMap/BP/u')
    return tuple(g), tuple(h), u


def verify_bp(d):
    g, h, u = bp_bases()
    pt = {k: dec(d[k]) for k in ('Q', 'CK', 'CX', 'Aq', 'AI', 'AO', 'S')}
    T = [dec(v) for v in d['T']]; L = [dec(v) for v in d['L']]; R = [dec(v) for v in d['R']]
    taux, mu, that, a, b, zq = (I(d[k]) for k in ('taux', 'mu', 'that', 'a', 'b', 'zq'))
    require(len(T) == 5 and len(L) == LOG == len(R), 'invalid BP vector dimensions')
    TAG = 'XORShareMap/bp-xor'
    ctx = d.get('ctx', '').encode()
    st = tagged(TAG, b'XORShareMap/bp-xor/v1' + bytes([len(ctx)]) + ctx)
    pts_ = lambda st, *P: tagged(TAG, st + b''.join(enc(x) for x in P))
    chal = lambda st, lab: int.from_bytes(tagged(TAG + '/challenge', st + lab.encode()), 'big') % n
    st = pts_(st, pt['CK'], pt['CX'], pt['Q'], pt['Aq'], pt['AI'], pt['AO'], pt['S'])
    y, z = chal(st, 'y'), chal(st, 'z')
    st = pts_(st, *T); x = chal(st, 'x')
    st = tagged(TAG, st + be32(taux) + be32(mu) + be32(that)); w = chal(st, 'w')
    xk = []
    for k in range(LOG): st = pts_(st, L[k], R[k]); xk.append(chal(st, 'ipa'))
    eq = chal(st, 'q')
    # circuit weights (see the page: gates 0-511 bit checks, 512-767 AND gates)
    yinv = pow(y, -1, n)
    yi = [pow(yinv, i, n) for i in range(NB)]
    zp = [pow(z, q + 1, n) for q in range(NQ)]
    WL, WR, WO = [0] * NB, [0] * NB, [0] * NB
    for i in range(512): WL[i] += zp[i]; WR[i] -= zp[i]; WO[i] += zp[512 + i]
    for i in range(256):
        t = 1 << i
        WL[i] += t * zp[1536] + t * zp[1538] - zp[1024 + i]
        WL[256 + i] += t * zp[1537] + t * zp[1538] - zp[1280 + i]
        WL[512 + i] += zp[1024 + i]; WR[512 + i] += zp[1280 + i]
        WO[512 + i] -= 2 * t * zp[1538]
    WL = [v % n for v in WL]; WR = [v % n for v in WR]; WO = [v % n for v in WO]
    WV = (zp[1536], zp[1537], zp[1538]); zc = sum(zp[:512]) % n
    delta = sum(yi[i] * WR[i] * WL[i] for i in range(NB)) % n
    x2 = x * x % n; xs = [x, pow(x, 3, n), pow(x, 4, n), pow(x, 5, n), pow(x, 6, n)]
    # 1. t-hat check
    c1 = msm([G, H, pt['CK'], pt['CX'], pt['Q']] + T,
             [that - x2 * (delta + zc), taux, -x2 * WV[0], -x2 * WV[1], -x2 * WV[2]] + [-v for v in xs])
    require(is_inf(c1), 'circuit polynomial t(x) does not match the commitments')
    # 2. inner-product argument as one multi-scalar multiplication
    xinv = [pow(v, -1, n) for v in xk]
    s = []
    for i in range(NB):
        acc = 1
        for k in range(LOG): acc = acc * (xk[k] if (i >> (LOG - 1 - k)) & 1 else xinv[k]) % n
        s.append(acc)
    P_ = [*g, *h, u, H, pt['AI'], pt['AO'], pt['S']]
    K_ = [a * s[i] - x * yi[i] * WR[i] for i in range(NB)] + \
         [b * s[NB - 1 - i] * yi[i] + 1 - yi[i] * (x * WL[i] + WO[i]) for i in range(NB)] + \
         [w * (a * b - that), mu, -x, -x2, -pow(x, 3, n)]
    for k in range(LOG): P_ += [L[k], R[k]]; K_ += [-xk[k] * xk[k], -xinv[k] * xinv[k]]
    require(is_inf(msm(P_, K_)), 'inner-product argument does not check out')
    # 3. knowledge of q with Q = q*G
    require(jeq(mul(zq, G), jadd(pt['Aq'], mul(eq, pt['Q']))), 'no proof of knowledge of the key behind Q')

def verify(d, expected_key=None, expected_context=None):
    require(isinstance(d, dict), 'expected JSON object')
    require(d.get('curve') == 'secp256k1', 'expected secp256k1')
    system = d.get('system')
    if system in ('vxs-bp-exact-1', 'vxs-bp-exact255-1'):
        if not __package__:
            from pathlib import Path
            sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
        if system == 'vxs-bp-exact255-1':
            from verifier.exact255 import verify as verify_exact
        else:
            from verifier.exact import verify as verify_exact
        return verify_exact(d,expected_key,expected_context)
    require(system in ('bulletproofs-v1', 'sigma-v2'), 'expected a proof, not a share bundle')
    ctx = d.get('ctx')
    require(isinstance(ctx, str) and len(ctx.encode()) <= 255, 'invalid context')
    if expected_context is not None:
        require(ctx == expected_context, 'unexpected context')
    if expected_key is not None:
        require(enc(dec(d['Q'])) == enc(dec(expected_key)), 'unexpected public key')
    try:
        (verify_sigma if system == 'sigma-v2' else verify_bp)(d)
    except (KeyError, TypeError, IndexError, AttributeError) as exc:
        raise InvalidProof('incomplete or malformed proof record') from exc

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description='Check a public XOR proof. Educational research only.')
    ap.add_argument('proof')
    ap.add_argument('--key', help='independently known compressed public key')
    ap.add_argument('--context', help='expected route label')
    args = ap.parse_args()
    try:
        d = read_proof(args.proof)
        t0 = time.perf_counter()
        verify(d, args.key, args.context)
    except (OSError, KeyError, ValueError, RecursionError) as exc:
        sys.exit('REJECT ' + str(exc))
    print('ACCEPT %s | %.2f s' % (d['system'], time.perf_counter()-t0))
    print('Public key', d['Q'], '| context', ascii(d['ctx']))
    print('Expected key checked' if args.key else 'No external key supplied')
    print('Expected context checked' if args.context is not None else 'No external context supplied')
    print('Address metadata, possession and recovery were not checked.')
