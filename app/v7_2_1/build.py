"""Build HatXOR 7.2.1 from the frozen XOR Lab 7.2.0 distribution.

7.2.1 renames the app HatXOR and applies the security review fixes. It adds the exact profile vxs-bp-exact-1 as a
third proof system and Codex's map-split cards and check files (6cadce3).
The original proof formats are unchanged.
"""
import hashlib
import json
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
from integrate import map_cards
root = here.parents[1]
(root/'editions').mkdir(exist_ok=True)
FROZEN = 'b4e66254dfdafeb90a3e186c37fc486e1e6b532b88e019c122397437c0f43229'
OUTPUT = 'editions/hatxor_v7_2_1.html'

def read(name):
    return (here/name).read_text(encoding='utf8')

def one(s, old, new):
    if s.count(old)!=1:
        raise ValueError('Unexpected integration point '+old[:90])
    return s.replace(old,new)

def section(s, start, end, new):
    i = s.index(start)
    return one(s,s[i:s.index(end,i+len(start))],new)

def classic(c):
    # H-1, M-1: legacy commitments bind words only modulo n. A stored word in
    # [2^256 - n, n) is the only 256-bit integer with its residue.
    c=one(c,'const opens = (Caff, v, r) => !!Caff && jEq(toJ(Caff), jAdd(mulG(v), mulH(r)));',
        '''const EXACT_LOW = (1n << 256n) - NN;
const opens = (Caff, v, r) => !!Caff && v >= EXACT_LOW && v < NN && jEq(toJ(Caff), jAdd(mulG(v), mulH(r)));''')
    c=one(c,'C_K = K·G + r_K·H and C_X = X·G + r_X·H, which checks residues modulo n. Keep each opening private.',
        "C_K = K·G + r_K·H and C_X = X·G + r_X·H, ' + (z.sys === 'exact' ? 'and the exact profile keeps each word below n' "
        ": 'with each word at least 2^256 − n') + ', so the opening fixes the exact word. Keep each opening private.")
    c=one(c,"'Possession, address ownership and recovery are outside this check.'];",
        "data.system==='vxs-bp-exact-1'?'This format keeps K, X and K xor X below n, so a holder check identifies the exact word.'"
        ":'This format binds each share only modulo n. A holder check identifies the exact word only from 2^256 − n up to n − 1.',\n"
        "        'Possession, address ownership and recovery are outside this check.'];")
    c=exact(c)
    c=quantum(c)
    # Codex's map-split cards, proof and private check files (commit 6cadce3).
    c=map_cards(c,read,one,section)
    # Companion manuscript for this release.
    c=one(c,'Research draft v3.2','Research draft v3.4')
    c=one(c,'Paper I v3.2','Paper I v3.4')
    c=one(c,'vxs_paper_draft_v3_2.tex','vxs_paper_draft_v3_4.tex')
    c=one(c,'vxs_overleaf_v3_2.zip','vxs_overleaf_v3_4.zip')
    return c

def exact(c):
    # The exact profile of Paper I as a third proof system.
    c=one(c,"const opens = (Caff, v, r) => !!Caff && v >= EXACT_LOW && v < NN &&",
        "const opens = (Caff, v, r, low = EXACT_LOW) => !!Caff && v >= low && v < NN &&")
    c=one(c,"SH.zkSys = 'bp';\nconst zkProver = () => SH.zkSys === 'bp' ? bpProve : proveXor;",
        read('exact.js')+"SH.zkSys = 'bp';\nconst zkProver = () => SH.zkSys === 'exact' ? exactLab : SH.zkSys === 'bp' ? bpProve : proveXor;")
    c=one(c,"opens: opens(pr.pf.CK, r.K, pr.sec.rK) && opens(pr.pf.CX, r.X, pr.sec.rX),",
        "opens: opens(pr.pf.CK, r.K, pr.sec.rK, holderLow(pr.pf)) && opens(pr.pf.CX, r.X, pr.sec.rX, holderLow(pr.pf)),")
    c=one(c,"const oK = opens(z.pf.CK, SH.K, z.sec.rK), oX = opens(z.pf.CX, SH.X, z.sec.rX);",
        "const oK = opens(z.pf.CK, SH.K, z.sec.rK, holderLow(z.pf)), oX = opens(z.pf.CX, SH.X, z.sec.rX, holderLow(z.pf));")
    c=one(c,"opens(z.pf['C'+name],SH[name],z.sec['r'+name])","opens(z.pf['C'+name],SH[name],z.sec['r'+name],holderLow(z.pf))")
    c=one(c,"  if (pf && pf.sys === 'bp') return bpVerify(pf, onProg);",
        "  if (pf && pf.sys === 'exact') return exactLabVerify(pf, onProg);\n  if (pf && pf.sys === 'bp') return bpVerify(pf, onProg);")
    c=one(c,"function proofJSON(pf, size) {\n","function proofJSON(pf, size) {\n  if (pf.sys === 'exact') return pf.rec;                    /* the canonical record, nothing added */\n")
    c=one(c,"    if (pf.sys === 'bp') pf = { ...pf, CX: jToAffine(jAdd(toJ(pf.CX), mulG(P2N[i]))) };",
        "    if (pf.sys === 'exact') { const CX = jToAffine(jAdd(toJ(pf.CX), mulG(P2N[i]))); pf = { ...pf, CX, rec: { ...pf.rec, CX: exHex(CX) } }; }\n"
        "    else if (pf.sys === 'bp') pf = { ...pf, CX: jToAffine(jAdd(toJ(pf.CX), mulG(P2N[i]))) };")
    c=one(c,"(SH.zk.pf.sys === 'bp' ? 'bulletproofs' : 'sigma')","(SH.zk.pf.sys === 'exact' ? 'exact' : SH.zk.pf.sys === 'bp' ? 'bulletproofs' : 'sigma')")
    c=one(c,"onProg('gens', (i + 1) / BP_N)", "onProg('gens', (i + 1) / BP_N, 2 * BP_N + 1)")
    c=one(c,'function zkProg(stage, f)', 'function zkProg(stage, f, count)')
    c=one(c,"stage === 'gens' ? 'Deriving the 2,048 Bulletproofs generators (once) · '",
        "stage === 'gens' ? 'Deriving ' + count.toLocaleString('en-US') + ' generators · '")
    c=one(c,"function tamperX() {", "function tamperX() {\n  $('smsg').textContent = '';")
    c=one(c,"function shareAction(a) {",read('map-job.js')+"\nfunction shareAction(a) {")
    c=one(c,"if (a === 'zkprove') zkBuild();","if (a === 'zkprove') return mapProofJob(zkBuild);")
    c=one(c,"if (a === 'proveroutes') proveRoutes();","if (a === 'proveroutes') return mapProofJob(proveRoutes);")
    c=one(c,"$('copyError6').disabled=busy||!z?.pf;", "$('copyError6').disabled=busy||(!changedCopy&&!z?.pf);")
    c=one(c,"a === 'zksys-bp' || a === 'zksys-sigma'","a === 'zksys-bp' || a === 'zksys-sigma' || a === 'zksys-exact'")
    c=one(c,'<option value="sigma">Sigma</option></select>','<option value="sigma">Sigma</option><option value="exact">Exact</option></select>')
    # Proof panel
    c=one(c,"bp = SH.zkSys === 'bp';\n  const h = [];","bp = SH.zkSys === 'bp', ex = SH.zkSys === 'exact';\n  const h = [];")
    c=one(c,"h.push('<h4 id=\"proofHead\">Public proof · XOR modulo n</h4>');",
        "h.push('<h4 id=\"proofHead\">' + (ex ? 'Public proof · exact XOR' : 'Public proof · XOR modulo n') + '</h4>');")
    c=one(c,"""'<button class="chip' + (bp ? '' : ' on') + '" data-act="zksys-sigma"' + (busy ? ' disabled' : '') + '>Sigma protocols · ~121 KB</button></div>');""",
        """'<button class="chip' + (SH.zkSys === 'sigma' ? ' on' : '') + '" data-act="zksys-sigma"' + (busy ? ' disabled' : '') + '>Sigma protocols · ~121 KB</button>' +
    '<button class="chip' + (ex ? ' on' : '') + '" data-act="zksys-exact"' + (busy ? ' disabled' : '') + ' title="Paper I profile vxs-bp-exact-1">Exact words · ~1.2 KB</button></div>');""")
    c=one(c,"""    '<code>∃ K, X, r_K, r_X, q : C_K = K·G + r_K·H ∧ C_X = X·G + r_X·H ∧ P·G = q·G ∧ K ⊕ X ≡ q (mod n)</code><br>' +
    (bp ?""","""    (ex ? '<code>∃ K, X, r_K, r_X : 1 ≤ K, X, K ⊕ X < n ∧ C_K = K·G + r_K·H ∧ C_X = X·G + r_X·H ∧ (K ⊕ X)·G = P·G</code><br>' +
          'A Bulletproofs circuit with 1,542 active gates padded to 2,048. It checks every bit of K and X, forms K ⊕ X, and shows that K, X ' +
          'and K ⊕ X each lie between 1 and n − 1. No word can wrap past n, so an opening fixes the exact stored word. ' +
          'The SHA-256 digest of the circuit enters the first challenge. The proof is 31 points and 6 numbers.'
    : '<code>∃ K, X, r_K, r_X, q : C_K = K·G + r_K·H ∧ C_X = X·G + r_X·H ∧ P·G = q·G ∧ K ⊕ X ≡ q (mod n)</code><br>' +
    (bp ?""")
    c=one(c,"""'Simple enough to check by hand, at about 100× the size.') +
    ' Both include a Schnorr proof""","""'Simple enough to check by hand, at about 100× the size.')) +
    ' All three include a Schnorr proof""")
    c=one(c,"(z.sys === 'bp' ? 'Bulletproofs' : 'Sigma') + ' proof: <b>'","(z.sys === 'exact' ? 'Exact' : z.sys === 'bp' ? 'Bulletproofs' : 'Sigma') + ' proof: <b>'")
    c=one(c,"(z.ver.ok ? 'Public XOR relation verified modulo n for the point shown as '",
        "(z.ver.ok ? (z.sys === 'exact' ? 'Exact XOR relation verified, with K, X and K ⊕ X below n, for the point shown as ' : 'Public XOR relation verified modulo n for the point shown as ')")
    c=one(c,'Joint extraction for the compressed proof needs further review.',
        'It gives an accepting-tree argument for the exact profile, with an asymptotic bound. Joint extraction for the original compressed proof needs further review.')
    c=one(c,'Bulletproofs uses 1,149 bytes and Sigma uses 123,744 bytes before','Bulletproofs uses 1,149 bytes, Sigma 123,744 bytes and the exact profile 1,215 bytes before')
    # Public import
    c=one(c,"['bulletproofs-v1','sigma-v2'].includes(d.system),","['bulletproofs-v1','sigma-v2','vxs-bp-exact-1'].includes(d.system),")
    c=one(c,"  if (d.system==='bulletproofs-v1') {\n","  if (d.system==='vxs-bp-exact-1') { pf.sys='exact'; pf.rec=d; return pf; }\n  if (d.system==='bulletproofs-v1') {\n")
    c=one(c,"['sigma-v2','bulletproofs-v1'].includes(parsed.system)","['sigma-v2','bulletproofs-v1','vxs-bp-exact-1'].includes(parsed.system)")
    return c

def quantum(c):
    # External review feedback: say what a quantum adversary does and does not break.
    c=one(c,"<tr><td>The key\\'s own public key P·G</td><td class=\"x\">Shor-vulnerable once it is on-chain, whatever the split. Sharing protects storage, not the signature.</td></tr></table>",
        "<tr><td>The key\\'s own public key P·G</td><td class=\"x\">Shor-vulnerable once it is on-chain, whatever the split, and every proof record publishes it. Sharing protects storage, not the signature.</td></tr>' +\n"
        "    '<tr><td>Pedersen commitments C_K, C_X</td><td class=\"q\">Hiding even against a quantum adversary when the openings are uniform.</td></tr>' +\n"
        "    '<tr><td>XOR proofs and holder checks</td><td class=\"x\">Rest on discrete log. Shor yields log_G H, so a dealer could forge a proof or open C_K, C_X to other words.</td></tr></table>")
    return c

def outer(s):
    # N-2: random set label in names shown on cards and in file names.
    s=one(s,"set:recovered?'':source.id.slice(0,10)","set:recovered?'':labelOf(source)")
    s=one(s,"$('wizardSet').textContent='Set '+t.s.id.slice(0,10)+' · Route '+t.r.n;",
        "$('wizardSet').textContent='Set '+labelOf(t.s)+' · Route '+t.r.n;")
    s=one(s,"'PRIVATE - Rehearsal - '+t.s.id.slice(0,10)+' - Route '+t.r.n+'.json'",
        "'PRIVATE - Rehearsal - '+labelOf(t.s)+' - Route '+t.r.n+'.json'")
    s=one(s,"$('receipt').onclick=()=>{",read('fixes.js')+"$('receipt').onclick=()=>{")
    # N-1: second press for the original words.
    s=one(s,"all('[data-wcard]').forEach(b=>b.onclick=()=>{\n  if(lesson?.r)showCard(b.dataset.wcard,lesson.s,lesson.r);\n});",
        read('wizard-cards.js').rstrip('\n'))
    s=one(s,"  $('wizardChoice').hidden=t.step!==-1;","  disarmOriginal();\n  $('wizardChoice').hidden=t.step!==-1;")
    # Rename the app HatXOR.
    s=one(s,'<title>XOR Lab · v7.2.0 · Bitcoin, XOR and BIP39 maps</title>','<title>HatXOR · v7.2.1 · Bitcoin, XOR and BIP39 maps</title>')
    s=one(s,'</svg>XOR Lab <small>v7.2.0</small>','</svg>HatXOR <small>v7.2.1</small>')
    s=one(s,"'XOR LAB     /     PRIVATE","'HATXOR     /     PRIVATE")
    if 'XOR Lab' in s or 'v7.2.0' in s:
        raise ValueError('Old name or version left in the outer document')
    return s

def render():
    raw=(root/'editions/xor_key_share_map_v7_2.html').read_bytes()
    if hashlib.sha256(raw).hexdigest()!=FROZEN:
        raise ValueError('Expected frozen 7.2.0 source')
    s=raw.decode()
    i=s.index('const classicSource=')+len('const classicSource=')
    c,n=json.JSONDecoder().raw_decode(s[i:])
    s=outer(s[:i]+'@@FRAME@@'+s[i+n:])
    return one(s,'@@FRAME@@',json.dumps(classic(c),ensure_ascii=False).replace('<',r'\u003c'))

if __name__=='__main__':
    (root/OUTPUT).write_text(render(),encoding='utf8')
