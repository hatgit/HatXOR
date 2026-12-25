"""Build HatXOR 7.7.0 and HatXOR Verify 7.7 from the pinned 7.6.0 application.

Mnemonic proofs now use profile research-2 (specification/v7_7/README.md):
each share opening is derived from the whole share, the enrollment ID, the
route, the role and the limb index, so a holder checks a card with the words
alone. The private check file is gone from cards, kits, QR transfer and the
wizard. Research-1 proofs from 7.6 still verify. Their holder check accepts
the old file in an optional field, and without it the check does not run.

The owner package names the enrollment ID and route and states that it
contains no mnemonic. The Classic lab's proof profiles are unchanged. Its
paper links point to Paper I v3.7.
"""
from hashlib import sha256
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
(root/'editions').mkdir(exist_ok=True)
raw = (root/'editions/hatxor_v7_6.html').read_bytes()
if sha256(raw).hexdigest() != 'df4cdd0579182f31cbb89ed06c351ecb45e17ddd117938d15019f3f2df606303':
    raise ValueError('Expected archived HatXOR 7.6.0')
s = raw.decode()


def patch(before, after, count=1):
    global s
    if s.count(before) != count:
        raise ValueError('Check integration point (%d) %s' % (s.count(before), before[:90]))
    s = s.replace(before, after)


def lab(before, after):
    """Patch text the way the embedded Classic lab source stores it."""
    def stored(text):
        return text.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n').replace('<', '\\u003c')
    patch(stored(before), stored(after))


def read(name):
    return (here/name).read_text()


for label in ('<title>HatXOR · v7.6.0 ·', 'HatXOR <small>v7.6.0</small>'):
    patch(label, label.replace('7.6.0', '7.7.0'))

# ---------------------------------------------------------------- model
# Generators keep the research-1 labels. Research-2 changes only the transcript tag.
patch("// Adapted from the Paper I v6.1 Bulletproofs prototype. New statement and transcript.\nfunction circuit(width){",
      "// Adapted from the Paper I v6.1 Bulletproofs prototype. New statement and transcript.\n"
      "// One generator set per width, shared by research-1 and research-2.\nconst bpGenCache={};\n"
      "function circuit(width,rev=2){")
patch("const BPTAG = B===256?'VXS/entropy-bp/research1':'VXS/entropy-bp/128/research1';\nlet BPG = null;\n"
      "async function bpGens(onProg) {\n  if (BPG) return BPG;",
      "const GENTAG = B===256?'VXS/entropy-bp/research1':'VXS/entropy-bp/128/research1';\n"
      "const BPTAG = rev===1?GENTAG:B===256?'VXS/entropy-bp/research2':'VXS/entropy-bp/128/research2';\n"
      "async function bpGens(onProg) {\n  let BPG=bpGenCache[B];\n  if (BPG) return BPG;")
patch("    g.push(toJ(hashToCurve(BPTAG+'/g/' + i)));\n    h.push(toJ(hashToCurve(BPTAG+'/h/' + i)));",
      "    g.push(toJ(hashToCurve(GENTAG+'/g/' + i)));\n    h.push(toJ(hashToCurve(GENTAG+'/h/' + i)));")
patch("  BPG = { g, h, u: toJ(hashToCurve(BPTAG+'/u')), ms: performance.now() - t0 };",
      "  BPG = bpGenCache[B] = { g, h, u: toJ(hashToCurve(GENTAG+'/u')), ms: performance.now() - t0 };")
patch("const engines={128:circuit(128),256:circuit(256)};",
      "const engines={128:circuit(128,2),256:circuit(256,2)},legacyEngines={128:circuit(128,1),256:circuit(256,1)};\n"
      "const engineFor=(width,rev)=>(rev===1?legacyEngines:engines)[width];")

# Derived share openings (app/v7_7/opening.js), placed inside the verifier's model section.
patch("const openings=count=>Array.from({length:count},randomKey);",
      read('opening.js') + "const openings=count=>Array.from({length:count},randomKey);")
patch("  const route={A,B,n,width,open:openings(width/64),proof:null};",
      "  const route={A,B,n,width,open:[...shareOpenings(width,s.id,n,'A',A),...shareOpenings(width,s.id,n,'B',B)],proof:null};")
patch("const profiles={128:'vxs-entropy-bp-128-research-1',256:'vxs-entropy-bp-research-1'};",
      "const profiles={128:'vxs-entropy-bp-128-research-2',256:'vxs-entropy-bp-research-2'};\n"
      "const legacyProfiles={128:'vxs-entropy-bp-128-research-1',256:'vxs-entropy-bp-research-1'};")
patch("function pack(p,n,width){\n  return JSON.stringify({profile:profiles[width],",
      "function pack(p,n,width,rev=2){\n  return JSON.stringify({profile:(rev===1?legacyProfiles:profiles)[width],")
patch("kind==='public'?Object.values(profiles).includes(d.profile):d.profile===kind",
      "kind==='public'?[...Object.values(profiles),...Object.values(legacyProfiles)].includes(d.profile):d.profile===kind")
patch("  const width=d.profile===profiles[128]?128:256,k=width/128,rounds=Math.log2(width*4);",
      "  const rev=Object.values(legacyProfiles).includes(d.profile)?1:2;\n"
      "  const width=d.profile===profiles[128]||d.profile===legacyProfiles[128]?128:256,k=width/128,rounds=Math.log2(width*4);")
patch("  ensure(pack(p,d.route,width)===raw.trim(),'Unexpected fields or file order.');\n"
      "  return {p,width,id:target(d.C.slice(2*k)),route:d.route,ref:hashText(raw.trim())};",
      "  ensure(pack(p,d.route,width,rev)===raw.trim(),'Unexpected fields or file order.');\n"
      "  return {p,width,rev,id:target(d.C.slice(2*k)),route:d.route,ref:hashText(raw.trim())};")
patch("  const result=await engines[record.width].bpVerify(record.p,progress);",
      "  const result=await engineFor(record.width,record.rev).bpVerify(record.p,progress);")
patch("  const rec=await verifyRecord(raw,progress,measure);\n  ensure(rec.id===s.id,'Proof target differs from enrollment.');",
      "  const rec=await verifyRecord(raw,progress,measure);\n  ensure(rec.id===s.id&&rec.rev===2,'Proof target differs from enrollment.');")
patch("""function checkHolder(rec,role,words,raw){
  const k=rec.width/128,receipt=receipts[rec.width],d=readFileText(raw,receipt);""",
      """function checkHolder(rec,role,words,raw){
  ensure(role==='A'||role==='B','Choose holder A or B.');
  if(rec.rev===2){
    const k=rec.width/128,offset=role==='A'?0:k;
    const C=shareCommitments(rec.width,rec.id,rec.route,role,decode(words,rec.width));
    return C.every((p,i)=>p===pointHex(rec.p.C[offset+i]));
  }
  ensure(typeof raw==='string'&&raw.trim(),'This older 7.6 proof also needs the holder’s private check file.');
  const k=rec.width/128,receipt=receipts[rec.width],d=readFileText(raw,receipt);""")

# ---------------------------------------------------------------- holder check
patch('<p id="holderIntro">Verify a proof first. A holder can then compare their words and private check file with the corresponding commitments.</p>',
      '<p id="holderIntro">Verify a proof first. A holder can then compare their words with the corresponding commitments.</p>')
patch('<label for="opening">Private check file</label><input type="file" id="opening" accept=".json">\n'
      '<button id="checkFile" class="wide">Check private copy</button>',
      '<label for="opening" id="openingLabel" hidden>Private check file · older 7.6 proofs only</label>'
      '<input type="file" id="opening" accept=".json" hidden>\n'
      '<button id="checkFile" class="wide">Check transcribed card</button>')
patch('<p>Each file holds one or two private commitment openings. Keep it with the corresponding holder. Never upload it as a public proof.</p>',
      '<p>7.7 proofs need only the holder’s words. Older 7.6 proofs also need that holder’s private check file. '
      'Never upload words or a check file as a public proof.</p>')
patch("  $('holderIntro').textContent='Verify a proof first. A holder can then compare their words and private check file with the corresponding commitments.';",
      "  $('holderIntro').textContent='Verify a proof first. A holder can then compare their words with the corresponding commitments.';\n"
      "  $('opening').hidden=$('openingLabel').hidden=true;$('opening').value='';")
patch("  $('holderIntro').textContent='Check one holder against the submitted proof. This check says nothing about the other holder.'+(!id||!route?' The expected enrollment or route remains unconfirmed.':'');",
      "  $('holderIntro').textContent='Check one holder against the submitted proof. This check says nothing about the other holder.'+(!id||!route?' The expected enrollment or route remains unconfirmed.':'')+\n"
      "    (rec.rev===1?' This older 7.6 proof also needs the holder’s private check file.':' The words alone are enough.');\n"
      "  $('opening').hidden=$('openingLabel').hidden=rec.rev!==1;")
patch("  try{holderCheck(words(r[role]),privateFile(r,role),'Demo card');}catch(e){failedCard(e)}",
      "  try{holderCheck(words(r[role]),null,'Demo card');}catch(e){failedCard(e)}")
patch("""    const chosen=$('opening').files[0];
    ensure(chosen,'Choose the private check file for this holder.');
    const file=await smallFile(chosen);
    if(!token.cancel)holderCheck($('holderWords').value,file);""",
      """    let file=null;
    if(verified?.rev===1){
      const chosen=$('opening').files[0];
      ensure(chosen,'This older 7.6 proof also needs the private check file for this holder.');
      file=await smallFile(chosen);
    }
    if(!token.cancel)holderCheck($('holderWords').value,file,file?'Card and check file':'Transcribed card');""")
patch("function recordHolder(role,ok,source='Private file'){", "function recordHolder(role,ok,source='Transcribed card'){")
patch("      const ok=checkHolder(rec,role,words(r[role],r.width),privateFile(r,role));",
      "      const ok=checkHolder(rec,role,words(r[role],r.width));")
patch("        receipt:share&&r?.proof?privateFile(r,role):null};", "        receipt:null};")
patch("  $('receipt').hidden=!share||!r?.proof;", "  $('receipt').hidden=true;")

# ---------------------------------------------------------------- kits
patch('Read QR parts with a trusted copy of <b>hatxor_verify_v7_5.html</b>.',
      'Read QR parts with a trusted copy of <b>hatxor_verify_v7_7.html</b>.')
patch('Keep private files in separate locations.', 'Keep each holder’s package in a separate location.')
for role in 'AB':
    patch(f'<div><b>Holder {role} · private</b><p>Share {role} words and private check file.</p>'
          f'<button data-kit="{role}">Share {role} ZIP</button> <button data-kit="{role}" data-qr>Check {role} QR</button></div>',
          f'<div><b>Holder {role} · private</b><p>Share {role} words and check instructions.</p>'
          f'<button data-kit="{role}">Share {role} ZIP</button></div>')
patch("""    const phrase=words(r[kind],s.width),file=privateFile(r,kind);
    ensure(checkHolder(rec,kind,phrase,file),'Card check failed.');
    files['Share-'+kind+'.txt']=phrase;
    files['Private-check-'+kind+'.json']=file;
    files['Read-me.txt']=label+'PRIVATE · Holder '+kind+' only. Unencrypted. Keep apart from the other holder.\\nUse the matching public proof, expected ID and route obtained separately in HatXOR Verify. Select holder '+kind+' and check this card with the private JSON. Recovery needs both cards. Never fund or import these demo words into a wallet.';""",
      """    const phrase=words(r[kind],s.width);
    ensure(checkHolder(rec,kind,phrase),'Card check failed.');
    files['Share-'+kind+'.txt']=phrase;
    files['Read-me.txt']=label+'PRIVATE · Holder '+kind+' only. Unencrypted. Keep apart from the other holder.\\nUse the matching public proof, expected ID and route obtained separately in HatXOR Verify. Select holder '+kind+' and check these words. No private check file is needed. Recovery needs both cards. Never fund or import these demo words into a wallet.';""")
patch("""    files['Recovery.txt']=label+'PRIVATE METADATA · Keep this enrollment reference separately from the public proof. Authenticate it to the reviewer and holders.""",
      """    files['Recovery.txt']=label+'PRIVATE METADATA · Contains no mnemonic. Recovery needs both holder cards.\\nEnrollment ID: '+s.id+'\\nRoute: '+r.n+'\\nKeep this enrollment reference separately from the public proof. Give the ID and route to the reviewer and holders over a separate, authenticated channel, never alongside the proof.""")
patch("      if(['A','B'].includes(kind)){requested(r,kind+' words');requested(r,kind+' check file')}",
      "      if(['A','B'].includes(kind))requested(r,kind+' words');")
patch("""    qr?'Only holder '+kind+' should scan this private check file. The code contains openings, never the words. Use a trusted offline scanner.':
    'This unencrypted ZIP contains Share '+kind+' words and its private check file. Save only to that holder’s private location. Never put both ZIPs together.';""",
      """    'This unencrypted ZIP contains Share '+kind+' words and check instructions. Save only to that holder’s private location. Never put both ZIPs together.';""")
patch("  if(hasProof||verifiable)list.push('Public proof','A check file','B check file');",
      "  if(hasProof||verifiable)list.push('Public proof');")
patch("'Open each card separately for its words and private check file. Save the public proof once. Keep each holder’s files separate.'",
      "'Open each card separately for its words. Save the public proof once. Keep each holder’s card separate.'")

# ---------------------------------------------------------------- guidance text
for before, after in [
    ('<small>Verify a public record first. Then check one card and its private file.</small>',
     '<small>Verify a public record first. Then check one card’s words.</small>'),
    ('<p>Open each share card to save its private check file.</p>', '<p>Open each share card to save or print its words.</p>'),
    ('Each holder keeps only their own words, route label and private check file. Never send them to a reviewer. '
     'The file lets the holder check the words. Recovery only needs the pair of word cards.',
     'Each holder keeps only their own words and route label. Never send them to a reviewer. '
     'The words alone check the card against the public proof. Recovery only needs the pair of word cards.'),
    ('<td>24 words + private check file for verification</td>', '<td>24 words</td>'),
    ('<td>12 words + private check file for verification</td>', '<td>12 words</td>'),
    ('<p><b>Private file.</b> Each holder gets a format identifier, a hash of the public record, their role and one or two secret opening values. '
     'The file contains no words, passphrase or other holder’s opening. Losing it prevents this check. With both word cards, XOR recovery still works.</p>',
     '<p><b>Holder check.</b> Each share’s commitment opening is derived from the whole share, the enrollment ID, route and role, '
     'so the words alone repeat the check. The public proof then lets anyone test a guess for a whole share, '
     'which costs the share’s full entropy. Proofs from 7.6 used random openings kept in a private check file, and they still verify.</p>'),
    ('Replacing a demo removes its routes and private check files from this session.', 'Replacing a demo removes its routes and proofs from this session.'),
    ('Each holder should see only their own share and private check file.', 'Each holder should see only their own share.'),
    ('<p>Card A + private file A</p>', '<p>Card A</p>'),
    ('<p>Card B + private file B</p>', '<p>Card B</p>'),
    ('Open one card at a time to save its words, print it or download its private check file.', 'Open one card at a time to save its words or print it.'),
    ("all routes and private check files from this tab.", "all routes and proofs from this tab."),
    ("Each holder gets a separate private file for checking their words.", "Each holder can then check their words against it."),
    ("  line(42,103,11,share?'Keep your private check file separately from the public proof.':",
     "  line(42,103,11,share?'Check these words against the public proof in HatXOR Verify.':"),
    ("Keep the words and private files away from public reviewers.", "Keep the words away from public reviewers."),
    ("After the proof passes, you can save each card and its matching check file.", "After the proof passes, you can save each card."),
    ("return 'Check the role, words and private file against the same record.';", "return 'Check the role and words against the same record.';"),
    ("'Private holder check · Verify the public record first. Then enter one card and its matching private check file.'",
     "'Private holder check · Verify the public record first. Then enter one card’s words.'"),
]:
    patch(before, after)

# ---------------------------------------------------------------- Classic lab paper links
lab('Paper I · Research draft v3.6.2 &nbsp;', 'Paper I · Research draft v3.7 &nbsp;')
lab('<p>Paper I v3.6.2 is published in the project repository under CC BY 4.0. Read the PDF, open the TeX source or upload the ZIP to Overleaf.</p>',
    '<p>Paper I v3.7 is published in the project repository under CC BY 4.0. Read the PDF, open the TeX source or upload the ZIP to Overleaf.</p>')
lab('blob/main/paper/vxs_paper_draft_v3_6_2.pdf', 'blob/main/paper/vxs_paper_draft_v3_7.pdf')
lab('blob/main/paper/vxs_paper_draft_v3_6_2.tex', 'blob/main/paper/vxs_paper_draft_v3_7.tex')
lab('blob/main/paper/vxs_overleaf_v3_6_2.zip', 'blob/main/paper/vxs_overleaf_v3_7.zip')

(root/'editions/hatxor_v7_7.html').write_text(s)

# ---------------------------------------------------------------- standalone verifier
base = s


def section(start, end):
    i = base.index(start)
    return base[i:base.index(end, i)]


v75 = (root/'app'/'v7_5')
qr = ('/* qrcode 1.5.3 and dijkstrajs 1.0.3\n' + (v75/'QR-LICENSE.txt').read_text() + '\n*/\n'
      + (v75/'qr-core.js').read_text() + '\n' + (v75/'transfer.js').read_text())
library = ''.join([
    section('const P  = 0x', 'const RR='),
    section('const M64 = (1n << 64n) - 1n;', 'function hmac512('),
    section('const tagCache =', 'const CHARSET ='),
    section('function be32(', 'function p2pkhOf('),
    section('const TE = new TextEncoder', 'function encode(v,width=256)'),
    section('function parseWords(', 'async function bpProve('),
    section('async function bpVerify(', '// Mnemonic entropy has no scalar').replace('{bpProve,bpVerify}', '{bpVerify}'),
    section('function limbs(v,width', 'const openings=count'),
    section('const profiles={128:', 'async function issue('),
    section('function checkHolder(rec,', 'function recover(a,b)'),
    section('const exampleFile=', 'const classicSource='), qr, (v75/'reader.js').read_text()])
for prohibited in ('bpProve', 'getRandomValues', 'function issue(', 'function recover(', 'function wallet(', 'function enroll('):
    if prohibited in library:
        raise ValueError(prohibited)
v = (v75/'verify.html').read_text()
for before, after in [
    ('<title>HatXOR Verify · 7.5</title>', '<title>HatXOR Verify · 7.7</title>'),
    ('<header><b>HatXOR <small>Verify · 7.5</small></b>', '<header><b>HatXOR <small>Verify · 7.7</small></b>'),
    ('<p>Optional and private. Each holder uses their own device. Public reviewers can stop after step 1. Never send words or a private file to the reviewer.</p>',
     '<p>Optional and private. Each holder uses their own device. Public reviewers can stop after step 1. Never send words to the reviewer. '
     '7.7 proofs need only the words. Proofs from 7.6 also need the holder’s private check file.</p>'),
    ('<label>Private check JSON<input id="privateFile" type="file" accept=".json"></label>\n@@privateQR@@',
     '<div id="legacy" hidden><label>Private check JSON · 7.6 proofs only<input id="privateFile" type="file" accept=".json"></label>\n@@privateQR@@</div>'),
]:
    if v.count(before) != 1:
        raise ValueError('verifier: ' + before[:60])
    v = v.replace(before, after)
v = v.replace('@@library@@', library).replace('@@ui@@', read('verify.js'))
for role in ('public', 'private'):
    fragment = f'''<details><summary>Import {role} QR parts</summary>
<p>Select exported PNGs together or one at a time. For photos, use a supported browser or paste text from a trusted offline scanner. Avoid cloud services.</p>
<label>QR images<input id="{role}Images" type="file" multiple accept="image/png,image/jpeg"></label>
<label>Scanned text · one part per line<textarea id="{role}Text" maxlength="6000" autocomplete="off" spellcheck="false" autocapitalize="none"></textarea></label>
<button id="{role}Add">Add parts</button> <button id="{role}Reset">Clear transfer</button></details>'''
    v = v.replace('@@' + role + 'QR@@', fragment)
(root/'hatxor_verify_v7_7.html').write_text(v)
print('hatxor_v7_7.html', sha256(s.encode()).hexdigest())
print('hatxor_verify_v7_7.html', sha256(v.encode()).hexdigest())
