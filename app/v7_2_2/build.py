"""Build the session and startup checks release from frozen HatXOR 7.2.1."""
import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
(root/'editions').mkdir(exist_ok=True)

def read(name):
    return (here/name).read_text()

def one(text, old, new):
    if text.count(old)!=1:
        raise ValueError('Integration point changed: '+old[:90])
    return text.replace(old,new)

def block(text, start, end, replacement):
    i=text.index(start)
    return one(text,text[i:text.index(end,i+len(start))],replacement)

def classic(c):
    c=one(c,'<div id="shares">','''<div id="shares"><section id="pairPanel">
    <strong id="pairTitle"></strong><p id="pairOriginal"></p>
    <p>Keep this pair or make another pair for the same original. Every route stays available under Split.</p>
    <div class="row"><button id="pairBack">Back to Split</button><button id="pairAdd">Add XOR route for E</button></div>
    <p>Bitcoin key splits use a separate scalar P. Open the key map to explore a number as a scalar. This does not derive a wallet from your words.</p>
    </section>''')
    c=one(c,'</style>','''#pairPanel,body.v-tri.pairMode #shares>:not(#pairPanel){display:none!important}
body.v-tri.pairMode #shares>#pairPanel{display:block!important;font:14px/1.45 system-ui;color:var(--ink);padding:12px;border:1px solid var(--edge);border-radius:12px}
#pairPanel p{margin:10px 0}#pairPanel #pairOriginal{font:13px ui-monospace,monospace;color:#ffb048;overflow-wrap:anywhere}
#pairPanel .row{flex-wrap:wrap}#pairPanel button{flex:auto;white-space:normal;padding:9px 6px}#pairBack{border-color:var(--accent)}
</style>''')
    c=block(c,'  function preview(){','  function readForSplit(){',read('pair.js'))
    c=one(c,'    readForSplit,','    readForSplit,resume,')
    c=one(c,"  if(VIEW!=='tri')return splitKey();","  if(VIEW!=='tri')return splitKey();\n  if(TRI.resume())return;")
    c=one(c,'    if(n!==width)setN(width,true);\n    $(\'t_keymsg\').textContent=\'\';\n    setKey(value,{fly:true,role:roleOf(value)});',
          """    if(linkedPair()){flyKey();return true}
    if(n!==width)setN(width,true);
    $('t_keymsg').textContent='';
    setKey(value,{fly:true,role:roleOf(value)});""")
    c=one(c,"          multi=true;$('t_multi').checked=true;","          multi=true;$('t_multi').checked=true;preview();")
    c=one(c,"    attach(api){owner=api},","""    attach(api){owner=api},
    pairInfo:(values,width)=>owner?.pairInfo(values,width),
    returnPair:(values,width,add)=>owner?.returnPair(values,width,add),""")
    c=one(c,'        flyTo(mark.col,mark.row);\n      }else if(width<=8)fit();', """        flyTo(mark.col,mark.row);
        if(traces){cancelAnimationFrame(anim);cam.s=readableScale();render(false)}
      }else if(width<=8)fit();""")
    c=one(c,'resize();if(inited&&n<=8)render(false)','resize();if(inited&&(n<=8||trace7))render(false)')
    return c

def outer(s):
    for marker in ('<title>HatXOR · v7.2.1 ·','HatXOR <small>v7.2.1</small>'):
        s=one(s,marker,marker.replace('v7.2.1','v7.2.2'))
    s=one(s,'</style>',read('safety.css')+'</style>')
    s=one(s,'</i>Safety</button>','</i>Safety <span id="safetyMark" aria-hidden="true">…</span></button>')
    s=one(s,'<div id="safetyPanel" hidden>','<div id="safetyPanel" hidden>'+read('safety.html'))
    s=one(s,"popup('safety','What stays private?')","popup('safety','Safety and startup checks')")
    s=one(s,"'card','clear','safety','new','map'","'card','clear','safety','new','map','replace'")
    s=block(s,'<div id="mapPanel"','<div id="clearPanel"',"""<div id="replacePanel" hidden><p id="replaceText"></p>
<div class="row"><button class="primary" id="keepDemo">Keep current demo</button><button id="acceptDemo">Replace demo and erase previous data</button></div></div>
<div id="mapPanel" hidden><p id="mapReplaceNote"></p><div class="row"><button class="primary" id="cancelMap">Cancel</button><button id="confirmMap">Replace demo and split</button></div></div>
""")
    s=block(s,"$('random').onclick=()=>reset","$('xorInfo').onclick=",read('session.js')+'\n')
    s=block(s,"$('splitPoint').onclick=()=>popup","function pickWidth", '')
    s=one(s,"  $('pointSource').textContent=pointState.source;", """  $('pointSource').textContent=pointState.source;
  $('splitPoint').textContent=currentPoint()?'Back to mnemonic split':'Use this value for a new demo';""")
    s=one(s,'child.attach({navigate,notify(k)',"""child.attach({navigate,
          pairInfo(values,width){
            const pair=routeFor(values,width);
            return pair&&{number:pair.n,full:session.routes.length>=8};
          },
          returnPair(values,width,add){if(frame===f)resumePair(values,width,add)},
          notify(k)""")
    s=one(s,"window.addEventListener('pagehide',()=>{","""window.addEventListener('pagehide',event=>{
  if(event.persisted){hidePreview();hideBits();return}""")
    s=one(s,"  if(view==='recover'&&id!=='recover')clearRehearsal();",
          "  // Leaving Recover keeps the rehearsal in this tab until its inputs or route change.")
    s=one(s,"$('manual').onclick=()=>setManual(true);", "$('manual').onclick=()=>{if(!manual)setManual(true)};")
    s=one(s,"$('auto').onclick=()=>setManual(false);", "$('auto').onclick=()=>{if(manual)setManual(false)};")
    s=one(s,"try{reset(enroll(undefined,128));page('explore')}", """try{
  if(coreChecksOK){reset(enroll(undefined,128));page('explore')}
  else{
    reset(null);
    for(const b of all('button'))if(!['safety','close'].includes(b.id))b.disabled=true;
    $('safety').click();
  }
}""")
    s=one(s,'mapFour(5);loss();',read('startup.js')+'\nmapFour(5);loss();')
    return s

def render():
    raw=(root/'editions/hatxor_v7_2_1.html').read_bytes()
    if hashlib.sha256(raw).hexdigest()!='d65c97b3a741768a475419b715eff9807a6bb70cfb7cd7c25ff1055d517856da':
        raise ValueError('Expected frozen HatXOR 7.2.1')
    s=raw.decode()
    i=s.index('const classicSource=')+len('const classicSource=')
    c,n=json.JSONDecoder().raw_decode(s[i:])
    return one(outer(s[:i]+'@@FRAME@@'+s[i+n:]),'@@FRAME@@',json.dumps(classic(c),ensure_ascii=False).replace('<',r'\u003c'))

if __name__=='__main__':
    (root/'editions/hatxor_v7_2_2.html').write_text(render())
