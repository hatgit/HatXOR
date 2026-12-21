/* ============================================================ vxs-bp-exact-1
   Browser port of the exact-word profile in Paper I (verifier/exact.py and
   verifier/prove_exact.py). The relation: K, X and K xor X are all in [1, n),
   the unreduced XOR times G equals Q, and the dealer knows log_G Q. A holder
   whose receipt opens C_K or C_X therefore learns the exact 256-bit word.
   Every challenge hashes the whole prefix, starting with the SHA-256 digest of
   the canonical circuit manifest. Variable-time research code: use disposable
   keys only. Uses the curve, hash and MSM helpers defined earlier in this page. */
const EX_PROFILE = 'vxs-bp-exact-1', EX_N = 2048, EX_LOG = 11, EX_B = 1n << 128n;
const EX_DIGEST = '51d9eaf76221ad2ec505398658b26a02e5669f7135a38b0fc79368eb9a751d6f';
const EX_POINTS = ['CK', 'CX', 'Q', 'Aq', 'AI', 'AO', 'S'];
const EX_SCALARS = ['taux', 'mu', 'that', 'a', 'b', 'zq'];
const EX_POWERS = [1, 3, 4, 5, 6];
const EX_TAGS = ['y', 'z', 'x', 'w', ...Array.from({ length: EX_LOG }, (_, i) => 'ipa' + i), 'q'];
const exFail = why => { const e = new Error(why); e.exact = true; throw e; };
const exNeed = (ok, why) => { if (!ok) exFail(why); };

/* Python json.dumps(sort_keys=True, separators=(',', ':'), ensure_ascii=True) */
function exCanonical(v) {
  if (typeof v === 'bigint') return v.toString();
  if (typeof v === 'number') { exNeed(Number.isSafeInteger(v), 'non-integer number'); return String(v); }
  if (typeof v === 'string') return JSON.stringify(v).replace(/[\u007f-\uffff]/g,
    c => '\\u' + c.charCodeAt(0).toString(16).padStart(4, '0'));
  if (Array.isArray(v)) return '[' + v.map(exCanonical).join(',') + ']';
  exNeed(v && typeof v === 'object', 'unsupported JSON value');
  return '{' + Object.keys(v).sort().map(k => exCanonical(k) + ':' + exCanonical(v[k])).join(',') + '}';
}
let EX_ROWS = null, EX_DIGEST_BYTES = null, EX_GENS = null;
/* Each row is [constant, three commitment weights, ordered L/R/O terms]. */
function exRows() {
  if (EX_ROWS) return EX_ROWS;
  const m = [];
  const add = (terms, c = 0n, v = [0n, 0n, 0n]) => m.push([c, v, terms]);
  const bit = i => { add([['L', i, 1n], ['R', i, -1n]], 1n); add([['O', i, 1n]]); };
  const expr = (j, lo, hi, weighted = true) => {
    const out = [];
    for (let i = lo; i < hi; i++) {
      const w = weighted ? 1n << BigInt(i - lo) : 1n;
      if (j < 2) out.push(['L', 256 * j + i, w]);
      else out.push(['L', i, w], ['L', 256 + i, w], ['O', 512 + i, -2n * w]);
    }
    return out;
  };
  for (let i = 0; i < 512; i++) bit(i);
  for (let i = 0; i < 256; i++) { add([['L', 512 + i, 1n], ['L', i, -1n]]); add([['R', 512 + i, 1n], ['L', 256 + i, -1n]]); }
  for (let j = 0; j < 3; j++) add(expr(j, 0, 256), 0n, [0n, 1n, 2n].map(i => BigInt(i === BigInt(j))));
  const high = (NN - 1n) / EX_B, low = (NN - 1n) % EX_B;
  for (let j = 0; j < 3; j++) {
    const base = 768 + 258 * j, carry = base + 256, nz = base + 257;
    for (let i = base; i <= carry; i++) bit(i);
    for (const [offset, target, weight] of [[0, low, -EX_B], [128, high, 1n]]) {
      const terms = expr(j, offset, offset + 128);
      for (let i = 0; i < 128; i++) terms.push(['L', base + offset + i, 1n << BigInt(i)]);
      terms.push(['L', carry, weight]);
      add(terms, target);
    }
    add([...expr(j, 0, 256, false), ['L', nz, -1n]]);
    add([['O', nz, 1n]], 1n);
  }
  exNeed(m.length === 3093, 'row count');
  return EX_ROWS = m;
}
function exManifest() {
  return { profile: EX_PROFILE, curve: 'secp256k1', order: NN, width: 256n, bitOrder: 'lsb0', limbs: [128n, 128n],
    inputs: ['K', 'X', 'K^X'],
    generators: ['SEC2-G', 'XORShareMap/H/secp256k1', 'XORShareMap/BP/g/', 'XORShareMap/BP/h/', 'XORShareMap/BP/u'],
    derive: 'ASCII,decimal0,no-leading-zeros,uint8-counter,SHA256-mod-p,even-y',
    gates: 'L*R=O', active: 1542n, padded: BigInt(EX_N), padding: 'unused-products',
    constraints: exRows(), convention: 'terms=c+V.weights' };
}
function exDigest() {
  if (EX_DIGEST_BYTES) return EX_DIGEST_BYTES;
  const d = sha256(TE.encode(exCanonical(exManifest())));
  exNeed(bytesToHex(d) === EX_DIGEST, 'circuit digest differs from the published profile');
  return EX_DIGEST_BYTES = d;
}
async function exGens(onProg) {
  if (EX_GENS) return EX_GENS;
  const t0 = performance.now(), g = [], h = [];
  const prefix = BPG, start = prefix ? BP_N : 0;
  if (prefix) { g.push(...prefix.g); h.push(...prefix.h); }
  const count = 2 * (EX_N - start) + (prefix ? 0 : 1);
  for (let i = start; i < EX_N; i++) {
    g.push(toJ(hashToCurve('XORShareMap/BP/g/' + i))); h.push(toJ(hashToCurve('XORShareMap/BP/h/' + i)));
    if ((i & 63) === 63) { onProg && onProg('gens', (i + 1 - start) / (EX_N - start), count); await yieldUI(); }
  }
  EX_GENS = { g, h, u: prefix ? prefix.u : toJ(hashToCurve('XORShareMap/BP/u')), ms: performance.now() - t0 };
  return EX_GENS;
}
const exPowers = (x, k) => { const v = [1n]; for (let i = 1; i < k; i++) v.push(v[i - 1] * x % NN); return v; };
function exWeights(y, z) {
  const M = { L: new Array(EX_N).fill(0n), R: new Array(EX_N).fill(0n), O: new Array(EX_N).fill(0n) };
  const V = [0n, 0n, 0n];
  let c = 0n, power = z;
  for (const [cst, vals, terms] of exRows()) {
    c += cst * power;
    for (let j = 0; j < 3; j++) V[j] += vals[j] * power;
    for (const [k, i, v] of terms) M[k][i] += v * power;
    power = power * z % NN;
  }
  const l = M.L.map(mdN), r = M.R.map(mdN), o = M.O.map(mdN);
  exNeed(y % NN !== 0n, 'zero divisor');
  const yi = exPowers(invN(y), EX_N);
  let delta = 0n; for (let i = 0; i < EX_N; i++) delta += l[i] * r[i] % NN * yi[i];
  return { l, r, o, V: V.map(mdN), c: mdN(c), yi, delta: mdN(delta) };
}
/* Every challenge hashes the entire ordered prefix, including prior answers. */
function exTranscript(ctx, pts) {
  exNeed(typeof ctx === 'string' && !/[\ud800-\udfff]/u.test(ctx), 'context');
  const raw = TE.encode(ctx);
  exNeed(raw.length > 0 && raw.length <= 255, 'context length');
  let buf = bcat(exDigest(), new Uint8Array([raw.length]), raw, ...pts.map(compressed)), index = 0;
  return label => (...data) => {
    exNeed(label === EX_TAGS[index], 'transcript order'); index++;
    buf = bcat(buf, ...data);
    const x = numOf(taggedHash(EX_PROFILE + '/' + label, buf)) % NN;
    exNeed(x !== 0n, 'zero challenge');
    buf = bcat(buf, be32(x));
    return x;
  };
}
const exDot = (a, b) => { let s = 0n; for (let i = 0; i < a.length; i++) s += a[i] * b[i]; return s % NN; };
const exPop = v => { let c = 0n; while (v) { c += v & 1n; v >>= 1n; } return c; };
function exWitness(k, x) {
  exNeed([k, x, k ^ x].every(v => typeof v === 'bigint' && v > 0n && v < NN), 'K, X and K xor X must be nonzero canonical scalars');
  const l = new Array(EX_N).fill(0n), r = new Array(EX_N).fill(0n);
  const bits = (i, v) => { for (let t = 0; t < 256; t++) { l[i + t] = (v >> BigInt(t)) & 1n; r[i + t] = mdN(l[i + t] - 1n); } };
  bits(0, k); bits(256, x);
  for (let i = 0; i < 256; i++) { l[512 + i] = l[i]; r[512 + i] = l[256 + i]; }
  [k, x, k ^ x].forEach((v, j) => {
    const i = 768 + 258 * j, d = NN - 1n - v;
    bits(i, d);
    l[i + 256] = (v % EX_B + d % EX_B) / EX_B; r[i + 256] = mdN(l[i + 256] - 1n);
    l[i + 257] = exPop(v); r[i + 257] = invN(l[i + 257]);
  });
  return { l, r, o: l.map((a, i) => a * r[i] % NN) };
}
const exHex = a => bytesToHex(compressed(a));
const exSc = v => mdN(v).toString(16).padStart(64, '0');
/* Prove for words k, x with q = k xor x. Returns the public record and both private receipts.
   The lab demonstrations pass opt.q, opt.Q and opt.t to build the failing proofs it shows:
   a copied X that no longer matches, or Q' = q·G + t·H for the unspendable-key example. */
async function exactProve(k, x, ctx, onProg, opt = {}) {
  const t0 = performance.now(), wit = exWitness(k, x), { g, h, u } = await exGens(onProg);
  const t1 = performance.now(); Hgen();
  const q = opt.q ?? (k ^ x), t = opt.t ?? 0n, rk = randomKey(), rx = randomKey(), nonce = randomKey(), alpha = randomKey(), beta = randomKey(), rho = randomKey();
  const sl = [], sr = [];
  for (let i = 0; i < EX_N; i++) { sl.push(randomKey()); sr.push(randomKey()); }
  const gh = g.concat(h), HJ = toJ(HPT);
  const jpts = [jAdd(mulG(k), mulH(rk)), jAdd(mulG(x), mulH(rx)), opt.Q ? toJ(opt.Q) : mulG(q), mulG(nonce),
    msm(gh.concat([HJ]), wit.l.concat(wit.r, [alpha])), msm(g.concat([HJ]), wit.o.concat([beta])),
    msm(gh.concat([HJ]), sl.concat(sr, [rho]))];
  const pts = batchToAffine(jpts);
  onProg && onProg('prove', 0.15); await yieldUI();
  const take = exTranscript(ctx, pts);
  const y = take('y')(), z = take('z')(), W = exWeights(y, z), yp = exPowers(y, EX_N);
  const left = { 1: wit.l.map((a, i) => mdN(a + W.r[i] * W.yi[i])), 2: wit.o, 3: sl };
  const right = { 0: W.o.map((a, i) => mdN(a - yp[i])), 1: W.l.map((a, i) => mdN(a + yp[i] * wit.r[i])), 3: yp.map((a, i) => a * sr[i] % NN) };
  const tc = new Array(7).fill(0n);
  for (const i in left) for (const j in right) tc[+i + +j] = (tc[+i + +j] + exDot(left[i], right[j])) % NN;
  if (!opt.lab) exNeed(tc[2] === mdN(W.c + W.delta + exDot(W.V, [k, x, q])), 'unsatisfied circuit');
  const tau = EX_POWERS.map(() => randomKey());
  const ts = batchToAffine(EX_POWERS.map((i, j) => jAdd(mulG(tc[i]), mulH(tau[j]))));
  const xc = take('x')(...ts.map(compressed)), xp = exPowers(xc, 7);
  const evaluate = poly => { const out = new Array(EX_N).fill(0n); for (const j in poly) { const s = xp[+j], v = poly[j]; for (let i = 0; i < EX_N; i++) out[i] += s * v[i]; } return out.map(mdN); };
  let a = evaluate(left), b = evaluate(right);
  const that = exDot(a, b);
  const taux = mdN(xp[2] * exDot(W.V, [rk, rx, t]) + exDot(EX_POWERS.map(i => xp[i]), tau));
  const mu = exDot(xp.slice(1, 4), [alpha, beta, rho]);
  const w = take('w')(be32(taux), be32(mu), be32(that)), uw = mulVar(u, w);
  /* keep each folded basis as coefficients of the original points */
  let gf = new Array(EX_N).fill(1n), hf = W.yi.slice();
  const L = [], R = [];
  for (let j = 0; j < EX_LOG; j++) {
    const m = a.length / 2, lo = a.slice(0, m), hi = a.slice(m), bl = b.slice(0, m), bh = b.slice(m);
    const low = [], high = [];
    for (let i = 0; i < EX_N; i++) if (!(i & m)) { low.push(i); high.push(i + m); }
    const cross = (ii, jj, av, bv) => msm(ii.map(i => g[i]).concat(jj.map(i => h[i]), [uw]),
      ii.map(i => gf[i] * av[i % m] % NN).concat(jj.map(i => hf[i] * bv[i % m] % NN), [exDot(av, bv)]));
    const [La, Ra] = batchToAffine([cross(high, low, lo, bh), cross(low, high, hi, bl)]);
    L.push(La); R.push(Ra);
    const f = take('ipa' + j)(compressed(La), compressed(Ra)), fi = invN(f);
    a = lo.map((s, i) => mdN(f * s + fi * hi[i]));
    b = bl.map((s, i) => mdN(fi * s + f * bh[i]));
    gf = gf.map((v, i) => v * (i & m ? f : fi) % NN);
    hf = hf.map((v, i) => v * (i & m ? fi : f) % NN);
    onProg && onProg('prove', 0.15 + 0.85 * (j + 1) / EX_LOG); await yieldUI();
  }
  const e = take('q')(be32(a[0]), be32(b[0])), zq = mdN(nonce + e * q);
  const rec = { system: EX_PROFILE, curve: 'secp256k1', circuit: EX_DIGEST, ctx };
  EX_POINTS.forEach((name, i) => rec[name] = exHex(pts[i]));
  EX_SCALARS.forEach((name, i) => rec[name] = exSc([taux, mu, that, a[0], b[0], zq][i]));
  rec.T = ts.map(exHex); rec.L = L.map(exHex); rec.R = R.map(exHex);
  const ref = bytesToHex(sha256(TE.encode(exCanonical(rec))));
  const files = [['K', k, rk], ['X', x, rx]].map(([role, word, op]) => ({ ref, role, word: exSc(word), opening: exSc(op) }));
  return { rec, files, ref, ms: performance.now() - t1, gensMs: t1 - t0, size: 31 * 33 + 6 * 32 };
}
function exPoint(s) {
  exNeed(typeof s === 'string' && /^0[23][0-9a-f]{64}$/.test(s), 'noncanonical point');
  const x = BigInt('0x' + s.slice(2)); exNeed(x < P, 'noncanonical x coordinate');
  const a = liftX(x); exNeed(a, 'point is outside the curve');
  return s[1] === '3' ? [a[0], P - a[1]] : a;
}
function exScalar(s) {
  exNeed(typeof s === 'string' && /^[0-9a-f]{64}$/.test(s), 'noncanonical scalar');
  const v = BigInt('0x' + s); exNeed(v < NN, 'scalar outside field'); return v;
}
/* Verify a public record. Throws with a reason, returns timing on success. */
async function exactVerify(d, key, context, onProg) {
  const t0 = performance.now(), want = [...EX_POINTS, ...EX_SCALARS, 'system', 'curve', 'circuit', 'ctx', 'T', 'L', 'R'];
  exNeed(d && typeof d === 'object' && !Array.isArray(d) && Object.keys(d).length === want.length && want.every(k => Object.hasOwn(d, k)), 'record fields');
  exNeed(d.system === EX_PROFILE && d.curve === 'secp256k1', 'profile');
  exNeed(d.circuit === bytesToHex(exDigest()), 'circuit digest');
  exNeed(context == null || context === d.ctx, 'unexpected context');
  exNeed(key == null || exHex(exPoint(String(key).toLowerCase())) === d.Q, 'unexpected public key');
  const pts = EX_POINTS.map(k => exPoint(d[k]));
  const [ck, cx, q, aq, ai, ao, s] = pts;
  const [taux, mu, that, a, b, zq] = EX_SCALARS.map(k => exScalar(d[k]));
  const list = (k, n) => { exNeed(Array.isArray(d[k]) && d[k].length === n, 'invalid length for ' + k); return d[k].map(exPoint); };
  const T = list('T', 5), L = list('L', EX_LOG), R = list('R', EX_LOG);
  const take = exTranscript(d.ctx, pts);
  const y = take('y')(), z = take('z')(), x = take('x')(...T.map(compressed));
  const w = take('w')(be32(taux), be32(mu), be32(that));
  const folds = L.map((_, i) => take('ipa' + i)(compressed(L[i]), compressed(R[i])));
  const e = take('q')(be32(a), be32(b));
  exNeed(jEq(mulG(zq), jAdd(toJ(aq), mulVar(toJ(q), e))), 'key knowledge');
  const { g, h, u } = await exGens(onProg); Hgen();
  onProg && onProg('verify', 0.2); await yieldUI();
  const W = exWeights(y, z), xs = exPowers(x, 7);
  const c1 = msm([G, toJ(HPT), toJ(ck), toJ(cx), toJ(q), ...T.map(toJ)],
    [mdN(that - xs[2] * (W.delta + W.c)), taux, ...W.V.map(v => mdN(-xs[2] * v)), ...EX_POWERS.map(i => mdN(-xs[i]))]);
  exNeed(c1[2] === 0n, 'polynomial check');
  onProg && onProg('verify', 0.4); await yieldUI();
  let factors = [1n];
  for (const t of folds) { const ti = invN(t), next = []; for (const f of factors) next.push(f * ti % NN, f * t % NN); factors = next; }
  const p = [...g, ...h, u, toJ(HPT), toJ(ai), toJ(ao), toJ(s), ...L.map(toJ), ...R.map(toJ)];
  const coeff = [];
  for (let i = 0; i < EX_N; i++) coeff.push(mdN(a * factors[i] - x * W.yi[i] % NN * W.r[i]));
  for (let i = 0; i < EX_N; i++) coeff.push(mdN(b * factors[EX_N - 1 - i] % NN * W.yi[i] + 1n - W.yi[i] * mdN(x * W.l[i] + W.o[i])));
  coeff.push(mdN(w * (a * b - that)), mu, mdN(-x), mdN(-xs[2]), mdN(-xs[3]));
  for (const t of folds) coeff.push(mdN(-t * t));
  for (const t of folds) { const ti = invN(t); coeff.push(mdN(-ti * ti)); }
  onProg && onProg('verify', 0.5); await yieldUI();
  exNeed(p.length === coeff.length && msm(p, coeff)[2] === 0n, 'inner product check');
  return { ok: true, ms: performance.now() - t0 };
}
/* Private holder check. The caller supplies an independently authenticated key, context and record reference. */
async function exactHolder(d, role, file, key, context, reference) {
  exNeed(key && context && reference, 'independent references required');
  exNeed(file && typeof file === 'object' && Object.keys(file).sort().join() === 'opening,ref,role,word', 'receipt fields');
  exNeed((role === 'K' || role === 'X') && file.role === role, 'receipt role');
  exNeed(file.ref === reference && reference === bytesToHex(sha256(TE.encode(exCanonical(d)))), 'record reference');
  await exactVerify(d, key, context);
  const word = exScalar(file.word), opening = exScalar(file.opening);
  exNeed(word > 0n, 'zero word');
  exNeed(jEq(jAdd(mulG(word), mulH(opening)), toJ(exPoint(d['C' + role]))), 'receipt mismatch');
  return true;
}

/* ---- the exact profile as a third proof system in the Classic lab ---- */
async function exactLab(Kv, Xv, q, Qaff, onProg, ctx, cheatT) {
  const r = await exactProve(Kv, Xv, ctx || 'route 1', onProg, { q, Q: Qaff, t: cheatT || 0n, lab: true });
  const pf = { sys: 'exact', rec: r.rec, ctx: r.rec.ctx, Q: exPoint(r.rec.Q), CK: exPoint(r.rec.CK), CX: exPoint(r.rec.CX) };
  return { pf, sec: { rK: exScalar(r.files[0].opening), rX: exScalar(r.files[1].opening) }, files: r.files, ms: r.ms, size: r.size };
}
const EX_REASONS = { 'polynomial check': 'the circuit polynomial t(x) does not match the commitments',
  'inner product check': 'the inner-product argument does not check out',
  'key knowledge': 'no proof of knowledge of the private key behind P·G' };
async function exactLabVerify(pf, onProg) {
  const t0 = performance.now();
  try { await exactVerify(pf.rec, null, null, onProg); return { ok: true, ms: performance.now() - t0 }; }
  catch (e) { if (!e.exact) throw e; return { ok: false, ms: performance.now() - t0, fail: { part: EX_REASONS[e.message] || e.message } }; }
}
const holderLow = pf => pf && pf.sys === 'exact' ? 1n : EXACT_LOW;
