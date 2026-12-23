"""Compare the exact profile, the experimental 255-bit profile and an additive baseline.
Disposable inputs only. Run from the repository root:

    python3 -B tests/bench_exact255.py [runs]      (default 5 runs per profile)

Writes specification/exact255/benchmark.json. All three run in the same Python
process on the same curve code, so the times are comparable with each other but
not with the JavaScript timings in the paper.
"""
from pathlib import Path
import json, math, platform, secrets, statistics, sys, time
from hashlib import sha256

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from verifier import check as v, exact as e, exact255 as f
from verifier import prove_exact as pe, prove_exact255 as pf

n, G, H = v.n, v.G, v.H

# Additive baseline: C_K + C_X - Q = rH, with Schnorr proofs for log_G Q and for r
# under one Fiat-Shamir challenge. Holders check openings in [0,n); recovery is K+X mod n.
def add_challenge(ctx, pts):
    buf = b'vxs-additive-baseline/' + bytes([len(ctx)]) + ctx.encode() + b''.join(v.enc(p) for p in pts)
    return int.from_bytes(v.tagged('vxs-additive-baseline/e', buf), 'big') % n

def add_prove(k, x, ctx):
    rk, rx, a1, a2 = (secrets.randbelow(n) for _ in range(4))
    q = (k + x) % n
    ck, cx, Q = v.msm([G, H], [k, rk]), v.msm([G, H], [x, rx]), v.mul(q, G)
    A1, A2 = v.mul(a1, G), v.mul(a2, H)
    c = add_challenge(ctx, [ck, cx, Q, A1, A2])
    return dict(CK=ck, CX=cx, Q=Q, A1=A1, A2=A2, z1=(a1 + c*q) % n, z2=(a2 + c*(rk+rx)) % n)

def add_verify(d, ctx):
    c = add_challenge(ctx, [d['CK'], d['CX'], d['Q'], d['A1'], d['A2']])
    v.require(v.jeq(v.mul(d['z1'], G), v.jadd(d['A1'], v.mul(c, d['Q']))), 'key knowledge')
    s = v.jadd(v.jadd(d['CK'], d['CX']), v.jneg(d['Q']))
    v.require(v.jeq(v.mul(d['z2'], H), v.jadd(d['A2'], v.mul(c, s))), 'blinding knowledge')

def proof_bytes(module):
    # Points other than the statement (CK, CX, Q), plus scalars; 33 and 32 bytes each.
    points = len(module.POINTS) - 3 + 5 + 2*module.LOG
    return points, len(module.SCALARS), 33*points + 32*len(module.SCALARS)

def timed(fn, *args):
    t = time.perf_counter(); out = fn(*args); return out, time.perf_counter() - t

def bench(runs):
    ctx = 'benchmark'
    res = {}
    def record(name, prove_s, verify_s, extra):
        res[name] = dict(extra, prove_median_s=round(statistics.median(prove_s), 3),
                         verify_median_s=round(statistics.median(verify_s), 3),
                         prove_s=[round(t, 3) for t in prove_s], verify_s=[round(t, 3) for t in verify_s])
    # Exact profile (256-bit words in [1,n)).
    ps, vs = [], []
    for _ in range(runs):
        while True:
            k, x = secrets.randbelow(n), secrets.randbelow(n)
            if k and x and 0 < (k ^ x) < n: break
        (rec, _), tp = timed(pe.prove, k, x, ctx)
        _, tv = timed(e.verify, rec, None, ctx)
        ps.append(tp); vs.append(tv)
    pts, scs, size = proof_bytes(e)
    record('exact', ps, vs, dict(profile=e.PROFILE, width=256, active=1542, padded=e.N,
           rows=len(e.rows()), folds=e.LOG, points=pts, scalars=scs, bytes=size))
    # 255-bit profile.
    ps, vs = [], []
    for _ in range(runs):
        k, x = pf.split(pf.new_key())
        (rec, _), tp = timed(pf.prove, k, x, ctx)
        _, tv = timed(f.verify, rec, None, ctx)
        ps.append(tp); vs.append(tv)
    pts, scs, size = proof_bytes(f)
    record('exact255', ps, vs, dict(profile=f.PROFILE, width=255, active=f.ACTIVE, padded=f.N,
           rows=len(f.rows()), folds=f.LOG, points=pts, scalars=scs, bytes=size))
    # Additive baseline.
    ps, vs = [], []
    for _ in range(runs):
        k, x = secrets.randbelow(n), secrets.randbelow(n)
        d, tp = timed(add_prove, k, x, ctx)
        _, tv = timed(add_verify, d, ctx)
        ps.append(tp); vs.append(tv)
    record('additive', ps, vs, dict(profile='additive baseline', width=256, active=0, padded=0,
           rows=0, folds=0, points=2, scalars=2, bytes=2*33 + 2*32))
    for name, mod in (('exact', e), ('exact255', f)):
        rows = res[name]['rows']; N = mod.N
        tree = 28 * N**3 * (rows + 1)
        kappa_sum = (N - 1) + rows + 6 + 1 + 6*mod.LOG + 1
        res[name].update(tree_leaves=tree, log2_tree=round(math.log2(tree), 2), kappa_sum=kappa_sum)
    return res

def main():
    runs = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    res = bench(runs)
    out = dict(runs=runs, python=platform.python_version(), machine=platform.machine(),
               note='Same process and curve code for all three; Python timings only.', results=res)
    path = root/'specification/exact255/benchmark.json'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, indent=2) + '\n')
    for name, r in res.items():
        print(f"{name:9s} bytes={r['bytes']:5d} active={r['active']:5d} N={r['padded']:5d} "
              f"rows={r['rows']:5d} prove={r['prove_median_s']:.3f}s verify={r['verify_median_s']:.3f}s"
              + (f" tree=2^{r['log2_tree']} kappa=2(h+1)*{r['kappa_sum']}/(n-1)" if 'tree_leaves' in r else ''))

if __name__ == '__main__':
    main()
