"""Build the offline v7.1.2 edition. Preserve previous HTML and wire profiles."""
import json
import hashlib
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
(root/'editions').mkdir(exist_ok=True)

def read(name):
    return (here/name).read_text(encoding='utf8')

def one(s, old, new):
    if s.count(old) != 1:
        raise ValueError('Unexpected integration point '+old[:80])
    return s.replace(old, new)

def section(s, start, end, new):
    i = s.index(start)
    return one(s, s[i:s.index(end,i+len(start))], new)

def rng(s):
    s = s.replace('crypto.getRandomValues(', 'secureFill(').replace('secureFill()', 'crypto.getRandomValues()')
    return section(s,'function randomKey()', '\n}', read('secure.js').rstrip()[:-1].rstrip())

def classic(c):
    c = rng(c)
    c = one(c, "window.addEventListener('resize', () => { if (VIEW === 'tri') resize(); });",
        "window.addEventListener('resize', () => { if (VIEW === 'tri') {resize();if(inited&&n<=8)render(false)} });")
    c = one(c,'if (!keep) { setKey(K, { role: roleOf(K) }); fit(); }','if (!keep) { setKey(K, { role: roleOf(K) }); fit(); if(n<=8)render(false); }')
    c = section(c,'function randInt(m)', '/* plain double', 'function randInt(m){return Number(secureBelow(BigInt(m)))}\n')
    c = section(c,'    const bytes = new Uint8Array(40); secureFill(bytes);','updateList();','    page = secureBelow(pages); ')
    c = section(c,'    const r = new Uint8Array(2); secureFill(r);','if (Kp >= P)', '    P = 1 + randInt(7); Kp = 1 + randInt(6); ')
    c = one(c,'let x; do { x = SH.X0 ^ (1n << BigInt(randInt(256))); } while (!validKey(x));', '''let x;
    for(let i=0;i<64;i++){ x=SH.X0^(1n<<BigInt(randInt(256))); if(validKey(x))break; }
    if(!validKey(x))randomFailure();''')
    c = one(c,'do { Pc = randomKey(); Kc = shareFor(Pc, SH.X0, SH.mode); } while (!validKey(Kc));',
        '''for(let i=0;i<64;i++){ Pc=randomKey(); Kc=shareFor(Pc,SH.X0,SH.mode); if(validKey(Kc))break; }
  if(!validKey(Kc))randomFailure();''')
    c = c.replace("msg.textContent = 'Could not draw a share, which should never happen.'; return;", "randomFailure();")
    c = one(c,'<div class="warn" id="keymsg">','<div id="origin712" style="font-size:12px;line-height:1.4">Fresh demo scalar · never fund</div><div class="warn" id="keymsg">')
    c = one(c,'  sharesOnKeyChange(K);',"""  $('origin712').textContent=opts.freshDemo?'Fresh demo scalar · full valid range · never fund':'Mapped or edited number · not a fresh key · never fund';
  sharesOnKeyChange(K);""")
    c = c.replace('setKey(randomKey());','setKey(randomKey(),{freshDemo:true});').replace('setKey(randomKey(),{centre:true});','setKey(randomKey(),{centre:true,freshDemo:true});')
    c = one(c,'go(kind,v,width,pair,traces){','go(kind,v,width,pair,traces,freshDemo){')
    c = one(c,'setKey(v,{centre:true});','setKey(v,{centre:true,freshDemo});')
    c = one(c,'<button id="t_rand">Random</button>','''<button id="t_rand">Random bits</button>
    </div><div class="row" style="margin-top:6px">
      <button id="t_full">Random 256-bit</button><small>Map numbers only · no keys generated here</small>''')
    c = one(c,"$('t_n').value = n;","$('t_n').value = n; $('t_rand').textContent='Random '+n+'-bit'; $('t_full').hidden=n===256;")
    c = section(c,'  function randomN()', '  function traceInput()', '''  function drawTrace(width){
    const value=secureBelow(1n<<BigInt(width));
    if(n!==width)setN(width,true);
    $('t_keymsg').textContent='Sampled '+width+' random bits. The current split is unchanged.';
    setKey(value,{fly:width>8});
    if(width<=8){fit();render(false)}
  }
''')
    c = one(c,"$('t_rand').addEventListener('click', () => { $('t_keymsg').textContent = ''; setKey(randomN()); fit(); });",
        "$('t_rand').onclick=()=>drawTrace(n); $('t_full').onclick=()=>drawTrace(256);")
    c = section(c,'<table><caption>Original v4 measurements','<p>Payload sizes','''<table><caption>Paper I · binary payload</caption><thead><tr><th>System</th><th>Bytes</th></tr></thead>
        <tbody><tr><th>Sigma</th><td>123,744</td></tr><tr><th>Bulletproofs</th><td>1,149</td></tr></tbody></table>
        ''')
    c = section(c,'   1,025 parts (AND-composition','const ZK_BITS',"""   1,026 components including the terminal proof of scalar knowledge.
   The ideal-model analysis and its limits appear in Paper I. */
""")
    c = one(c,'Bünz et al. 2018, §5.3','Bünz et al., §§5.1–5.2')
    c = one(c,'so the shares in the proof are the shares they hold. Each holder must keep r with their share.',
        'which checks residues modulo n. Keep each opening private. Rehearse recovery to check the exact stored bytes against the intended public key.')
    c = one(c,'After proving route 1, simulate a transcription error in X. Watch which check changes.',
        'The local check compares values modulo the group order. Rehearse recovery to check the actual pair against an independent public key. Try a transcription error in X.')
    c = section(c,'<tr><td>Soundness</td>',"</table>","""<tr><td>Security model</td><td class="c">Classical assumptions. Paper I gives an ideal-model argument for Sigma. Joint extraction for the compressed proof needs further review.</td></tr>
      <tr><td>Setup</td><td class="q">The generators use try-and-increment. We assume their discrete-log relations are unknown.</td></tr>
      <tr><td>Payload</td><td class="c">Bulletproofs uses 1,149 bytes and Sigma uses 123,744 bytes before the statement and JSON framing.</td></tr>""".replace(chr(10),''))
    return c.replace(' The timings are historical.','').replace('v3_1.', 'v3_2.').replace('v3.1','v3.2')

def guided(s):
    s = one(s,'Practice with a published address','Start guided tour · published BIP84 example')
    s = one(s,'<section id="tourSplit">','''<section id="tourMixStep">
<p id="mixHint">Use two fresh splits of a fixed public example. Mix the routes, then check what the words recover. This practice never changes your session.</p>
<button class="wide primary" id="tourMix">Try a mismatched pair</button>
<div id="mixAddresses" hidden><b>Original · route 1</b><code id="mixOriginal"></code><b>Mixed · A1 ⊕ B2</b><code id="mixResult"></code></div>
<button class="wide primary" id="tourContinue" hidden>Check a matching pair on the BIP84 example</button>
</section>
<section id="tourSplit" hidden>''')
    s = one(s,"  const mismatch=lesson.values[6]===false;", """  if(lesson.step===-1){
    $('tourTitle').textContent='Can two valid cards recover the wrong wallet?';
    $('tourInfo').textContent='Each checksum checks one card. Which cards belong together?';
    return;
  }
  if(lesson.step===3&&lesson.expected&&lesson.values[6]===null){
    $('tourTitle').textContent=$('tourPass').value?'Passphrase changed':'Published address loaded';
    $('tourInfo').textContent='The reference is loaded. Compare again to check this passphrase. The published wallet uses an empty passphrase.';
    return;
  }
  const mismatch=lesson.values[6]===false;""")
    s = one(s,"'Step '+(index+1)+' of 4'", """'Step '+(index+2)+' of 5';
  $('tourMixStep').hidden=index!==-1;
  $('tourMeter').hidden=$('tourScore').hidden=index===-1""")
    s = one(s,'  tourStage(0);',"""  $('mixAddresses').hidden=$('tourContinue').hidden=true;
  $('mixHint').hidden=$('tourMix').hidden=false;
  $('mixResult').textContent=$('mixOriginal').textContent='';
  tourStage(-1);""")
    s = one(s,"$('tourLoad').hidden=true;$('tourCompare').disabled=false;","$('tourLoad').hidden=true;$('tourCompare').disabled=false;tourPaint();")
    return one(s,"$('tourIssue').onclick=",read('mismatch.js')+"$('tourIssue').onclick=")

def render():
    source = (root/'editions/xor_key_share_map_v7_1_1.html').read_bytes()
    if hashlib.sha256(source).hexdigest()!='d3058730477f9074e921302a066c401351f6b11b5a5ec827890781e8b13d792e':
        raise ValueError('Rebuild v7.1.1 before updating')
    s = source.decode()
    i = s.index('const classicSource=')+len('const classicSource=')
    c,n = json.JSONDecoder().raw_decode(s[i:])
    s = s[:i]+'@@FRAME@@'+s[i+n:]
    s = guided(rng(s)).replace('v7.1.1','v7.1.2')
    s = one(s,'<p>For details see BIP39',read('review.html')+'<p>For details see BIP39')
    s = one(s,'function reset(freshSession){','function reset(freshSession){\n  const first=freshSession?split(freshSession).n:0;')
    s = one(s,'if(session)current=split(session).n;', 'current=first;')
    s = one(s,"source:'Example'","source:'Fixed public bytes · 00–0F'")
    s = one(s,'function displayMap(kind){',"""function displayMap(kind){
  if(kind==='key'&&pointState.source==='Fixed public bytes · 00–0F'){
    pointState={v:randomKey(),width:256,source:'Fresh demo scalar'};
  }else if(kind==='tri'&&pointState.source==='Fixed public bytes · 00–0F'){
    pointState={v:5n,width:8,source:'8-bit example'};
  }""")
    s = one(s,'child.go(kind,v,width,pair,pointState.traces)',"child.go(kind,v,width,pair,pointState.traces,pointState.source==='Fresh demo scalar')")
    s = one(s,"document.body.classList.toggle('wideMaps',v);","document.body.classList.toggle('wideMaps',v);height();")
    s = section(s,'function height(){', "window.addEventListener('resize',height);", """function height(){
  if($('frameBox').hidden||view!=='explore')return;
  const top=$('frameBox').getBoundingClientRect().top+window.scrollY;
  document.documentElement.style.setProperty('--space',Math.ceil(top)+'px');
}
""")
    s = one(s,"$('mapsFull').hidden=native;","$('mapsFull').style.visibility=native?'hidden':'visible';")
    s = one(s,'.canvasMaps .ribbon,.canvasMaps footer','.canvasMaps footer')
    s = one(s,'.canvasMaps .atlasTop{margin:0;padding:7px 2.5%;background:#f4f7f4}','')
    s = one(s,'</style>',read('layout.css')+'</style>')
    c = classic(c)
    for doc in (c,s):
        if 'Math.random' in doc or doc.count('getRandomValues(bytes)')!=1 or 'return 1n;' in doc:
            raise ValueError('Review random sources')
    return one(s,'@@FRAME@@',json.dumps(c,ensure_ascii=False).replace('<',r'\u003c'))

if __name__=='__main__':
    (root/'editions/xor_key_share_map_v7_1_2.html').write_text(render(),encoding='utf8')
