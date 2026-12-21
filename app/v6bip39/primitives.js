// Arithmetic, hashes, address and proof primitives from v6.1.
const P  = 0xfffffffffffffffffffffffffffffffffffffffffffffffffffffffefffffc2fn;
const NN = 0xfffffffffffffffffffffffffffffffebaaedce6af48a03bbfd25e8cd0364141n;
const GX = 0x79be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798n;
const GY = 0x483ada7726a3c4655da4fbfc0e1108a8fd17b448a68554199c47d08ffb10d4b8n;
const G  = [GX, GY, 1n];
const JZERO = [0n, 1n, 0n];
const mod = a => { const r = a % P; return r >= 0n ? r : r + P; };
function powMod(b, e, m) { let r = 1n; b = ((b % m) + m) % m; while (e > 0n) { if (e & 1n) r = (r * b) % m; b = (b * b) % m; e >>= 1n; } return r; }
const inv = a => powMod(a, P - 2n, P);
function jDouble(p) {
  const [X, Y, Z] = p;
  if (Y === 0n || Z === 0n) return JZERO;
  const A = (Y * Y) % P, B = (4n * X * A) % P, C = (8n * A * A) % P, D = (3n * X * X) % P;
  const X3 = mod(D * D - 2n * B);
  return [X3, mod(D * (B - X3) - C), (2n * Y * Z) % P];
}
function jAdd(p, q) {
  if (p[2] === 0n) return q;
  if (q[2] === 0n) return p;
  const [X1, Y1, Z1] = p, [X2, Y2, Z2] = q;
  const Z1Z1 = (Z1 * Z1) % P, Z2Z2 = (Z2 * Z2) % P;
  const U1 = (X1 * Z2Z2) % P, U2 = (X2 * Z1Z1) % P;
  const S1 = (Y1 * Z2 % P) * Z2Z2 % P, S2 = (Y2 * Z1 % P) * Z1Z1 % P;
  const H = mod(U2 - U1), r = mod(S2 - S1);
  if (H === 0n) return r === 0n ? jDouble(p) : JZERO;
  const HH = (H * H) % P, HHH = (HH * H) % P, V = (U1 * HH) % P;
  const X3 = mod(r * r - HHH - 2n * V);
  return [X3, mod(r * (V - X3) - S1 * HHH), (Z1 * Z2 % P) * H % P];
}
function jToAffine(p) {
  if (p[2] === 0n) return null;
  const zi = inv(p[2]), zi2 = (zi * zi) % P;
  return [(p[0] * zi2) % P, (p[1] * zi2 % P) * zi % P];
}
function batchToAffine(pts) {
  const n = pts.length, pref = new Array(n), out = new Array(n);
  let acc = 1n;
  for (let i = 0; i < n; i++) { pref[i] = acc; if (pts[i][2] !== 0n) acc = (acc * pts[i][2]) % P; }
  let ia = inv(acc);
  for (let i = n - 1; i >= 0; i--) {
    if (pts[i][2] === 0n) { out[i] = null; continue; }
    const zi = (ia * pref[i]) % P;
    ia = (ia * pts[i][2]) % P;
    const zi2 = (zi * zi) % P;
    out[i] = [(pts[i][0] * zi2) % P, (pts[i][1] * zi2 % P) * zi % P];
  }
  return out;
}
const WBITS = 4, WSIZE = 16, NWIN = 64;
let GTAB = null;
function buildTable() {
  GTAB = [];
  let base = G;
  for (let w = 0; w < NWIN; w++) {
    const row = [JZERO]; let acc = JZERO;
    for (let i = 1; i < WSIZE; i++) { acc = jAdd(acc, base); row.push(acc); }
    GTAB.push(row);
    for (let i = 0; i < WBITS; i++) base = jDouble(base);
  }
}
function mulG(k) {
  k = ((k % NN) + NN) % NN;
  if (k === 0n) return JZERO;
  if (!GTAB) buildTable();
  let acc = JZERO, kk = k;
  for (let w = 0; w < NWIN && kk > 0n; w++) {
    const d = Number(kk & 15n);
    if (d) acc = jAdd(acc, GTAB[w][d]);
    kk >>= 4n;
  }
  return acc;
}
function liftX(x) {
  if (x <= 0n || x >= P) return null;
  const c = mod(x * x % P * x + 7n), y = powMod(c, (P + 1n) / 4n, P);
  if ((y * y) % P !== c) return null;
  return [x, (y & 1n) ? P - y : y];
}
/* ============================================================ hashes */
const K256 = new Uint32Array([0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,
0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,
0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,
0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,
0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,
0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,
0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2]);
const W256 = new Uint32Array(64);
function sha256(msg) {
  const len = msg.length, total = Math.ceil((len + 9) / 64) * 64;
  const buf = new Uint8Array(total); buf.set(msg); buf[len] = 0x80;
  const dv = new DataView(buf.buffer), bits = len * 8;
  dv.setUint32(total - 4, bits >>> 0); dv.setUint32(total - 8, Math.floor(bits / 4294967296));
  let h0=0x6a09e667,h1=0xbb67ae85,h2=0x3c6ef372,h3=0xa54ff53a,h4=0x510e527f,h5=0x9b05688c,h6=0x1f83d9ab,h7=0x5be0cd19;
  for (let off = 0; off < total; off += 64) {
    for (let i = 0; i < 16; i++) W256[i] = dv.getUint32(off + i * 4);
    for (let i = 16; i < 64; i++) {
      const a = W256[i-15], b = W256[i-2];
      const s0 = ((a>>>7)|(a<<25)) ^ ((a>>>18)|(a<<14)) ^ (a>>>3);
      const s1 = ((b>>>17)|(b<<15)) ^ ((b>>>19)|(b<<13)) ^ (b>>>10);
      W256[i] = (W256[i-16] + s0 + W256[i-7] + s1) >>> 0;
    }
    let a=h0,b=h1,c=h2,d=h3,e=h4,f=h5,g=h6,h=h7;
    for (let i = 0; i < 64; i++) {
      const S1 = ((e>>>6)|(e<<26)) ^ ((e>>>11)|(e<<21)) ^ ((e>>>25)|(e<<7));
      const t1 = (h + S1 + ((e & f) ^ (~e & g)) + K256[i] + W256[i]) >>> 0;
      const S0 = ((a>>>2)|(a<<30)) ^ ((a>>>13)|(a<<19)) ^ ((a>>>22)|(a<<10));
      const t2 = (S0 + ((a & b) ^ (a & c) ^ (b & c))) >>> 0;
      h=g; g=f; f=e; e=(d+t1)>>>0; d=c; c=b; b=a; a=(t1+t2)>>>0;
    }
    h0=(h0+a)>>>0;h1=(h1+b)>>>0;h2=(h2+c)>>>0;h3=(h3+d)>>>0;h4=(h4+e)>>>0;h5=(h5+f)>>>0;h6=(h6+g)>>>0;h7=(h7+h)>>>0;
  }
  const out = new Uint8Array(32), odv = new DataView(out.buffer);
  [h0,h1,h2,h3,h4,h5,h6,h7].forEach((v,i) => odv.setUint32(i*4, v));
  return out;
}
const RR=[0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,7,4,13,1,10,6,15,3,12,0,9,5,2,14,11,8,3,10,14,4,9,15,8,1,2,7,0,6,13,11,5,12,1,9,11,10,0,8,12,4,13,3,7,15,14,5,6,2,4,0,5,9,7,12,2,10,14,1,3,8,11,6,15,13];
const RR2=[5,14,7,0,9,2,11,4,13,6,15,8,1,10,3,12,6,11,3,7,0,13,5,10,14,15,8,12,4,9,1,2,15,5,1,3,7,14,6,9,11,8,12,2,10,0,4,13,8,6,4,1,3,11,15,0,5,12,2,13,9,7,10,14,12,15,10,4,1,5,8,7,6,2,13,14,0,3,9,11];
const SS=[11,14,15,12,5,8,7,9,11,13,14,15,6,7,9,8,7,6,8,13,11,9,7,15,7,12,15,9,11,7,13,12,11,13,6,7,14,9,13,15,14,8,13,6,5,12,7,5,11,12,14,15,14,15,9,8,9,14,5,6,8,6,5,12,9,15,5,11,6,8,13,12,5,12,13,14,11,8,5,6];
const SS2=[8,9,9,11,13,15,15,5,7,7,8,11,14,14,12,6,9,13,15,7,12,8,9,11,7,7,12,7,6,15,13,11,9,7,15,11,8,6,6,14,12,13,5,14,13,13,7,5,15,5,8,11,14,14,6,14,6,9,12,9,12,5,15,8,8,5,12,9,12,5,14,6,8,13,6,5,15,13,11,11];
const rol = (x, n) => ((x << n) | (x >>> (32 - n))) >>> 0;
const RX = new Uint32Array(16);
function ripemd160(msg) {
  const len = msg.length, total = Math.ceil((len + 9) / 64) * 64;
  const buf = new Uint8Array(total); buf.set(msg); buf[len] = 0x80;
  const dv = new DataView(buf.buffer);
  dv.setUint32(total - 8, (len * 8) >>> 0, true);
  dv.setUint32(total - 4, Math.floor(len * 8 / 4294967296), true);
  let h0=0x67452301,h1=0xefcdab89,h2=0x98badcfe,h3=0x10325476,h4=0xc3d2e1f0;
  for (let off = 0; off < total; off += 64) {
    for (let i = 0; i < 16; i++) RX[i] = dv.getUint32(off + i * 4, true);
    let a=h0,b=h1,c=h2,d=h3,e=h4,A=h0,B=h1,C=h2,D=h3,E=h4;
    for (let j = 0; j < 80; j++) {
      const r = j >> 4; let f, k, f2, k2;
      if (r===0){f=b^c^d;k=0;} else if(r===1){f=(b&c)|(~b&d);k=0x5a827999;}
      else if(r===2){f=(b|~c)^d;k=0x6ed9eba1;} else if(r===3){f=(b&d)|(c&~d);k=0x8f1bbcdc;}
      else {f=b^(c|~d);k=0xa953fd4e;}
      if (r===0){f2=B^(C|~D);k2=0x50a28be6;} else if(r===1){f2=(B&D)|(C&~D);k2=0x5c4dd124;}
      else if(r===2){f2=(B|~C)^D;k2=0x6d703ef3;} else if(r===3){f2=(B&C)|(~B&D);k2=0x7a6d76e9;}
      else {f2=B^C^D;k2=0;}
      let t = (rol((a + f + RX[RR[j]] + k) >>> 0, SS[j]) + e) >>> 0;
      a=e; e=d; d=rol(c,10); c=b; b=t;
      t = (rol((A + f2 + RX[RR2[j]] + k2) >>> 0, SS2[j]) + E) >>> 0;
      A=E; E=D; D=rol(C,10); C=B; B=t;
    }
    const t = (h1 + c + D) >>> 0;
    h1 = (h2 + d + E) >>> 0; h2 = (h3 + e + A) >>> 0; h3 = (h4 + a + B) >>> 0; h4 = (h0 + b + C) >>> 0; h0 = t;
  }
  const out = new Uint8Array(20), odv = new DataView(out.buffer);
  [h0,h1,h2,h3,h4].forEach((v,i) => odv.setUint32(i*4, v, true));
  return out;
}
/* ---- SHA-512 and HMAC-SHA512, needed only by BIP32 child derivation ---- */
const M64 = (1n << 64n) - 1n;
const rotr64 = (x, n) => ((x >> n) | (x << (64n - n))) & M64;
const K512 = ['428a2f98d728ae22','7137449123ef65cd','b5c0fbcfec4d3b2f','e9b5dba58189dbbc',
'3956c25bf348b538','59f111f1b605d019','923f82a4af194f9b','ab1c5ed5da6d8118','d807aa98a3030242',
'12835b0145706fbe','243185be4ee4b28c','550c7dc3d5ffb4e2','72be5d74f27b896f','80deb1fe3b1696b1',
'9bdc06a725c71235','c19bf174cf692694','e49b69c19ef14ad2','efbe4786384f25e3','0fc19dc68b8cd5b5',
'240ca1cc77ac9c65','2de92c6f592b0275','4a7484aa6ea6e483','5cb0a9dcbd41fbd4','76f988da831153b5',
'983e5152ee66dfab','a831c66d2db43210','b00327c898fb213f','bf597fc7beef0ee4','c6e00bf33da88fc2',
'd5a79147930aa725','06ca6351e003826f','142929670a0e6e70','27b70a8546d22ffc','2e1b21385c26c926',
'4d2c6dfc5ac42aed','53380d139d95b3df','650a73548baf63de','766a0abb3c77b2a8','81c2c92e47edaee6',
'92722c851482353b','a2bfe8a14cf10364','a81a664bbc423001','c24b8b70d0f89791','c76c51a30654be30',
'd192e819d6ef5218','d69906245565a910','f40e35855771202a','106aa07032bbd1b8','19a4c116b8d2d0c8',
'1e376c085141ab53','2748774cdf8eeb99','34b0bcb5e19b48a8','391c0cb3c5c95a63','4ed8aa4ae3418acb',
'5b9cca4f7763e373','682e6ff3d6b2b8a3','748f82ee5defb2fc','78a5636f43172f60','84c87814a1f0ab72',
'8cc702081a6439ec','90befffa23631e28','a4506cebde82bde9','bef9a3f7b2c67915','c67178f2e372532b',
'ca273eceea26619c','d186b8c721c0c207','eada7dd6cde0eb1e','f57d4f7fee6ed178','06f067aa72176fba',
'0a637dc5a2c898a6','113f9804bef90dae','1b710b35131c471b','28db77f523047d84','32caab7b40c72493',
'3c9ebe0a15c9bebc','431d67c49c100d4c','4cc5d4becb3e42b6','597f299cfc657e2a','5fcb6fab3ad6faec',
'6c44198c4a475817'].map(h => BigInt('0x' + h));
function sha512(msg) {
  const len = msg.length, total = Math.ceil((len + 17) / 128) * 128;
  const buf = new Uint8Array(total); buf.set(msg); buf[len] = 0x80;
  let bits = BigInt(len) * 8n;
  for (let i = 0; i < 8; i++) { buf[total - 1 - i] = Number(bits & 0xffn); bits >>= 8n; }
  let h = [0x6a09e667f3bcc908n, 0xbb67ae8584caa73bn, 0x3c6ef372fe94f82bn, 0xa54ff53a5f1d36f1n,
           0x510e527fade682d1n, 0x9b05688c2b3e6c1fn, 0x1f83d9abfb41bd6bn, 0x5be0cd19137e2179n];
  const w = new Array(80);
  for (let off = 0; off < total; off += 128) {
    for (let i = 0; i < 16; i++) {
      let v = 0n; for (let j = 0; j < 8; j++) v = (v << 8n) | BigInt(buf[off + i * 8 + j]);
      w[i] = v;
    }
    for (let i = 16; i < 80; i++) {
      const a1 = w[i - 15], b1 = w[i - 2];
      const s0 = rotr64(a1, 1n) ^ rotr64(a1, 8n) ^ (a1 >> 7n);
      const s1 = rotr64(b1, 19n) ^ rotr64(b1, 61n) ^ (b1 >> 6n);
      w[i] = (w[i - 16] + s0 + w[i - 7] + s1) & M64;
    }
    let a = h[0], b = h[1], c = h[2], d = h[3], e = h[4], f = h[5], g = h[6], hh = h[7];
    for (let i = 0; i < 80; i++) {
      const S1 = rotr64(e, 14n) ^ rotr64(e, 18n) ^ rotr64(e, 41n);
      const ch = (e & f) ^ ((~e & M64) & g);
      const t1 = (hh + S1 + ch + K512[i] + w[i]) & M64;
      const S0 = rotr64(a, 28n) ^ rotr64(a, 34n) ^ rotr64(a, 39n);
      const maj = (a & b) ^ (a & c) ^ (b & c);
      const t2 = (S0 + maj) & M64;
      hh = g; g = f; f = e; e = (d + t1) & M64; d = c; c = b; b = a; a = (t1 + t2) & M64;
    }
    h = [(h[0]+a)&M64, (h[1]+b)&M64, (h[2]+c)&M64, (h[3]+d)&M64,
         (h[4]+e)&M64, (h[5]+f)&M64, (h[6]+g)&M64, (h[7]+hh)&M64];
  }
  const out = new Uint8Array(64);
  for (let i = 0; i < 8; i++) { let v = h[i]; for (let j = 7; j >= 0; j--) { out[i*8+j] = Number(v & 0xffn); v >>= 8n; } }
  return out;
}
function hmac512(key, msg) {
  const k = key.length > 128 ? sha512(key) : key;
  const pad = new Uint8Array(128); pad.set(k);
  const inner = new Uint8Array(128 + msg.length), outer = new Uint8Array(128 + 64);
  for (let i = 0; i < 128; i++) { inner[i] = pad[i] ^ 0x36; outer[i] = pad[i] ^ 0x5c; }
  inner.set(msg, 128);
  outer.set(sha512(inner), 128);
  return sha512(outer);
}
const hash160 = b => ripemd160(sha256(b));
const hash256 = b => sha256(sha256(b));
const tagCache = {};
function taggedHash(tag, msg) {
  let pre = tagCache[tag];
  if (!pre) { const t = sha256(new TextEncoder().encode(tag)); pre = new Uint8Array(64); pre.set(t); pre.set(t, 32); tagCache[tag] = pre; }
  const m = new Uint8Array(64 + msg.length); m.set(pre); m.set(msg, 64);
  return sha256(m);
}
/* ============================================================ encodings */
const CHARSET = 'qpzry9x8gf2tvdw0s3jn54khce6mua7l';
const GEN = [0x3b6a57b2,0x26508e6d,0x1ea119fa,0x3d4233dd,0x2a1462b3];
function polymod(v) { let chk = 1; for (const x of v) { const b = chk >> 25; chk = ((chk & 0x1ffffff) << 5) ^ x; for (let i = 0; i < 5; i++) if ((b >> i) & 1) chk ^= GEN[i]; } return chk >>> 0; }
function hrpExpand(h) { const a = []; for (let i = 0; i < h.length; i++) a.push(h.charCodeAt(i) >> 5); a.push(0); for (let i = 0; i < h.length; i++) a.push(h.charCodeAt(i) & 31); return a; }
function bech32Encode(hrp, data, spec) {
  const C = spec === 'bech32m' ? 0x2bc830a3 : 1;
  const pm = polymod(hrpExpand(hrp).concat(data, [0,0,0,0,0,0])) ^ C;
  const chk = []; for (let i = 0; i < 6; i++) chk.push((pm >> (5 * (5 - i))) & 31);
  return hrp + '1' + data.concat(chk).map(d => CHARSET[d]).join('');
}
function convertBits(data, from, to, pad) {
  let acc = 0, bits = 0; const out = [], maxv = (1 << to) - 1;
  for (const v of data) { acc = (acc << from) | v; bits += from; while (bits >= to) { bits -= to; out.push((acc >> bits) & maxv); } }
  if (pad && bits) out.push((acc << (to - bits)) & maxv);
  return out;
}
const segwitAddress = (hrp, ver, prog) => bech32Encode(hrp, [ver].concat(convertBits(Array.from(prog), 8, 5, true)), ver === 0 ? 'bech32' : 'bech32m');
const B58 = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz';
function base58check(payload) {
  const chk = hash256(payload).slice(0, 4);
  const full = new Uint8Array(payload.length + 4); full.set(payload); full.set(chk, payload.length);
  let x = 0n; for (const b of full) x = (x << 8n) | BigInt(b);
  let s = ''; while (x > 0n) { s = B58[Number(x % 58n)] + s; x /= 58n; }
  for (const b of full) { if (b === 0) s = '1' + s; else break; }
  return s;
}
function be32(x) { const a = new Uint8Array(32); for (let i = 31; i >= 0; i--) { a[i] = Number(x & 0xffn); x >>= 8n; } return a; }
function bytesToHex(b) { let s = ''; for (let i = 0; i < b.length; i++) s += b[i].toString(16).padStart(2, '0'); return s; }
function compressed(a) { const o = new Uint8Array(33); o[0] = (a[1] & 1n) ? 3 : 2; o.set(be32(a[0]), 1); return o; }
function p2pkhOf(h160, net) { const b = new Uint8Array(21); b[0] = net === 'tb' ? 0x6f : 0x00; b.set(h160, 1); return base58check(b); }
const p2wpkhOf = (pub, net) => segwitAddress(net, 0, hash160(pub));
function p2trOf(aff, net) {
  const xonly = be32(aff[0]);
  let t = 0n; for (const b of taggedHash('TapTweak', xonly)) t = (t << 8n) | BigInt(b);
  if (t >= NN) throw Error('Undefined Taproot tweak.');
  const Q = jToAffine(jAdd([aff[0], (aff[1] & 1n) ? P - aff[1] : aff[1], 1n], mulG(t)));
  if(!Q) throw Error('Undefined Taproot output.');
  return segwitAddress(net, 1, be32(Q[0]));
}
const ser32 = i => new Uint8Array([(i >>> 24) & 255, (i >>> 16) & 255, (i >>> 8) & 255, i & 255]);
/* CKDpriv — needs the private key, and is the only way to do a hardened step. */
function ckdPriv(k, cc, index, pub) {
  const data = new Uint8Array(37);
  if (index >= 0x80000000) { data[0] = 0; data.set(be32(k), 1); }
  else data.set(pub || compressed(jToAffine(mulG(k))), 0);   /* pub is the PARENT's, constant across a run */
  data.set(ser32(index), 33);
  const I = hmac512(cc, data);
  let IL = 0n; for (let i = 0; i < 32; i++) IL = (IL << 8n) | BigInt(I[i]);
  if (IL >= NN) return null;
  const kc = (IL + k) % NN;
  if (kc === 0n) return null;
  return { k: kc, cc: I.slice(32) };      /* no point here: a position needs only k */
}
function masterFromSeed(seed) {
  const I = hmac512(new TextEncoder().encode('Bitcoin seed'), seed);
  let k = 0n; for (let i = 0; i < 32; i++) k = (k << 8n) | BigInt(I[i]);
  if (k === 0n || k >= NN) return null;            /* ~2^-127; caller draws again */
  return { k, cc: I.slice(32) };
}
const idxName = i => i >= 0x80000000 ? (i - 0x80000000) + "'" : '' + i;
const TE = new TextEncoder();
function bcat(...a) { let n = 0; for (const x of a) n += x.length; const o = new Uint8Array(n); let i = 0; for (const x of a) { o.set(x, i); i += x.length; } return o; }
const numOf = bs => { let x = 0n; for (const v of bs) x = (x << 8n) | BigInt(v); return x; };
let HPT = null, HTAB = null;
function hashToCurve(tag) {                         /* try-and-increment: nothing up the sleeve */
  for (let i = 0; i < 256; i++) {
    const x = numOf(sha256(bcat(TE.encode(tag), new Uint8Array([i])))) % P;
    const pt = liftX(x); if (pt) return pt;
  }
  throw new Error('hash to curve failed');
}
function fixedTable(aff) {
  const tab = []; let base = [aff[0], aff[1], 1n];
  for (let w = 0; w < NWIN; w++) {
    const row = [JZERO]; let acc = JZERO;
    for (let i = 1; i < WSIZE; i++) { acc = jAdd(acc, base); row.push(acc); }
    tab.push(row);
    for (let i = 0; i < WBITS; i++) base = jDouble(base);
  }
  return tab;
}
function mulTab(tab, k) {
  k = ((k % NN) + NN) % NN; let acc = JZERO;
  for (let w = 0; w < NWIN && k > 0n; w++) { const d = Number(k & 15n); if (d) acc = jAdd(acc, tab[w][d]); k >>= 4n; }
  return acc;
}
function Hgen() { if (!HPT) { HPT = hashToCurve('XORShareMap/H/secp256k1'); HTAB = fixedTable(HPT); } return HPT; }
const mulH = k => { Hgen(); return mulTab(HTAB, k); };
const jNeg = p => p[2] === 0n ? p : [p[0], (P - p[1]) % P, p[2]];
const jSub = (a, b) => jAdd(a, jNeg(b));
function jEq(a, b) {                                /* compare Jacobian points without an inversion */
  if (a[2] === 0n || b[2] === 0n) return a[2] === 0n && b[2] === 0n;
  const z1 = a[2] * a[2] % P, z2 = b[2] * b[2] % P;
  if (a[0] * z2 % P !== b[0] * z1 % P) return false;
  return a[1] * z2 % P * b[2] % P === b[1] * z1 % P * a[2] % P;
}
function mulVar(pt, k) {                            /* 4-bit window for points that change every call */
  k = ((k % NN) + NN) % NN;
  if (k === 0n || pt[2] === 0n) return JZERO;
  const tab = [JZERO, pt]; for (let i = 2; i < 16; i++) tab.push(jAdd(tab[i - 1], pt));
  let acc = JZERO;
  for (let s = 252; s >= 0; s -= 4) {
    acc = jDouble(jDouble(jDouble(jDouble(acc))));
    const d = Number((k >> BigInt(s)) & 15n);
    if (d) acc = jAdd(acc, tab[d]);
  }
  return acc;
}
const toJ = a => [a[0], a[1], 1n];
const yieldUI = () => new Promise(r => setTimeout(r, 0));
const mdN = a => ((a % NN) + NN) % NN;
function invN(a) {                                   /* extended Euclid mod the group order */
  let t = 0n, nt = 1n, r = NN, nr = mdN(a);
  while (nr) { const qq = r / nr; [t, nt] = [nt, t - qq * nt]; [r, nr] = [nr, r - qq * nr]; }
  return mdN(t);
}
