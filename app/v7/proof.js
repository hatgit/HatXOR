// Adapted from the Paper I v6.1 Bulletproofs prototype. New statement and transcript.
function circuit(width){
const B=width, D=B/128, BP_N=4*B, BP_LOG=Math.log2(BP_N), BP_NQ=6*B+3*D;
const BPTAG = B===256?'VXS/entropy-bp/research1':'VXS/entropy-bp/128/research1';
let BPG = null;
async function bpGens(onProg) {
  if (BPG) return BPG;
  const t0 = performance.now(), g = [], h = [];
  for (let i = 0; i < BP_N; i++) {
    g.push(toJ(hashToCurve(BPTAG+'/g/' + i)));
    h.push(toJ(hashToCurve(BPTAG+'/h/' + i)));
    if ((i & 63) === 63) { onProg && onProg('gens', (i + 1) / BP_N); await yieldUI(); }
  }
  BPG = { g, h, u: toJ(hashToCurve(BPTAG+'/u')), ms: performance.now() - t0 };
  return BPG;
}
function ip(a, b) { let s = 0n; for (let i = 0; i < a.length; i++) s += a[i] * b[i]; return s % NN; }
/* Pippenger multi-scalar multiplication: Σ k_i · P_i */
function msm(pts, scs) {
  const N = pts.length;
  if (!N) return JZERO;
  const c = N < 16 ? 2 : N < 64 ? 4 : N < 512 ? 6 : N < 1500 ? 7 : 8;
  const nb = (1 << c) - 1, mask = BigInt(nb), ks = scs.map(mdN);
  const W = Math.ceil(256 / c);
  let acc = JZERO;
  for (let w = W - 1; w >= 0; w--) {
    for (let i = 0; i < c; i++) acc = jDouble(acc);
    const bk = new Array(nb).fill(null), sh = BigInt(w * c);
    for (let i = 0; i < N; i++) {
      const d = Number((ks[i] >> sh) & mask);
      if (d) bk[d - 1] = bk[d - 1] ? jAdd(bk[d - 1], pts[i]) : pts[i];
    }
    let run = JZERO, sum = JZERO;
    for (let j = nb - 1; j >= 0; j--) { if (bk[j]) run = jAdd(run, bk[j]); sum = jAdd(sum, run); }
    acc = jAdd(acc, sum);
  }
  return acc;
}
/* k1·P1 + k2·P2 with shared doublings (used to fold generators) */
function mul2(p1, k1, p2, k2) {
  k1 = mdN(k1); k2 = mdN(k2);
  const t1 = [JZERO, p1], t2 = [JZERO, p2];
  for (let i = 2; i < 16; i++) { t1.push(jAdd(t1[i - 1], p1)); t2.push(jAdd(t2[i - 1], p2)); }
  let acc = JZERO;
  for (let s = 252; s >= 0; s -= 4) {
    acc = jDouble(jDouble(jDouble(jDouble(acc))));
    const d1 = Number((k1 >> BigInt(s)) & 15n), d2 = Number((k2 >> BigInt(s)) & 15n);
    if (d1) acc = jAdd(acc, t1[d1]);
    if (d2) acc = jAdd(acc, t2[d2]);
  }
  return acc;
}

const trStart = ctx => { const c = TE.encode(ctx || ''); return taggedHash(BPTAG, bcat(TE.encode(BPTAG+'/v1'), new Uint8Array([c.length]), c)); };
const trPts = (st, ...pts) => taggedHash(BPTAG, bcat(st, ...pts.map(compressed)));
const trSc = (st, ...sc) => taggedHash(BPTAG, bcat(st, ...sc.map(be32)));
function trChal(st,lab) {
  const x=numOf(taggedHash(BPTAG+'/challenge',bcat(st,TE.encode(lab)))) % NN;
  if(!x) throw Error('Zero transcript challenge.');
  return x;
}
/* the circuit, flattened with the verifier's challenges: z^{Q+1}·W_L, ·W_R, ·W_O, ·W_V, ⟨z^{Q+1}, c⟩ and δ(y, z) */
function bpWeights(y, z) {
  const n = BP_N, yinv = invN(y), yn = new Array(n), yi = new Array(n);
  yn[0] = 1n; yi[0] = 1n;
  for (let i = 1; i < n; i++) { yn[i] = yn[i - 1] * y % NN; yi[i] = yi[i - 1] * yinv % NN; }
  const zp = new Array(BP_NQ); zp[0] = z;                 /* zp[q] = z^(q+1) weights constraint q */
  for (let q = 1; q < BP_NQ; q++) zp[q] = zp[q - 1] * z % NN;
  const WL = new Array(n).fill(0n), WR = new Array(n).fill(0n), WO = new Array(n).fill(0n);
  for (let i = 0; i < 2*B; i++) { WL[i] += zp[i]; WR[i] -= zp[i]; WO[i] += zp[2*B + i]; }   /* a_L − a_R = 1, a_O = 0 */
  for (let i = 0; i < B; i++) {
    // One or two 128-bit limbs per word, low limb first. No reduction of entropy.
    const t = 1n << BigInt(i % 128), j = i < 128 ? 0 : 1;
    const e = zp[6*B+2*D+j];
    WL[i] += t * (zp[6*B+j] + e) - zp[4*B+i];
    WL[B+i] += t * (zp[6*B+D+j] + e) - zp[5*B+i];
    WL[2*B + i] += zp[4*B + i];
    WR[2*B + i] += zp[5*B + i];
    WO[2*B + i] -= 2n * t * e;
  }
  for (let i = 0; i < n; i++) { WL[i] = mdN(WL[i]); WR[i] = mdN(WR[i]); WO[i] = mdN(WO[i]); }
  let zc = 0n; for (let i = 0; i < 2*B; i++) zc += zp[i];
  let delta = 0n; for (let i = 0; i < n; i++) delta += yi[i] * WR[i] % NN * WL[i];
  return { yn, yi, WL, WR, WO, WV: zp.slice(6*B), zc: mdN(zc), delta: mdN(delta) };
}
async function bpProve(Kv, Xv, gam, ctx, onProg) {
  const { g, h, u } = await bpGens(onProg);
  const t0 = performance.now(), n = BP_N;
  Hgen();
  const aL = new Array(n).fill(0n), aR = new Array(n).fill(0n), aO = new Array(n).fill(0n);
  for (let i = 0; i < B; i++) {
    const kb = (Kv >> BigInt(i)) & 1n, xb = (Xv >> BigInt(i)) & 1n;
    aL[i] = kb; aR[i] = mdN(kb - 1n); aL[B + i] = xb; aR[B + i] = mdN(xb - 1n);
    aL[2*B + i] = kb; aR[2*B + i] = xb; aO[2*B + i] = kb & xb;
  }
  const values=[Kv,Xv,Kv^Xv].flatMap(v=>limbs(v,B));
  const V=values.map((v,i)=>jAdd(mulG(v),mulH(gam[i])));
  const alpha=randomKey(), beta=randomKey(), rho=randomKey();
  let AI = mulH(alpha), AO = mulH(beta);
  for (let i = 0; i < n; i++) {                            /* every wire is 0, 1 or −1: additions only */
    if (aL[i] === 1n) AI = jAdd(AI, g[i]);
    if (aR[i] === 1n) AI = jAdd(AI, h[i]); else if (aR[i] === NN - 1n) AI = jSub(AI, h[i]);
    if (aO[i] === 1n) AO = jAdd(AO, g[i]);
  }
  const sL = [], sR = [];
  for (let i = 0; i < n; i++) { sL.push(randomKey()); sR.push(randomKey()); }
  const S = jAdd(mulH(rho), msm(g.concat(h), sL.concat(sR)));
  onProg && onProg('prove', 0.15); await yieldUI();
  const C=batchToAffine(V);
  const [AIa,AOa,Sa]=batchToAffine([AI,AO,S]);
  let st=trPts(trStart(ctx), ...C, AIa, AOa, Sa);
  const y = trChal(st, 'y'), z = trChal(st, 'z'), W = bpWeights(y, z);
  const l1 = [], r0 = [], r1 = [], r3 = [];
  for (let i = 0; i < n; i++) {
    l1.push(mdN(aL[i] + W.yi[i] * W.WR[i]));
    r0.push(mdN(W.WO[i] - W.yn[i]));
    r1.push(mdN(W.yn[i] * aR[i] + W.WL[i]));
    r3.push(W.yn[i] * sR[i] % NN);
  }
  const tc = [ip(l1, r0), mdN(ip(aO, r1) + ip(sL, r0)), mdN(ip(l1, r3) + ip(sL, r1)), ip(aO, r3), ip(sL, r3)];  /* t1, t3, t4, t5, t6 */
  const tau = tc.map(() => randomKey());
  const Ta = batchToAffine(tc.map((t, i) => jAdd(mulG(t), mulH(tau[i]))));
  st = trPts(st, ...Ta);
  const x = trChal(st, 'x'), x2 = x * x % NN, x3 = x2 * x % NN, xs = [x, x3, x3 * x % NN, x3 * x2 % NN, x3 * x3 % NN];
  const l = [], r = [];
  for (let i = 0; i < n; i++) { l.push(mdN(l1[i] * x + aO[i] * x2 + sL[i] * x3)); r.push(mdN(r0[i] + r1[i] * x + r3[i] * x3)); }
  const that = ip(l, r);
  let taux=x2 * ip(W.WV,gam);
  for (let i = 0; i < 5; i++) taux += tau[i] * xs[i];
  taux = mdN(taux);
  const mu = mdN(alpha * x + beta * x2 + rho * x3);
  st = trSc(st, taux, mu, that);
  const w = trChal(st, 'w'), uw = mulVar(u, w);
  /* inner-product argument; h′ = y^−i · h_i is folded into the first round */
  let Gv = g, Hv = h, a = l, b = r, hf = W.yi;
  const Ls = [], Rs = [];
  for (let k = 0; k < BP_LOG; k++) {
    const m = a.length / 2;
    const aLo = a.slice(0, m), aHi = a.slice(m), bLo = b.slice(0, m), bHi = b.slice(m);
    const bHiS = hf ? bHi.map((v, i) => v * hf[i] % NN) : bHi, bLoS = hf ? bLo.map((v, i) => v * hf[m + i] % NN) : bLo;
    const L = msm(Gv.slice(m).concat(Hv.slice(0, m), [uw]), aLo.concat(bHiS, [ip(aLo, bHi)]));
    const R = msm(Gv.slice(0, m).concat(Hv.slice(m), [uw]), aHi.concat(bLoS, [ip(aHi, bLo)]));
    const [La, Ra] = batchToAffine([L, R]);
    Ls.push(La); Rs.push(Ra);
    st = trPts(st, La, Ra);
    const xk = trChal(st, 'ipa'), xi = invN(xk);
    const an = [], bn = [], Gn = [], Hn = [];
    for (let i = 0; i < m; i++) { an.push(mdN(aLo[i] * xk + aHi[i] * xi)); bn.push(mdN(bLo[i] * xi + bHi[i] * xk)); }
    if (m > 1) for (let i = 0; i < m; i++) {
      Gn.push(mul2(Gv[i], xi, Gv[m + i], xk));
      Hn.push(mul2(Hv[i], hf ? xk * hf[i] % NN : xk, Hv[m + i], hf ? xi * hf[m + i] % NN : xi));
      if ((i & 63) === 63) await yieldUI();
    }
    Gv = Gn; Hv = Hn; a = an; b = bn; hf = null;
    onProg && onProg('prove', 0.15 + 0.85 * (k + 1) / BP_LOG); await yieldUI();
  }
  return {ctx,C,AI:AIa,AO:AOa,S:Sa,T:Ta,taux,mu,that,L:Ls,R:Rs,a:a[0],b:b[0]};
}
async function bpVerify(pf, onProg) {
  const { g, h, u } = await bpGens(onProg);
  const t0 = performance.now(), n = BP_N;
  Hgen();
  const fail = f => ({ ok: false, ms: performance.now() - t0, fail: f });
  let st=trPts(trStart(pf.ctx), ...pf.C,pf.AI,pf.AO,pf.S);
  const y = trChal(st, 'y'), z = trChal(st, 'z');
  st = trPts(st, ...pf.T);
  const x = trChal(st, 'x'), x2 = x * x % NN, x3 = x2 * x % NN, xs = [x, x3, x3 * x % NN, x3 * x2 % NN, x3 * x3 % NN];
  st = trSc(st, pf.taux, pf.mu, pf.that);
  const w = trChal(st, 'w'), xk = [];
  for (let k = 0; k < BP_LOG; k++) { st = trPts(st, pf.L[k], pf.R[k]); xk.push(trChal(st, 'ipa')); }
  const W = bpWeights(y, z);
  onProg && onProg('verify', 0.2); await yieldUI();
  /* 1. t̂ is the circuit polynomial evaluated at x, with the committed values in it */
  const c1 = msm([G,toJ(HPT),...pf.C.map(toJ),...pf.T.map(toJ)],
    [mdN(pf.that-x2*(W.delta+W.zc)),pf.taux,...W.WV.map(v=>mdN(-x2*v)),...xs.map(v=>mdN(-v))]);
  if (c1[2] !== 0n) return fail({ part: 'the circuit polynomial t(x) does not match the commitments' });
  onProg && onProg('verify', 0.4); await yieldUI();
  /* 2. the inner-product argument, as one multi-scalar multiplication */
  const xinv = xk.map(invN), s = new Array(n);
  s[0] = xinv.reduce((acc, v) => acc * v % NN, 1n);
  for (let i = 1; i < n; i++) {
    const bpos = 31 - Math.clz32(i & -i);                     /* lowest set bit of i */
    const k = BP_LOG - 1 - bpos;                              /* round that split on that bit */
    s[i] = s[i ^ (1 << bpos)] * xk[k] % NN * xk[k] % NN;
  }
  const pts = [], scs = [];
  for (let i = 0; i < n; i++) { pts.push(g[i]); scs.push(pf.a * s[i] - x * W.yi[i] % NN * W.WR[i]); }
  for (let i = 0; i < n; i++) { pts.push(h[i]); scs.push(pf.b * s[n - 1 - i] % NN * W.yi[i] + 1n - W.yi[i] * mdN(x * W.WL[i] + W.WO[i])); }
  pts.push(u, toJ(HPT), toJ(pf.AI), toJ(pf.AO), toJ(pf.S));
  scs.push(w * mdN(pf.a * pf.b - pf.that), pf.mu, -x, -x2, -x3);
  for (let k = 0; k < BP_LOG; k++) { pts.push(toJ(pf.L[k]), toJ(pf.R[k])); scs.push(-xk[k] * xk[k], -xinv[k] * xinv[k]); }
  onProg && onProg('verify', 0.5); await yieldUI();
  if (msm(pts, scs)[2] !== 0n) return fail({ part: 'the inner-product argument does not check out' });
  return { ok: true, ms: performance.now() - t0 };
}

return {bpProve,bpVerify};
}
const engines={128:circuit(128),256:circuit(256)};
