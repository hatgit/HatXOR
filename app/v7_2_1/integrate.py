"""Map-split cards, proof and private check files for the Classic lab.

Ported from Codex's app/v7_2/integrate.py at commit 6cadce3. That version
patched the 7.2.0 build in place. Here the same patches apply to the 7.2.1
frame, which keeps XOR Lab 7.2.0 frozen. The card PDF writer comes from
map-card-pdf.js, a copy of Codex's generalised cardPDF.
"""

def map_cards(c,read,one,section):
    # Reuse the single-card PDF writer in the self-contained map frame.
    c=one(c,"const wordCodec61=(()=>{",read('map-card-pdf.js')+"\nconst wordCodec61=(()=>{")
    c=one(c,'async function proveRoutes() {','const routeSecrets=new WeakMap();\nasync function proveRoutes() {')
    c=one(c,'    res.push({ record: proofJSON(pr.pf, pr.size),','''    const record=proofJSON(pr.pf,pr.size);
    routeSecrets.set(record,pr.sec);
    res.push({ record,''')
    c=one(c,'<button id="openVerify5" hidden>Open in Verify →</button>','''<button id="openVerify5" hidden>Open in Verify →</button>
    <button id="mapCard61" hidden>Open word card</button>''')
    c=one(c,'<div class="kicker">Three separate questions</div>',read('map-files.html')+'<div class="kicker">Three separate questions</div>')
    c=one(c,'Never paste a private key, a share or recovery words here.','Use only disposable examples. Keep both cards and private check files off the public record.')
    c=one(c,'This page does not distribute holder packages, guarantee erasure or perform threshold signing.',
        'In Verify, run the public check and save the matching files separately. There is no secure erasure or threshold signing.')
    c=one(c,'Handwriting practice &nbsp; / &nbsp; Demo only','Private map card &nbsp; / &nbsp; Demo only')
    c=one(c,'<div id="test61" hidden>', '''<div id="downloads61" hidden>
    <div class="row61"><button id="pdf61" class="main61">Save PDF</button><button id="txt61">Save words (.txt)</button>
    <button id="receipt61" hidden>Save private check file</button></div>
    <p id="saveHint61"></p>
  </div>
  <div id="test61" hidden>''')
    c=one(c,'</style>','''#desk #mapKit{padding-bottom:18px;margin-bottom:20px;border-bottom:1px solid var(--edge)}
#desk #mapKit p,#desk #mapCheck p{font-size:14px;line-height:1.45;margin:10px 0}
#desk #mapKit .actions,#paper61 #downloads61 .row61{display:flex;gap:7px;flex-wrap:wrap}
#desk #mapKit .actions button{flex:1 1 148px}
#desk #kitK{color:var(--k6)}#desk #kitX{color:var(--x6)}
#desk #mapCheck{margin:0 0 20px}
#desk #mapCheck textarea,#desk #mapCheck input{display:block;font:16px system-ui;width:100%;max-width:100%;margin:6px 0 12px}
#paper61 #saveHint61{font-size:13px}
#paper61 #downloads61[hidden],#mapCard61[hidden],#mapKit[hidden],#mapCheck[hidden]{display:none!important}
</style>''')
    c=one(c,"    workspace=name;","    if(workspace==='check'&&name!=='check')clearMapCheck();\n    workspace=name;")
    c=one(c,'  function changed(){\n    version++;','  function changed(){\n    version++;updateKit();')
    c=one(c,"    button.disabled=true;verdict('Checking the public record…');","    updateKit();button.disabled=true;verdict('Checking the public record…');")
    c=one(c,"      verdict(lines.join('\\n'),!v.ok);","      verdict(lines.join('\\n'),!v.ok);\n      if(v.ok)updateKit(pf);")
    c=one(c,"    if(event==='routes' && !building && records.length<2)return;",
          "    if(event==='routes' && !building && records.length<2){if(localMode())changed();return;}")
    c=section(c,'  // Limit the exercise to a disposable split','  const card61=',read('map-files.js')+'\n')
    c=one(c,'!!paperDemo61 && paperDemo61===SH.Q && SH.mode', 'SH.mode')
    c=one(c,"    $('paperOpen61').disabled=!ok;","    $('mapCard61').hidden=!ok;\n    $('paperOpen61').disabled=!ok;")
    c=one(c,'    if(card61.open && !ok)close61();','    if(card61.open && (!ok||cardSplit!==SH.KG))close61();')
    c=one(c,"    $('list61').replaceChildren();","    $('downloads61').hidden=true;$('saveHint61').textContent='';\n    $('list61').replaceChildren();")
    c=section(c,"  $('paperOpen61').onclick=()=>{",'  role61.onchange=', '')
    c=one(c,"      $('words61').hidden=$('conceal61').hidden=false;", """      $('words61').hidden=$('conceal61').hidden=$('downloads61').hidden=false;
      const file=receipt61();
      $('receipt61').hidden=!file;
      $('pdf61').textContent='Save '+role61.value+' PDF';
      $('saveHint61').textContent='Unencrypted files. '+(role61.value==='P'?'This is the entire key.':
        file?'Keep this check file with this holder only.':'To save the check file, verify this route and reopen its card.');""")
    c=one(c,"    if(!eligible61() || !card61.open)", "    if(cardSplit!==SH.KG || !eligible61() || !card61.open)")
    c=one(c,"if(paperDemo61!==SH.Q)paperDemo61=null;if(workspace==='studio')studioState()","if(workspace==='studio')studioState();else refresh61()")
    c=one(c,'splitKey();paperDemo61=SH.Q;studioState();','splitKey();studioState();')
    c=one(c,"  function quiet(){\n    if(playing)", "  function quiet(){\n    close61();clearMapCheck();\n    if(playing)")
    c=one(c,"  window.addEventListener('pagehide',close61);","  window.addEventListener('pagehide',()=>{close61();clearMapCheck()});")
    return c
