/* ============================================================ vxs-bp-exact255-1
   Browser port of the experimental 255-bit profile in Paper I v3.9, Section 6
   (verifier/exact255.py and verifier/prove_exact255.py). The relation: K and X
   are 255-bit words in [1, 2^255), K xor X is nonzero, (K xor X)·G = Q, and the
   dealer knows log_G Q. K xor X is then below 2^255 < n, so a holder whose
   receipt opens C_K or C_X learns the exact word without a range block.
   Same transcript layout as vxs-bp-exact-1, with its own circuit digest and tag
   prefix. Reuses exCanonical, exPoint, exScalar, exHex, exSc, exDot, exPop,
   exPowers and exNeed from the exact profile. Variable-time research code:
   use disposable keys only. */
const E2_PROFILE = 'vxs-bp-exact255-1', E2_W = 255, E2_N = 1024, E2_LOG = 10;
const E2_LIMIT = 1n << 255n, E2_ACTIVE = 768, E2_ROWS = 1539;
const E2_DIGEST = 'b89bd727342de6c0c98d4df62353464356a7c2d69e80c1a19d41442aa59a2354';
const E2_TAGS = ['y', 'z', 'x', 'w', ...Array.from({ length: E2_LOG }, (_, i) => 'ipa' + i), 'q'];
let E2_ROWS_CACHE = null, E2_DIGEST_BYTES = null;
/* Each row is [constant, three commitment weights, ordered L/R/O terms].
   Wires: 0..254 bits of K, 255..509 bits of X, 510..764 products, 765..767 nonzero gates. */
function e2Rows() {
  if (E2_ROWS_CACHE) return E2_ROWS_CACHE;
  const m = [], W = E2_W;
  const add = (terms, c = 0n, v = [0n, 0n, 0n]) => m.push([c, v, terms]);
  const bit = i => { add([['L', i, 1n], ['R', i, -1n]], 1n); add([['O', i, 1n]]); };
  const expr = (j, weighted = true) => {
    const out = [];
    for (let i = 0; i < W; i++) {
      const w = weighted ? 1n << BigInt(i) : 1n;
      if (j < 2) out.push(['L', W * j + i, w]);
      else out.push(['L', i, w], ['L', W + i, w], ['O', 2 * W + i, -2n * w]);
    }
    return out;
  };
  for (let i = 0; i < 2 * W; i++) bit(i);
  for (let i = 0; i < W; i++) { add([['L', 2 * W + i, 1n], ['L', i, -1n]]); add([['R', 2 * W + i, 1n], ['L', W + i, -1n]]); }
  for (let j = 0; j < 3; j++) add(expr(j), 0n, [0, 1, 2].map(i => BigInt(i === j)));
  for (let j = 0; j < 3; j++) { add([...expr(j, false), ['L', 3 * W + j, -1n]]); add([['O', 3 * W + j, 1n]], 1n); }
  exNeed(m.length === E2_ROWS, 'row count');
  return E2_ROWS_CACHE = m;
}
function e2Manifest() {
  return { profile: E2_PROFILE, curve: 'secp256k1', order: NN, width: BigInt(E2_W), bitOrder: 'lsb0',
    inputs: ['K', 'X', 'K^X'], shareRange: [1n, E2_LIMIT],
    generators: ['SEC2-G', 'XORShareMap/H/secp256k1', 'XORShareMap/BP/g/', 'XORShareMap/BP/h/', 'XORShareMap/BP/u'],
    derive: 'ASCII,decimal0,no-leading-zeros,uint8-counter,SHA256-mod-p,even-y',
    gates: 'L*R=O', active: BigInt(E2_ACTIVE), padded: BigInt(E2_N), padding: 'unused-products',
    constraints: e2Rows(), convention: 'terms=c+V.weights' };
}
function e2Digest() {
  if (E2_DIGEST_BYTES) return E2_DIGEST_BYTES;
  const d = sha256(TE.encode(exCanonical(e2Manifest())));
  exNeed(bytesToHex(d) === E2_DIGEST, 'circuit digest differs from the published profile');
  return E2_DIGEST_BYTES = d;
}
/* The first 1,024 generators are the same points for every Bulletproofs profile in this page. */
async function e2Gens(onProg) {
  if (EX_GENS) return { g: EX_GENS.g.slice(0, E2_N), h: EX_GENS.h.slice(0, E2_N), u: EX_GENS.u };
  return bpGens(onProg);
}
function e2Weights(y, z) {
  const M = { L: new Array(E2_N).fill(0n), R: new Array(E2_N).fill(0n), O: new Array(E2_N).fill(0n) };
  const V = [0n, 0n, 0n];
  let c = 0n, power = z;
  for (const [cst, vals, terms] of e2Rows()) {
    c += cst * power;
    for (let j = 0; j < 3; j++) V[j] += vals[j] * power;
    for (const [k, i, v] of terms) M[k][i] += v * power;
    power = power * z % NN;
  }
  const l = M.L.map(mdN), r = M.R.map(mdN), o = M.O.map(mdN);
  exNeed(y % NN !== 0n, 'zero divisor');
  const yi = exPowers(invN(y), E2_N);
  let delta = 0n; for (let i = 0; i < E2_N; i++) delta += l[i] * r[i] % NN * yi[i];
  return { l, r, o, V: V.map(mdN), c: mdN(c), yi, delta: mdN(delta) };
}
function e2Transcript(ctx, pts) {
  exNeed(typeof ctx === 'string' && !/[\ud800-\udfff]/u.test(ctx), 'context');
  const raw = TE.encode(ctx);
  exNeed(raw.length > 0 && raw.length <= 255, 'context length');
  let buf = bcat(e2Digest(), new Uint8Array([raw.length]), raw, ...pts.map(compressed)), index = 0;
  return label => (...data) => {
    exNeed(label === E2_TAGS[index], 'transcript order'); index++;
    buf = bcat(buf, ...data);
    const x = numOf(taggedHash(E2_PROFILE + '/' + label, buf)) % NN;
    exNeed(x !== 0n, 'zero challenge');
    buf = bcat(buf, be32(x));
    return x;
  };
}
const e2Word = v => typeof v === 'bigint' && v > 0n && v < E2_LIMIT;
function e2Witness(k, x) {
  exNeed(e2Word(k) && e2Word(x) && (k ^ x) !== 0n, 'K and X must be nonzero 255-bit words with a nonzero XOR');
  const W = E2_W, l = new Array(E2_N).fill(0n), r = new Array(E2_N).fill(0n);
  const bits = (i, v) => { for (let t = 0; t < W; t++) { l[i + t] = (v >> BigInt(t)) & 1n; r[i + t] = mdN(l[i + t] - 1n); } };
  bits(0, k); bits(W, x);
  for (let i = 0; i < W; i++) { l[2 * W + i] = l[i]; r[2 * W + i] = l[W + i]; }
  [k, x, k ^ x].forEach((v, j) => { const i = 3 * W + j; l[i] = exPop(v); r[i] = invN(l[i]); });
  return { l, r, o: l.map((a, i) => a * r[i] % NN) };
}
/* Prove for words k, x with q = k xor x. The lab passes opt.q, opt.Q and opt.t for its failing demonstrations. */
async function exact255Prove(k, x, ctx, onProg, opt = {}) {
  const t0 = performance.now(), wit = e2Witness(k, x), { g, h, u } = await e2Gens(onProg);
  const t1 = performance.now(); Hgen();
  const q = opt.q ?? (k ^ x), t = opt.t ?? 0n, rk = randomKey(), rx = randomKey(), nonce = randomKey(), alpha = randomKey(), beta = randomKey(), rho = randomKey();
  const sl = [], sr = [];
  for (let i = 0; i < E2_N; i++) { sl.push(randomKey()); sr.push(randomKey()); }
  const gh = g.concat(h), HJ = toJ(HPT);
  const jpts = [jAdd(mulG(k), mulH(rk)), jAdd(mulG(x), mulH(rx)), opt.Q ? toJ(opt.Q) : mulG(q), mulG(nonce),
    msm(gh.concat([HJ]), wit.l.concat(wit.r, [alpha])), msm(g.concat([HJ]), wit.o.concat([beta])),
    msm(gh.concat([HJ]), sl.concat(sr, [rho]))];
  const pts = batchToAffine(jpts);
  onProg && onProg('prove', 0.15); await yieldUI();
  const take = e2Transcript(ctx, pts);
  const y = take('y')(), z = take('z')(), Wt = e2Weights(y, z), yp = exPowers(y, E2_N);
  const left = { 1: wit.l.map((a, i) => mdN(a + Wt.r[i] * Wt.yi[i])), 2: wit.o, 3: sl };
  const right = { 0: Wt.o.map((a, i) => mdN(a - yp[i])), 1: Wt.l.map((a, i) => mdN(a + yp[i] * wit.r[i])), 3: yp.map((a, i) => a * sr[i] % NN) };
  const tc = new Array(7).fill(0n);
  for (const i in left) for (const j in right) tc[+i + +j] = (tc[+i + +j] + exDot(left[i], right[j])) % NN;
  if (!opt.lab) exNeed(tc[2] === mdN(Wt.c + Wt.delta + exDot(Wt.V, [k, x, q])), 'unsatisfied circuit');
  const tau = EX_POWERS.map(() => randomKey());
  const ts = batchToAffine(EX_POWERS.map((i, j) => jAdd(mulG(tc[i]), mulH(tau[j]))));
  const xc = take('x')(...ts.map(compressed)), xp = exPowers(xc, 7);
  const evaluate = poly => { const out = new Array(E2_N).fill(0n); for (const j in poly) { const s = xp[+j], v = poly[j]; for (let i = 0; i < E2_N; i++) out[i] += s * v[i]; } return out.map(mdN); };
  let a = evaluate(left), b = evaluate(right);
  const that = exDot(a, b);
  const taux = mdN(xp[2] * exDot(Wt.V, [rk, rx, t]) + exDot(EX_POWERS.map(i => xp[i]), tau));
  const mu = exDot(xp.slice(1, 4), [alpha, beta, rho]);
  const w = take('w')(be32(taux), be32(mu), be32(that)), uw = mulVar(u, w);
  let gf = new Array(E2_N).fill(1n), hf = Wt.yi.slice();
  const L = [], R = [];
  for (let j = 0; j < E2_LOG; j++) {
    const m = a.length / 2, lo = a.slice(0, m), hi = a.slice(m), bl = b.slice(0, m), bh = b.slice(m);
    const low = [], high = [];
    for (let i = 0; i < E2_N; i++) if (!(i & m)) { low.push(i); high.push(i + m); }
    const cross = (ii, jj, av, bv) => msm(ii.map(i => g[i]).concat(jj.map(i => h[i]), [uw]),
      ii.map(i => gf[i] * av[i % m] % NN).concat(jj.map(i => hf[i] * bv[i % m] % NN), [exDot(av, bv)]));
    const [La, Ra] = batchToAffine([cross(high, low, lo, bh), cross(low, high, hi, bl)]);
    L.push(La); R.push(Ra);
    const f = take('ipa' + j)(compressed(La), compressed(Ra)), fi = invN(f);
    a = lo.map((s, i) => mdN(f * s + fi * hi[i]));
    b = bl.map((s, i) => mdN(fi * s + f * bh[i]));
    gf = gf.map((v, i) => v * (i & m ? f : fi) % NN);
    hf = hf.map((v, i) => v * (i & m ? fi : f) % NN);
    onProg && onProg('prove', 0.15 + 0.85 * (j + 1) / E2_LOG); await yieldUI();
  }
  const e = take('q')(be32(a[0]), be32(b[0])), zq = mdN(nonce + e * q);
  const rec = { system: E2_PROFILE, curve: 'secp256k1', circuit: E2_DIGEST, ctx };
  EX_POINTS.forEach((name, i) => rec[name] = exHex(pts[i]));
  EX_SCALARS.forEach((name, i) => rec[name] = exSc([taux, mu, that, a[0], b[0], zq][i]));
  rec.T = ts.map(exHex); rec.L = L.map(exHex); rec.R = R.map(exHex);
  const ref = bytesToHex(sha256(TE.encode(exCanonical(rec))));
  const files = [['K', k, rk], ['X', x, rx]].map(([role, word, op]) => ({ ref, role, word: exSc(word), opening: exSc(op) }));
  return { rec, files, ref, ms: performance.now() - t1, gensMs: t1 - t0, size: 29 * 33 + 6 * 32 };
}
/* Verify a public record. Throws with a reason, returns timing on success. */
async function exact255Verify(d, key, context, onProg) {
  const t0 = performance.now(), want = [...EX_POINTS, ...EX_SCALARS, 'system', 'curve', 'circuit', 'ctx', 'T', 'L', 'R'];
  exNeed(d && typeof d === 'object' && !Array.isArray(d) && Object.keys(d).length === want.length && want.every(k => Object.hasOwn(d, k)), 'record fields');
  exNeed(d.system === E2_PROFILE && d.curve === 'secp256k1', 'profile');
  exNeed(d.circuit === bytesToHex(e2Digest()), 'circuit digest');
  exNeed(context == null || context === d.ctx, 'unexpected context');
  exNeed(key == null || exHex(exPoint(String(key).toLowerCase())) === d.Q, 'unexpected public key');
  const pts = EX_POINTS.map(k => exPoint(d[k]));
  const [ck, cx, q, aq, ai, ao, s] = pts;
  const [taux, mu, that, a, b, zq] = EX_SCALARS.map(k => exScalar(d[k]));
  const list = (k, n) => { exNeed(Array.isArray(d[k]) && d[k].length === n, 'invalid length for ' + k); return d[k].map(exPoint); };
  const T = list('T', 5), L = list('L', E2_LOG), R = list('R', E2_LOG);
  const take = e2Transcript(d.ctx, pts);
  const y = take('y')(), z = take('z')(), x = take('x')(...T.map(compressed));
  const w = take('w')(be32(taux), be32(mu), be32(that));
  const folds = L.map((_, i) => take('ipa' + i)(compressed(L[i]), compressed(R[i])));
  const e = take('q')(be32(a), be32(b));
  exNeed(jEq(mulG(zq), jAdd(toJ(aq), mulVar(toJ(q), e))), 'key knowledge');
  const { g, h, u } = await e2Gens(onProg); Hgen();
  onProg && onProg('verify', 0.2); await yieldUI();
  const Wt = e2Weights(y, z), xs = exPowers(x, 7);
  const c1 = msm([G, toJ(HPT), toJ(ck), toJ(cx), toJ(q), ...T.map(toJ)],
    [mdN(that - xs[2] * (Wt.delta + Wt.c)), taux, ...Wt.V.map(v => mdN(-xs[2] * v)), ...EX_POWERS.map(i => mdN(-xs[i]))]);
  exNeed(c1[2] === 0n, 'polynomial check');
  onProg && onProg('verify', 0.4); await yieldUI();
  let factors = [1n];
  for (const t of folds) { const ti = invN(t), next = []; for (const f of factors) next.push(f * ti % NN, f * t % NN); factors = next; }
  const p = [...g, ...h, u, toJ(HPT), toJ(ai), toJ(ao), toJ(s), ...L.map(toJ), ...R.map(toJ)];
  const coeff = [];
  for (let i = 0; i < E2_N; i++) coeff.push(mdN(a * factors[i] - x * Wt.yi[i] % NN * Wt.r[i]));
  for (let i = 0; i < E2_N; i++) coeff.push(mdN(b * factors[E2_N - 1 - i] % NN * Wt.yi[i] + 1n - Wt.yi[i] * mdN(x * Wt.l[i] + Wt.o[i])));
  coeff.push(mdN(w * (a * b - that)), mu, mdN(-x), mdN(-xs[2]), mdN(-xs[3]));
  for (const t of folds) coeff.push(mdN(-t * t));
  for (const t of folds) { const ti = invN(t); coeff.push(mdN(-ti * ti)); }
  onProg && onProg('verify', 0.5); await yieldUI();
  exNeed(p.length === coeff.length && msm(p, coeff)[2] === 0n, 'inner product check');
  return { ok: true, ms: performance.now() - t0 };
}
/* Private holder check. The caller supplies an independently authenticated key, context and record reference.
   allowNegated accepts a record proved for −Q, as for an existing key replaced by n − P (Paper I v3.9, Section 6). */
async function exact255Holder(d, role, file, key, context, reference, allowNegated = false) {
  exNeed(key && context && reference, 'independent references required');
  exNeed(file && typeof file === 'object' && Object.keys(file).sort().join() === 'opening,ref,role,word', 'receipt fields');
  exNeed((role === 'K' || role === 'X') && file.role === role, 'receipt role');
  exNeed(file.ref === reference && reference === bytesToHex(sha256(TE.encode(exCanonical(d)))), 'record reference');
  await exact255Verify(d, null, context);
  const ref = exPoint(String(key).toLowerCase()), got = exPoint(d.Q);
  exNeed(jEq(toJ(got), toJ(ref)) || (allowNegated && jEq(toJ(got), jNeg(toJ(ref)))), 'unexpected public key');
  const word = exScalar(file.word), opening = exScalar(file.opening);
  exNeed(e2Word(word), 'word outside [1, 2^255)');
  exNeed(jEq(jAdd(mulG(word), mulH(opening)), toJ(exPoint(d['C' + role]))), 'receipt mismatch');
  return true;
}

/* ---- the 255-bit profile as a fourth proof system in the Classic lab ---- */
async function exact255Lab(Kv, Xv, q, Qaff, onProg, ctx, cheatT) {
  const r = await exact255Prove(Kv, Xv, ctx || 'route 1', onProg, { q, Q: Qaff, t: cheatT || 0n, lab: true });
  const pf = { sys: 'exact255', rec: r.rec, ctx: r.rec.ctx, Q: exPoint(r.rec.Q), CK: exPoint(r.rec.CK), CX: exPoint(r.rec.CX) };
  return { pf, sec: { rK: exScalar(r.files[0].opening), rX: exScalar(r.files[1].opening) }, files: r.files, ms: r.ms, size: r.size };
}
async function exact255LabVerify(pf, onProg) {
  const t0 = performance.now();
  try { await exact255Verify(pf.rec, null, null, onProg); return { ok: true, ms: performance.now() - t0 }; }
  catch (e) { if (!e.exact) throw e; return { ok: false, ms: performance.now() - t0, fail: { part: EX_REASONS[e.message] || e.message } }; }
}
/* Keys and shares for this profile. A new key is uniform on [1, (n−1)/2]; the shares are uniform 255-bit words. */
const halfKey = () => 1n + secureBelow((NN - 1n) / 2n);
/* True when the current split can be proved with this profile: P below 2^255 and every share, including a changed copy of X, a 255-bit word. */
const fits255 = () => SH.K === null || (SH.P < E2_LIMIT && [SH.K, SH.X, SH.X0, ...SH.routes.flatMap(r => [r.K, r.X])].every(e2Word) && SH.K !== SH.X);
