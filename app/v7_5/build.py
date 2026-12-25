"""Build both offline 7.5 documents from the pinned 7.4 distribution."""
from pathlib import Path
from hashlib import sha256
here=Path(__file__).resolve().parent
root=here.parents[1]
(root/'editions').mkdir(exist_ok=True)
def read(name):
    return (here/name).read_text()
raw=(root/'editions/hatxor_v7_4.html').read_bytes()
if sha256(raw).hexdigest()!='8e5077807f736dd56ef7d84acaa51d1c35666119878d65cd9740fc9c37730984':
    raise ValueError('Expected archived HatXOR 7.4')
base=s=raw.decode()
def patch(a,b):
    global s
    if s.count(a)!=1:
        raise ValueError('Check integration point '+a[:84])
    s=s.replace(a,b)

qr='/* qrcode 1.5.3 and dijkstrajs 1.0.3\n'+read('QR-LICENSE.txt')+'\n*/\n'+read('qr-core.js')+'\n'+read('transfer.js')
for label in ('<title>HatXOR · v7.4.0 ·','HatXOR <small>v7.4.0</small>'):
    patch(label,label.replace('7.4.0','7.5.0'))
for label in ('Paper I · Research draft v3.5', 'The ZIP and TeX source are Paper I v3.5.',
              'paper/vxs_overleaf_v3_5.zip','paper/vxs_paper_draft_v3_5.tex'):
    patch(label,label.replace('v3.5','v3.5.1').replace('v3_5','v3_5_1'))
patch('</style>', '''.kitGrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,240px),1fr));gap:14px;margin:18px 0}
.kitGrid>div,#qrView{border-radius:14px;border:1px solid var(--line);padding:17px}
.kitGrid>div:nth-child(-n+2),#kitConfirm{background:#fff5e9}
#kits,#qrView{scroll-margin-top:140px}#qrImage{display:block;width:min(100%,476px);height:auto;image-rendering:pixelated;margin:auto}
#kitNote:empty{display:none}#addressHelp{font-size:14px}
</style>''')
patch('<article id="pack">',read('kits.html')+'<article id="pack">')
patch('<button id="taskReport">','<button id="toKits" class="primary" hidden>Packages &amp; QR</button> <button id="taskReport">')
patch('function showRoute(){',"""function showRoute(){
  clearTransfer();$('kits').open=false;
  $('kits').hidden=!active()?.proof;""")
patch("  view=id;", """  clearTransfer();
  $('toKits').hidden=!active()?.proof||active().proof!==raw||roleView==='audit';
  view=id;""")
patch("  invalidate();raw='';","  $('toKits').hidden=true;invalidate();raw='';")
patch('  verified=rec;',"""  verified=rec;
  $('toKits').hidden=raw!==active()?.proof||roleView==='audit';""")
patch('startupChecks();\n\nmapFour(5);',qr+'\n'+read('packages.js')+"""
$('toKits').onclick=()=>{page('split');$('kits').open=true;$('kits').scrollIntoView({block:'start'})};
startupChecks();

mapFour(5);""")
# Only change mnemonic wallet defaults. Keep the Classic lab and explicit testnet option intact.
patch('<option value="tb">Testnet</option><option value="bc">Mainnet · demo only</option>',
      '<option value="bc">Mainnet · demo only</option><option value="tb">Testnet</option>')
patch("$('net').value='tb';pathDefault();","$('net').value='bc';pathDefault();")
patch("$('net').value=t.fresh?'tb':'bc';","$('net').value='bc';")
for old in ('First receiving address · testnet','Independent testnet address','a separate testnet address',"network:'testnet'"):
    patch(old,old.replace('testnet','mainnet'))
patch("for example m/84'/1'/0'/0/0.","for example m/84'/0'/0'/0/0.")
patch("t.fresh?['','tb','84',wizardPath]","t.fresh?['','bc','84',wizardPath]")
patch('const wizardPath="m/84\'/1\'/0\'/0/0";','const wizardPath=tutorialPath;')
patch("<p>BIP84 · m/84'/1'/0'/0/0 · empty passphrase</p>","<p>BIP84 · m/84'/0'/0'/0/0 · empty passphrase · never fund</p>")
patch('Contains the test address','Contains the mainnet demo address')
patch('optional · independent check','optional · check the source')
patch("Use a demo address saved independently for this network, type, path and passphrase. Leave blank to skip. Copying the recovered address back here would only compare it with itself.",'')
patch("function reset(freshSession){", """let localAddress=false;
function addressHelp(){
  $('addressHelp').textContent=localAddress?'Autofilled from the original demo. This is a local comparison only. Replace it with a separately saved address to check your wallet reference.':
    'The original demo address fills an empty field after recovery when available. Enter a separate reference to override it. Never fund these addresses.';
}
function forgetLocal(){
  if(localAddress)$('expectedAddress').value='';
  localAddress=false;addressHelp();
}
function reset(freshSession){
  forgetLocal();""")
patch("  if(manual!==v)retireRehearsal();","  if(manual!==v){forgetLocal();retireRehearsal()}")
patch("  if(e.id==='net'||e.id==='type')pathDefault();","""  if(e.id==='expectedAddress'){localAddress=false;addressHelp()}
  if(['net','type','path','pass','localCompare'].includes(e.id))forgetLocal();
  if(e.id==='net'||e.id==='type')pathDefault();""")
patch("    const wanted=$('expectedAddress').value.trim();","    let wanted=$('expectedAddress').value.trim();")
patch("    item('Word checks',", """    if(!walletError&&reference&&!wanted){
      $('expectedAddress').value=wanted=reference;
      localAddress=true;addressExample=false;addressHelp();showPublishedOption();
    }
    item('Word checks',""")
patch("item('Expected address',!wanted?", "item(localAddress?'Expected address · original demo':'Expected address',!wanted?")
patch("stamp('address',addressExample?", "stamp('address',localAddress?'Session reference':addressExample?")
patch("    if(evidence.address===true){","""    if(evidence.address===true&&sources.address==='Session reference'){
      title='Original demo matched';
      reason='The expected address came from this session. Compare an independently recorded address to check the intended wallet.';
    }else if(evidence.address===true){""")
patch("  if(!evidence.address)return 'Compare", "  if(!evidence.address||sources.address==='Session reference')return 'Compare")
patch("  let msg=error?'The address", "  let msg=localAddress&&!error?'Local comparison with the original demo only. No separate reference was supplied.':error?'The address")
patch("if(!withReference){t.address=got;", "if(!withReference){t.address=originalAddress;")
patch("$('pass').value=pass;$('expectedAddress').value=ref;", """$('pass').value=pass;$('expectedAddress').value=ref||t.address||'';
  localAddress=!ref&&!!t.address;addressHelp();""")
(root/'editions/hatxor_v7_5.html').write_text(s)

# Package only the public verification and single-card opening code.
def section(start,end):
    i=base.index(start)
    return base[i:base.index(end,i)]
library=''.join([
    section('const P  = 0x','const RR='),
    section('const tagCache =','const CHARSET ='),
    section('function be32(','function p2pkhOf('),
    section('const TE = new TextEncoder','function encode(v,width=256)'),
    section('function parseWords(','async function bpProve('),
    section('async function bpVerify(','// Mnemonic entropy has no scalar').replace('{bpProve,bpVerify}','{bpVerify}'),
    section('function limbs(v,width','const openings=count'),
    section('const profiles={128:', 'async function issue('),
    section('function checkHolder(rec,','function recover(a,b)'),
    section('const exampleFile=', 'const classicSource='),qr,read('reader.js')])
for prohibited in ('bpProve','getRandomValues','function issue(','function recover(','function wallet(','function enroll('):
    if prohibited in library:raise ValueError(prohibited)
v=read('verify.html').replace('@@library@@',library).replace('@@ui@@',read('verify.js'))
for role in ('public','private'):
    fragment=f'''<details><summary>Import {role} QR parts</summary>
<p>Select exported PNGs together or one at a time. For photos, use a supported browser or paste text from a trusted offline scanner. Avoid cloud services.</p>
<label>QR images<input id="{role}Images" type="file" multiple accept="image/png,image/jpeg"></label>
<label>Scanned text · one part per line<textarea id="{role}Text" maxlength="6000" autocomplete="off" spellcheck="false" autocapitalize="none"></textarea></label>
<button id="{role}Add">Add parts</button> <button id="{role}Reset">Clear transfer</button></details>'''
    v=v.replace('@@'+role+'QR@@',fragment)
(root/'editions/hatxor_verify_v7_5.html').write_text(v)
