"""Build HatXOR 7.8.0 from the pinned 7.7.0 application.

The Classic lab gains a fourth proof system, "Exact words · 255-bit", the
experimental profile vxs-bp-exact255-1 of Paper I v3.9, Section 6
(verifier/exact255.py, specification/exact255/). Both shares are nonzero
255-bit words, so K xor X < 2^255 < n and the circuit needs no range block.
"Exact words" stays the default. Selecting the 255-bit profile never changes a
split silently: shares drawn for the full-width profiles, or a key of 2^255 or
more, get explicit choices in the proof panel ("Split again with 255-bit
shares", "New key below 2^255", "Use n − P"). Holder checks for the new
profile accept only words in [1, 2^255). Paper links point to Paper I v3.9.

Mnemonic proofs, HatXOR Verify 7.7 and every other proof system are unchanged.
"""
import json
from hashlib import sha256
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
raw = (root/'editions/hatxor_v7_7.html').read_bytes()
if sha256(raw).hexdigest() != 'ba5f443ab74101ee69f070f5759d155b4943ff279978457333be011b5a7b4da6':
    raise ValueError('Expected archived HatXOR 7.7.0')
s = raw.decode()


def patch(before, after, count=1):
    global s
    if s.count(before) != count:
        raise ValueError('Check integration point (%d) %s' % (s.count(before), before[:90]))
    s = s.replace(before, after)


for label in ('<title>HatXOR · v7.7.0 ·', 'HatXOR <small>v7.7.0</small>'):
    patch(label, label.replace('7.7.0', '7.8.0'))

# ---------------------------------------------------------------- Classic lab
# The lab is one JSON string. Decode it, patch plain text, encode it the same way.
head = 'const classicSource='
start = s.index(head) + len(head)
c, length = json.JSONDecoder().raw_decode(s[start:])
encode = lambda text: json.dumps(text, ensure_ascii=False).replace('<', '\\u003c')
if encode(c) != s[start:start + length]:
    raise ValueError('Classic lab encoding changed')


def lab(before, after, count=1):
    global c
    if c.count(before) != count:
        raise ValueError('Check lab integration point (%d) %s' % (c.count(before), before[:90]))
    c = c.replace(before, after)


# Holder ranges: each profile states the words a holder may accept.
lab("const opens = (Caff, v, r, low = EXACT_LOW) => !!Caff && v >= low && v < NN && jEq(",
    "const opens = (Caff, v, r, low = EXACT_LOW, high = NN) => !!Caff && v >= low && v < high && jEq(")
lab("const holderLow = pf => pf && pf.sys === 'exact' ? 1n : EXACT_LOW;\n"
    "SH.zkSys = 'exact';\n"
    "const zkProver = () => SH.zkSys === 'exact' ? exactLab : SH.zkSys === 'bp' ? bpProve : proveXor;",
    "const holderLow = pf => pf && (pf.sys === 'exact' || pf.sys === 'exact255') ? 1n : EXACT_LOW;\n"
    "const holderHigh = pf => pf && pf.sys === 'exact255' ? E2_LIMIT : NN;\n"
    + (here/'exact255.js').read_text().rstrip('\n') + "\n"
    "SH.zkSys = 'exact';\n"
    "const zkProver = () => SH.zkSys === 'exact' ? exactLab : SH.zkSys === 'exact255' ? exact255Lab : SH.zkSys === 'bp' ? bpProve : proveXor;")
lab("opens: opens(pr.pf.CK, r.K, pr.sec.rK, holderLow(pr.pf)) && opens(pr.pf.CX, r.X, pr.sec.rX, holderLow(pr.pf)),",
    "opens: opens(pr.pf.CK, r.K, pr.sec.rK, holderLow(pr.pf), holderHigh(pr.pf)) && opens(pr.pf.CX, r.X, pr.sec.rX, holderLow(pr.pf), holderHigh(pr.pf)),")
lab("const oK = opens(z.pf.CK, SH.K, z.sec.rK, holderLow(z.pf)), oX = opens(z.pf.CX, SH.X, z.sec.rX, holderLow(z.pf));",
    "const oK = opens(z.pf.CK, SH.K, z.sec.rK, holderLow(z.pf), holderHigh(z.pf)), oX = opens(z.pf.CX, SH.X, z.sec.rX, holderLow(z.pf), holderHigh(z.pf));")
lab("!opens(acceptedMap.pf['C'+role],selected61(),r,holderLow(acceptedMap.pf))",
    "!opens(acceptedMap.pf['C'+role],selected61(),r,holderLow(acceptedMap.pf),holderHigh(acceptedMap.pf))")
lab("if(v<holderLow(record.pf)||v>=NN)throw Error('This value is outside the exact holder range. Rehearse recovery separately.');",
    "if(v<holderLow(record.pf)||v>=holderHigh(record.pf))throw Error('This value is outside the exact holder range. Rehearse recovery separately.');")
lab("if(r>=NN||!opens(record.pf['C'+d.role],v,r,holderLow(record.pf)))",
    "if(r>=NN||!opens(record.pf['C'+d.role],v,r,holderLow(record.pf),holderHigh(record.pf)))")
lab("opens(z.pf['C'+name],SH[name],z.sec['r'+name],holderLow(z.pf))",
    "opens(z.pf['C'+name],SH[name],z.sec['r'+name],holderLow(z.pf),holderHigh(z.pf))")
if any('holderHigh(' not in line for line in c.split('\n') if 'holderLow(' in line):
    raise ValueError('Every holder range needs both bounds')

# Dispatch.
lab("  if (pf && pf.sys === 'exact') return exactLabVerify(pf, onProg);\n",
    "  if (pf && pf.sys === 'exact') return exactLabVerify(pf, onProg);\n"
    "  if (pf && pf.sys === 'exact255') return exact255LabVerify(pf, onProg);\n")
lab("  if (pf.sys === 'exact') return pf.rec;",
    "  if (pf.sys === 'exact' || pf.sys === 'exact255') return pf.rec;")
lab("    const i = randInt(ZK_BITS);\n    if (pf.sys === 'exact') {",
    "    const i = randInt(pf.sys === 'exact255' ? E2_W : ZK_BITS);\n    if (pf.sys === 'exact' || pf.sys === 'exact255') {")
lab("(SH.zk.pf.sys === 'exact' ? 'exact' : SH.zk.pf.sys === 'bp'",
    "(SH.zk.pf.sys === 'exact' ? 'exact' : SH.zk.pf.sys === 'exact255' ? 'exact255' : SH.zk.pf.sys === 'bp'")

# Shares. With the 255-bit profile selected and P below 2^255, draw both shares as nonzero 255-bit words.
lab("  let Ks = null, Xs = null;\n  if (reuse) {",
    "  const narrow = mode === 'xor' && SH.zkSys === 'exact255' && P_ < E2_LIMIT;\n"
    "  let Ks = null, Xs = null;\n  if (reuse) {")
lab("      const k = mode === 'xor' ? rand256() : randomKey();\n"
    "      const x = shareFor(P_, k, mode);\n"
    "      if (validKey(k) && validKey(x)) { Ks = k; Xs = x; }",
    "      const k = narrow ? rand256() & (E2_LIMIT - 1n) : mode === 'xor' ? rand256() : randomKey();\n"
    "      const x = shareFor(P_, k, mode);\n"
    "      if (validKey(k) && validKey(x)) { Ks = k; Xs = x; }")
lab("    const k = SH.mode === 'xor' ? rand256() : randomKey(), x = shareFor(SH.P, k, SH.mode);",
    "    const k = SH.mode === 'xor' && SH.zkSys === 'exact255' && SH.P < E2_LIMIT ? rand256() & (E2_LIMIT - 1n)\n"
    "      : SH.mode === 'xor' ? rand256() : randomKey(), x = shareFor(SH.P, k, SH.mode);")
lab("    for(let i=0;i<64;i++){ x=SH.X0^(1n<<BigInt(randInt(256))); if(validKey(x))break; }\n"
    "    if(!validKey(x))randomFailure(); SH.X = x; }",
    "    const narrow = SH.mode === 'xor' && SH.zkSys === 'exact255' && fits255();\n"
    "    const ok = v => validKey(v) && (!narrow || (e2Word(v) && v !== SH.K));\n"
    "    for(let i=0;i<64;i++){ x=SH.X0^(1n<<BigInt(randInt(narrow ? E2_W : 256))); if(ok(x))break; }\n"
    "    if(!ok(x))randomFailure(); SH.X = x; }")
lab("  for(let i=0;i<64;i++){ Pc=randomKey(); Kc=shareFor(Pc,SH.X0,SH.mode); if(validKey(Kc))break; }",
    "  const narrow = SH.mode === 'xor' && SH.zkSys === 'exact255' && fits255();\n"
    "  for(let i=0;i<64;i++){ Pc=narrow ? halfKey() : randomKey(); Kc=shareFor(Pc,SH.X0,SH.mode); if(validKey(Kc))break; }")

# Keys. With the 255-bit profile selected, a fresh demo key is uniform on [1, (n−1)/2].
lab("$('origin712').textContent=opts.freshDemo?'Fresh demo scalar · full valid range · never fund':",
    "$('origin712').textContent=opts.freshDemo?(opts.half?'Fresh demo scalar · uniform in [1, (n−1)/2] for the 255-bit profile · never fund':'Fresh demo scalar · full valid range · never fund'):")
lab("$('rand').onclick = () => { $('keymsg').textContent = ''; setKey(randomKey(),{freshDemo:true}); flyTo(K); };",
    "$('rand').onclick = () => { $('keymsg').textContent = ''; const half = SH.mode === 'xor' && SH.zkSys === 'exact255'; setKey(half ? halfKey() : randomKey(),{freshDemo:true,half}); flyTo(K); };")
lab("    setKey(randomKey(),{centre:true,freshDemo:true});applyMask();splitKey();studioState();",
    "    setKey(SH.zkSys==='exact255'?halfKey():randomKey(),{centre:true,freshDemo:true,half:SH.zkSys==='exact255'});applyMask();splitKey();studioState();")

# Choosing a proof system. The 255-bit choices never replace a split without a click.
lab("  else if (a === 'zksys-bp' || a === 'zksys-sigma' || a === 'zksys-exact') {",
    "  else if (a === 'zk255split' || a === 'zk255new' || a === 'zk255neg') { if (!(SH.zk && SH.zk.busy) && SH.routesZk !== 'busy') narrow255(a); }\n"
    "  else if (a === 'zksys-bp' || a === 'zksys-sigma' || a === 'zksys-exact' || a === 'zksys-exact255') {")
lab("function exportBundle() {",
    "/* Make the current split usable by the 255-bit profile, by explicit request only. */\n"
    "function narrow255(a) {\n"
    "  if (SH.K === null || SH.zkSys !== 'exact255') return;\n"
    "  const P0 = SH.P; $('sreuse').checked = false;\n"
    "  if (a === 'zk255new') setKey(halfKey(), { freshDemo: true, half: true });\n"
    "  else if (a === 'zk255neg') { if (P0 < E2_LIMIT) return; setKey(NN - P0); }\n"
    "  else if (P0 >= E2_LIMIT) return;\n"
    "  if (splitKey() && a === 'zk255neg') SH.negOf = P0;\n"
    "  $('smsg').textContent = a === 'zk255new' ? 'New demo key below 2^255, split into two 255-bit shares.'\n"
    "    : a === 'zk255neg' ? 'The key is now n − P. It has the same x-coordinate as P·G, with the other y, so its public key is −Q and its address differs. '\n"
    "      + 'Recover the original key as n − (K ⊕ X), then compare it with Q.'\n"
    "    : 'Split again with two 255-bit shares. The earlier split and its proofs were discarded.';\n"
    "}\n"
    "function exportBundle() {")

# Proof panel.
lab("const z = SH.zk, sec = ms => (ms / 1000).toFixed(1) + ' s', bp = SH.zkSys === 'bp', ex = SH.zkSys === 'exact';",
    "const z = SH.zk, sec = ms => (ms / 1000).toFixed(1) + ' s', bp = SH.zkSys === 'bp', e2 = SH.zkSys === 'exact255', ex = SH.zkSys === 'exact' || e2;")
lab("h.push('<h4 id=\"proofHead\">' + (ex ? 'Public proof · exact XOR' : 'Public proof · XOR modulo n') + '</h4>');\n"
    "  const busy = (z && z.busy) || SH.routesZk === 'busy';",
    "h.push('<h4 id=\"proofHead\">' + (e2 ? 'Public proof · exact XOR · 255-bit (experimental)' : ex ? 'Public proof · exact XOR' : 'Public proof · XOR modulo n') + '</h4>');\n"
    "  const busy = (z && z.busy) || SH.routesZk === 'busy', wide = e2 && !fits255();")
lab("'<button class=\"chip' + (ex ? ' on' : '') + '\" data-act=\"zksys-exact\"' + (busy ? ' disabled' : '') + ' title=\"Paper I profile vxs-bp-exact-1\">Exact words · ~1.2 KB</button>' +",
    "'<button class=\"chip' + (ex && !e2 ? ' on' : '') + '\" data-act=\"zksys-exact\"' + (busy ? ' disabled' : '') + ' title=\"Paper I profile vxs-bp-exact-1\">Exact words · ~1.2 KB</button>' +\n"
    "    '<button class=\"chip' + (e2 ? ' on' : '') + '\" data-act=\"zksys-exact255\"' + (busy ? ' disabled' : '') + ' title=\"Experimental. Paper I v3.9 profile vxs-bp-exact255-1: shares are nonzero 255-bit words\">Exact words · 255-bit · ~1.1 KB · experimental</button>' +")
lab("    (ex ? '<code>∃ K, X, r_K, r_X : 1 ≤ K, X, K ⊕ X < n ∧ C_K = K·G + r_K·H ∧ C_X = X·G + r_X·H ∧ (K ⊕ X)·G = P·G</code><br>' +",
    "    (e2 ? '<code>∃ K, X, r_K, r_X : 1 ≤ K, X < 2^255 ∧ K ⊕ X ≠ 0 ∧ C_K = K·G + r_K·H ∧ C_X = X·G + r_X·H ∧ (K ⊕ X)·G = P·G</code><br>' +\n"
    "          'Experimental, from Paper I v3.9, Section 6. A Bulletproofs circuit with 768 active gates padded to 1,024. It checks every bit of K and X ' +\n"
    "          'as a 255-bit word, forms K ⊕ X, and shows that K, X and K ⊕ X are nonzero. A 255-bit word is always below n, so no word can wrap ' +\n"
    "          'and an opening fixes the exact stored word without a range check. The key must be below 2^255. ' +\n"
    "          'The SHA-256 digest of the circuit enters the first challenge. The proof is 29 points and 6 numbers.'\n"
    "    : ex ? '<code>∃ K, X, r_K, r_X : 1 ≤ K, X, K ⊕ X < n ∧ C_K = K·G + r_K·H ∧ C_X = X·G + r_X·H ∧ (K ⊕ X)·G = P·G</code><br>' +")
lab("    ' All three include a Schnorr proof that the dealer knows a scalar behind P·G.",
    "    ' All four include a Schnorr proof that the dealer knows a scalar behind P·G.")
lab("  h.push('<div class=\"row\" style=\"margin-top:7px\">' +\n"
    "    '<button class=\"chip\" data-act=\"zkprove\" style=\"font-weight:600;border-color:#c792ea;color:#c792ea\"' + (busy ? ' disabled' : '') + '>' +",
    "  if (wide) h.push('<div class=\"zkbox\" id=\"wide255\"><b>' + (SH.P >= E2_LIMIT ? 'This key is 2^255 or larger.' : 'These shares are not all 255-bit words.') + '</b> ' +\n"
    "    (SH.P >= E2_LIMIT\n"
    "      ? 'The 255-bit profile needs P below 2^255, so that K ⊕ X = P holds with 255-bit shares. Choose a new demo key, or replace P with n − P, ' +\n"
    "        'which is below 2^255 and has the same x-coordinate: its public key is −Q. Recovery then compares K ⊕ X with both Q and −Q.' +\n"
    "        '<div class=\"row\" style=\"margin-top:6px\"><button class=\"chip\" data-act=\"zk255new\"' + (busy ? ' disabled' : '') + '>New key below 2^255</button>' +\n"
    "        '<button class=\"chip\" data-act=\"zk255neg\"' + (busy ? ' disabled' : '') + '>Use n − P</button></div>'\n"
    "      : 'They were drawn for a full-width profile, or a copy was changed. Split again to draw two 255-bit shares for this key. This discards the current split and its proofs.' +\n"
    "        '<div class=\"row\" style=\"margin-top:6px\"><button class=\"chip\" data-act=\"zk255split\"' + (busy ? ' disabled' : '') + '>Split again with 255-bit shares</button></div>') +\n"
    "    '</div>');\n"
    "  if (e2 && SH.K !== null && SH.negOf != null && SH.P === NN - SH.negOf) h.push('<div class=\"zkbox\" id=\"neg255\"><b>This key is n − P.</b> ' +\n"
    "    'It replaced an original key P of 2^255 or more. Both have the same x-coordinate, and this key\\'s public key is −Q. ' +\n"
    "    'To recover the original, compute n − (K ⊕ X) and compare it with Q. A holder check against Q accepts this record only when negation is allowed.</div>');\n"
    "  h.push('<div class=\"row\" style=\"margin-top:7px\">' +\n"
    "    '<button class=\"chip\" data-act=\"zkprove\" style=\"font-weight:600;border-color:#c792ea;color:#c792ea\"' + (busy || wide ? ' disabled' : '') + '>' +")
lab("    '<button class=\"chip\" data-act=\"zkatk\"' + (!z || !z.pf || busy ? ' disabled' : '') +",
    "    '<button class=\"chip\" data-act=\"zkatk\"' + (!z || !z.pf || busy || wide ? ' disabled' : '') +")
lab("(z.sys === 'exact' ? 'Exact' : z.sys === 'bp' ? 'Legacy Bulletproofs' : 'Sigma') + ' proof: <b>'",
    "(z.sys === 'exact' ? 'Exact' : z.sys === 'exact255' ? 'Exact 255-bit' : z.sys === 'bp' ? 'Legacy Bulletproofs' : 'Sigma') + ' proof: <b>'")
lab("(z.ver.ok ? (z.sys === 'exact' ? 'Exact XOR relation verified, with K, X and K ⊕ X below n, for the point shown as '",
    "(z.ver.ok ? (z.sys === 'exact255' ? 'Exact XOR relation verified, with K and X nonzero 255-bit words and K ⊕ X nonzero, for the point shown as '\n"
    "        : z.sys === 'exact' ? 'Exact XOR relation verified, with K, X and K ⊕ X below n, for the point shown as '")
lab("(z.sys === 'exact' ? 'and the exact profile keeps each word below n' : 'with each word at least 2^256 − n')",
    "(z.sys === 'exact255' ? 'and the 255-bit profile keeps each word in [1, 2^255)' : z.sys === 'exact' ? 'and the exact profile keeps each word below n' : 'with each word at least 2^256 − n')")
lab("It gives an accepting-tree argument for the exact profile, with an asymptotic bound.",
    "It gives an accepting-tree argument with a concrete bound for the exact profile and the experimental 255-bit profile.")
lab("<td class=\"c\">Bulletproofs uses 1,149 bytes, Sigma 123,744 bytes and the exact profile 1,215 bytes before the statement and JSON framing.</td>",
    "<td class=\"c\">Bulletproofs uses 1,149 bytes, Sigma 123,744 bytes, the exact profile 1,215 bytes and the 255-bit profile 1,149 bytes before the statement and JSON framing.</td>")

# Wide shares never reach the 255-bit prover, whichever button asks for a proof.
NARROW_ERR = "The 255-bit profile needs a key below 2^255 and two 255-bit shares. Choose an option in the proof panel."
lab("  if (SH.K === null || SH.mode !== 'xor' || (SH.zk && SH.zk.busy) || SH.routesZk === 'busy') return;\n  const tampered = SH.X !== SH.X0;",
    "  if (SH.K === null || SH.mode !== 'xor' || (SH.zk && SH.zk.busy) || SH.routesZk === 'busy') return;\n"
    "  if (SH.zkSys === 'exact255' && !fits255()) throw new Error('" + NARROW_ERR + "');\n  const tampered = SH.X !== SH.X0;")
lab("  if (SH.K === null || SH.mode !== 'xor' || SH.routesZk === 'busy' || (SH.zk && SH.zk.busy)) return;\n  const splitId = SH.KG,",
    "  if (SH.K === null || SH.mode !== 'xor' || SH.routesZk === 'busy' || (SH.zk && SH.zk.busy)) return;\n"
    "  if (SH.zkSys === 'exact255' && !fits255()) throw new Error('" + NARROW_ERR + "');\n  const splitId = SH.KG,")
lab("    const changedCopy=active && SH.X!==SH.X0;\n",
    "    const changedCopy=active && SH.X!==SH.X0, wide=active && SH.zkSys==='exact255' && !fits255();\n")
lab("    $('allProofs6').disabled=busy||n<2||changedCopy;", "    $('allProofs6').disabled=busy||n<2||changedCopy||wide;")
lab("    $('prove6').disabled=!active||busy||changedCopy;", "    $('prove6').disabled=!active||busy||changedCopy||wide;")
lab("    $('studioMessage6').textContent=changedCopy?",
    "    $('studioMessage6').textContent=wide?'The 255-bit profile needs a key below 2^255 and two 255-bit shares. '+(SH.X!==SH.X0?'Restore X, or replace':'Replace')+' with a new demo to draw both, or open All share controls to choose.':changedCopy?")

# Public records.
lab("['bulletproofs-v1','sigma-v2','vxs-bp-exact-1'].includes(d.system)",
    "['bulletproofs-v1','sigma-v2','vxs-bp-exact-1','vxs-bp-exact255-1'].includes(d.system)")
lab("  if (d.system==='vxs-bp-exact-1') { pf.sys='exact'; pf.rec=d; return pf; }",
    "  if (d.system==='vxs-bp-exact-1') { pf.sys='exact'; pf.rec=d; return pf; }\n"
    "  if (d.system==='vxs-bp-exact255-1') { pf.sys='exact255'; pf.rec=d; return pf; }")
lab("['sigma-v2','bulletproofs-v1','vxs-bp-exact-1'].includes(parsed.system)",
    "['sigma-v2','bulletproofs-v1','vxs-bp-exact-1','vxs-bp-exact255-1'].includes(parsed.system)")
lab("data.system==='vxs-bp-exact-1'?'This format keeps K, X and K xor X below n, so a holder check identifies the exact word.':",
    "data.system==='vxs-bp-exact255-1'?'This experimental format keeps K and X in [1, 2^255) and K xor X nonzero, so a holder check identifies the exact word.':\n"
    "        data.system==='vxs-bp-exact-1'?'This format keeps K, X and K xor X below n, so a holder check identifies the exact word.':")
lab("produces a public sigma-v2, vxs-bp-exact-1 or legacy bulletproofs-v1 record.",
    "produces a public sigma-v2, vxs-bp-exact-1, experimental vxs-bp-exact255-1 or legacy bulletproofs-v1 record.")

# Studio.
lab('<option value="exact">Exact</option><option value="sigma">Sigma</option>',
    '<option value="exact">Exact</option><option value="exact255">Exact 255-bit (experimental)</option><option value="sigma">Sigma</option>')

# Paper panel: Paper I v3.9.
lab('<div class="kicker">Paper I · Research draft v3.7 &nbsp; / &nbsp; Steven Hatzakis</div>\n    <h1>Verifiable XOR key splitting</h1>',
    '<div class="kicker">Paper I · Research draft v3.9 &nbsp; / &nbsp; Steven Hatzakis</div>\n    <h1>Checks pass, recovery fails</h1>')
lab('<tr><th>Exact</th><td>1,215</td></tr>',
    '<tr><th>Exact</th><td>1,215</td></tr><tr><th>Exact 255-bit (experimental)</th><td>1,149</td></tr>')
lab('The legacy circuit uses 768 gates, padded to 1,024, and omits those range checks. Paper I keeps it only as a comparison.</p>',
    'The experimental 255-bit circuit (Paper I v3.9, Section 6) also uses 768 gates, padded to 1,024: both shares are nonzero 255-bit words, '
    'so K ⊕ X is always below n and no range check is needed. The legacy circuit uses 768 gates, padded to 1,024, and omits those range checks. '
    'Paper I keeps it only as a comparison.</p>')
lab('<p>Paper I v3.7 is published in the project repository under CC BY 4.0.',
    '<p>Paper I v3.9 is published in the project repository under CC BY 4.0.')
for ext in ('pdf', 'tex'):
    lab('blob/main/paper/vxs_paper_draft_v3_7.' + ext, 'blob/main/paper/vxs_paper_v3_9.' + ext)
lab('blob/main/paper/vxs_overleaf_v3_7.zip', 'blob/main/paper/vxs_overleaf_v3_9.zip')
if 'v3_7' in c or 'v3.7' in c:
    raise ValueError('Paper I v3.7 reference left in the lab')

# Proof panel feedback, for every proof system. Disabled buttons in the share
# panel looked enabled, so Verify and Export seemed dead before a proof existed;
# say what to do first, and make a repeat Verify visibly respond.
lab('#desk button:disabled{opacity:.48;cursor:default}',
    '#desk button:disabled{opacity:.48;cursor:default}\n#shareinfo button:disabled{opacity:.42;cursor:not-allowed}')
lab("'>Export proof</button></div><div class=\"pub6\">For the reviewer · proof, Q, route and public metadata. Cannot recover P.</div>'",
    "'>Export proof</button></div>' + (z && z.pf ? '' : '<div class=\"sub2\" id=\"zkfirst\">' + (wide ? 'Choose an option above, then build the proof.' : 'Build the proof first. Verify, the two demos and Export need it.') + '</div>') + "
    "'<div class=\"pub6\">For the reviewer · proof, Q, route and public metadata. Cannot recover P.</div>'")
lab("if (corrupt) SH.zk.bad = v; else SH.zk.ver = v;",
    "if (corrupt) SH.zk.bad = v; else { v.n = ((SH.zk.ver && SH.zk.ver.n) || 1) + 1; SH.zk.ver = v; }")
lab("sec(z.ver.ms) + '</span></span>",
    "sec(z.ver.ms) + (z.ver.n > 1 ? ' · checked ' + z.ver.n + ' times' : '') + '</span></span>")

s = s[:start] + encode(c) + s[start + length:]
(root/'hatxor_v7_8.html').write_text(s)
print('hatxor_v7_8.html', sha256(s.encode()).hexdigest())
