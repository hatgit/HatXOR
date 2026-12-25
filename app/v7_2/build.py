"""Build the offline wizard release from the frozen v7.1.2 distribution."""
import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
(root/'editions').mkdir(exist_ok=True)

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
    c=one(c,'<textarea id="t_key" rows="2" placeholder="Demo words only · hex, decimal, binary"></textarea>',
        '''<textarea id="t_key" autocomplete="off" autocorrect="off" autocapitalize="none" spellcheck="false" rows="2" placeholder="Paste a disposable P · hex, decimal or binary"></textarea>
    <div class="sub">Demo numbers only. Never paste a live key. Auto reads 64 hex digits as hex. Use 0b for binary.</div>''')
    c=one(c,'<small>Map numbers only · no keys generated here</small>','''<button id="t_split" style="color:#c792ea;border-color:#c792ea">Split P with XOR</button>
    </div><div class="sub" id="traceHint" role="status">''')
    c=one(c,'<div id="shares">','<div id="shares"><div id="traceTarget" class="sub" style="margin:4px 0 8px" role="status"></div>')
    c=one(c,'</style>','body:not(.v-tri) #traceTarget{display:none} #traceTarget,#traceHint{overflow-wrap:anywhere}</style>')
    c=one(c,'pushTriSplit();\n  renderShares(); schedule();\n}', 'pushTriSplit();\n  renderShares(); schedule();\n  return true;\n}')
    c=section(c,"document.querySelectorAll('.smode').forEach(b => b.onclick", "$('sclear').onclick",read('split.js'))
    c=section(c,'  function parseKey(str, how)', '  function setKey(v, { fly', '')
    c=section(c,'  function traceInput()', '  function updateKeyInfo()',read('trace.js'))
    c=one(c,'    updateKeyInfo(); updateList();\n    if (fly', '    preview();updateKeyInfo(); updateList();\n    if (fly')
    c=one(c,'function showSplit(P, Ks, Xs, role) {','function showSplit(P, Ks, Xs, role, immediate=false) {')
    c=one(c,'    flyTo(mark.col, mark.row);\n  }\n  function ensureInitQuiet()', '''    flyTo(mark.col, mark.row);
    if(immediate){cancelAnimationFrame(anim);cam.s=readableScale();render(false)}
  }
  function ensureInitQuiet()''')
    c=one(c,'    get mnemonic(){','    readForSplit,\n    get mnemonic(){')
    c=section(c,"  $('t_tokey').addEventListener('click'",'  // ---------- precise zoom tools',"""  $('t_tokey').onclick=()=>{
    const p=readForSplit();
    if(p===null)return;
    if(p!==K&&!traceInput())return;
    window.v7map.toKey();
  };
""")
    return c

def cards(s):
    s=one(s,"$('popup').onclose=resetWords;","$('popup').onclose=()=>{if(!$('popup').open){endPrint();resetWords()}};")
    s=one(s,'<button id="print">','<button id="savePDF">Save PDF</button><button id="saveWords">Save words (.txt)</button><button id="print">')
    s=one(s,'Print demo card','Print')
    s=one(s,'function showCard(role){','function showCard(role,source=session,route=active()){')
    s=section(s,'  const r=active();\n  card={role,width:',"  $('cardNote').textContent=share?", """  const r=route;
  card={role,width:recovered?restored.width:source.width,value:recovered?restored.E:orig?source.E:r[role],
        set:recovered?'':source.id.slice(0,10),route:share?r.n:null,published:!recovered&&source.E===0n,
        receipt:share&&r?.proof?privateFile(r,role):null};
  $('cardTag').textContent=recovered?'Rehearsal result':'Set '+card.set+(share?' · Route '+r.n:'');
""")
    s=one(s,"'Printouts and printer queues can retain secrets.';","""'PDFs, text files and print queues retain unencrypted copies. Store each share separately.';
  if(card.published)$('cardNote').textContent+=' Public example. Both shares are identical.';
  $('savePDF').textContent='Save '+cardName(card)+' PDF';""")
    return section(s,"$('print').onclick=()=>window.print();",'// Keep one operation active.',read('cards.js'))

def wizard(s):
    s=one(s,'aria-label="Exit tour">Exit tour','aria-label="Close wizard">Close')
    s=one(s,'Try the tour','Open wizard')
    s=one(s,'Start guided tour · published BIP84 example','Practice with the published BIP84 example')
    s=one(s,'Creating the practice proof','Creating the split proof')
    s=one(s,'aria-label="Guided tour"','aria-label="Split wizard and guided tour"')
    s=one(s,'</svg>Tour</button>','</svg>Wizard</button>')
    s=one(s,'<strong>Guided tour</strong><span>Separate practice session</span>','<strong>Split wizard</strong><span>Disposable examples only</span>')
    s=one(s,'<div id="tourStage">','''<section id="wizardChoice">
<label for="wizardWidth">Fresh demo · original and share length</label>
<select id="wizardWidth"><option value="128">12 words · 128 bits</option><option value="256">24 words · 256 bits</option></select>
<button id="wizardCreate" class="primary wide">Start a fresh split</button>
<p>Save separate cards and a public proof. This lab is for research only. Never fund its wallets.</p></section>
<div id="tourStage">''')
    s=one(s,'<p id="mixHint">','<h3 id="practiceTitle">Practice with public examples</h3><p id="mixHint">')
    s=one(s,'<p>This uses <b>Split → Verifiable XOR</b> with the public BIP84 mnemonic with zero entropy. Its two cards are identical because A ⊕ A = 0. Never fund this example.</p>','<p id="wizardStepIntro"></p>')
    s=one(s,'<section id="tourAddress" hidden>',"""<section id="wizardResult" hidden>
<div class="tourFact"><b>First receiving address · testnet</b>
<p>BIP84 · m/84'/1'/0'/0/0 · empty passphrase</p>
<code id="wizardAddress"></code>
<button id="saveRehearsal" class="wide">Save rehearsal details</button>
<p>Contains the test address, settings and record references. Keep private. This local result is not an independent reference.</p></div>
<label for="wizardExpected">Independent testnet address · optional</label>
<input id="wizardExpected" autocomplete="off" spellcheck="false" maxlength="100" placeholder="Use a separate reference">
<button class="wide" id="wizardCompare" disabled>Compare address</button>
</section><section id="tourAddress" hidden>""")
    s=one(s,'<div class="between tourFoot">',read('files.html')+'<div class="between tourFoot">')
    s=one(s,'Your demo and results stay unchanged.','Your current session stays unchanged until you choose to replace it.')
    s=one(s,'const first=freshSession?split(freshSession).n:0;','const first=freshSession?(freshSession.routes[0]||split(freshSession)).n:0;')
    s=one(s,'function tourPaint(){','function tourPaintBase(){')
    s=one(s,'function tourStage(index){',"""function tourPaint(){tourPaintBase();paintWizard()}
function tourStage(index){""")
    s=one(s,'lesson={step:0,values:Array(7).fill(null),expected:\'\'};',"""lesson={step:0,values:Array(7).fill(null),expected:''};
  clearWizard();""")
    s=one(s,'function discardLesson(){',"""function clearWizard(){
  $('wizardExpected').value='';$('wizardCompare').disabled=true;
  for(const id of ['wizardAddress','mixOriginal','mixResult','wizardSet'])$(id).textContent='';
  $('wizardFiles').hidden=$('wizardDiscard').hidden=true;
  $('practiceTitle').hidden=false;exitWizard=null;
}
function discardLesson(){
  clearWizard();""")
    s=one(s,"$('mixHint').hidden=$('tourMix').hidden=true;","$('wizardChoice').hidden=$('practiceTitle').hidden=$('mixHint').hidden=$('tourMix').hidden=true;")
    s=one(s,"const s=enroll(0n,128,'zero'),r=split(s);","const s=t.fresh?enroll(undefined,t.fresh):enroll(0n,128,'zero'),r=split(s);")
    s=one(s,'words(r[role],128),privateFile(r,role)','words(r[role],r.width),privateFile(r,role)')
    s=one(s,'recover(words(pair.A,128),words(pair.B,128))','recover(words(pair.A,pair.width),words(pair.B,pair.width))')
    s=one(s,'const options=[withReference?', "const options=t.fresh?['','tb','84',wizardPath]:[withReference?")
    s=one(s,'wallet(words(t.s.E,128),...options)','wallet(words(t.s.E,t.s.width),...options)')
    s=one(s,'if(!withReference){tourStage(3);return}', 'if(!withReference){t.address=got;tourStage(3);return}')
    return one(s,'mapFour(5);loss();',read('wizard.js')+'\nmapFour(5);loss();')

def render():
    raw=(root/'editions/xor_key_share_map_v7_1_2.html').read_bytes()
    if hashlib.sha256(raw).hexdigest()!='21ebe8104d51e80e8bcc0186ed57ec695fd2565c91c48a12815f55fe110dc2b7':
        raise ValueError('Expected frozen 7.1.2 source')
    s=raw.decode()
    i=s.index('const classicSource=')+len('const classicSource=')
    c,n=json.JSONDecoder().raw_decode(s[i:])
    s=s[:i]+'@@FRAME@@'+s[i+n:]
    s=wizard(cards(s)).replace('v7.1.2','v7.2.0')
    s=one(s,'</style>',read('wizard.css')+'</style>')
    return one(s,'@@FRAME@@',json.dumps(classic(c),ensure_ascii=False).replace('<',r'\u003c'))

if __name__=='__main__':
    (root/'editions/xor_key_share_map_v7_2.html').write_text(render(),encoding='utf8')
