"""Build 7.4 from the archived standalone 7.3. No network dependencies."""
from pathlib import Path
from hashlib import sha256

here = Path(__file__).resolve().parent
root = here.parents[1]
(root/'editions').mkdir(exist_ok=True)
source = (root/'editions/hatxor_v7_3.html').read_bytes()
if sha256(source).hexdigest() != '7734f8e12ad941fd87126a2ffc3ce8a85d13d1f726980ace2253723e61938761':
    raise ValueError('Expected archived 7.3')
s = source.decode()


def patch(before, after):
    global s
    if s.count(before) != 1:
        raise ValueError('Check integration point '+before[:90])
    s = s.replace(before, after)


for marker in ('<title>HatXOR · v7.3.0 ·','HatXOR <small>v7.3.0</small>'):
    patch(marker, marker.replace('7.3.0','7.4.0'))
for label in ('Paper I · Research draft v3.4', 'The ZIP and TeX source are Paper I v3.4.',
              'paper/vxs_overleaf_v3_4.zip', 'paper/vxs_paper_draft_v3_4.tex'):
    patch(label, label.replace('v3.4','v3.5').replace('v3_4','v3_5'))
patch('</style>',(here/'home.css').read_text()+'</style>')
patch('<nav aria-label="Workspace">','<nav aria-label="Workspace"><button data-page="home">Home</button>')
patch('<section id="split" class="view">',(here/'home.html').read_text()+'<section id="split" class="view">')
patch('<h1>Verify a split</h1><p>','<h1 id="reviewHeading">Verify a split</h1><p id="reviewHint">')
patch('<div id="checks"></div>','<div id="checks"></div><button id="taskReport">View report and save JSON</button>')
patch('<div id="reports" role="status"></div>','<div id="reports" role="status"></div><button class="wide" data-go="home">View verification report</button>')
patch('startupChecks();\n\nmapFour(5);',(here/'report.js').read_text()+'\nstartupChecks();\n\nmapFour(5);')
patch("reset(enroll(undefined,128));page('explore')","reset(enroll(undefined,128));page('home')")
patch("    reset(null);page('verify');","    reset(null);task('verify',reviewer?'audit':'holder');")
patch("  const first=freshSession?", """  reviewMode('');addressExample=false;separate=null;
  const first=freshSession?""")
patch("function method(){","function method(){\n  drawPack();")
patch('<details id="reference">',"""<article id="pack"><h2>Backup checklist</h2>
<p id="packHelp"></p>
<ul id="packList"></ul><p>Requested means you clicked a download. Confirm you can read each saved file. Printing and manual copies are outside this list.</p>
<button data-go="home">View local report</button></article><details id="reference">""")
patch("  view=id;", """  if(id==='home')drawHome();
  if(id==='verify')reviewMode(roleView);
  view=id;""")
patch("page(b.dataset.page||b.dataset.go)", "task(b.dataset.page||b.dataset.go)")
patch("$('issue').onclick=()=>{","$('issue').onclick=()=>{\n  reviewMode('');")
patch("  invalidate();raw='';","  localInputs={expected:!!local,expectedRoute:!!local};\n  invalidate();raw='';")
patch("()=>{invalidate();$('trust')","()=>{localInputs[id]=false;invalidate();$('trust')")
patch("},e=>report('proofResult',e.message,'bad'));\n};\n$('verifyBtn')", "},proofError);\n};\n$('verifyBtn')")
patch("},e=>report('proofResult',e.message,'bad'));","},proofError);")
patch("function clearChecks(){evidence={};","function clearChecks(){sources={};observed={};separate=null;evidence={};")
patch("function recordProof(id,route,rec){","""function recordProof(id,route,rec){
  stamp('proof',raw===active()?.proof?'Session proof':raw===exampleFile?'Public example':'Imported proof');
  stamp('target',localInputs.expected?'Session reference':'Entered ID');
  stamp('route',localInputs.expectedRoute?'Session reference':'Selected route');""")
patch("function recordHolder(role,ok){","function recordHolder(role,ok,source='Private file'){stamp(role,source);")
patch('function holderCheck(phrase,file){','function holderCheck(phrase,file,source){')
patch('recordHolder(role,ok);','recordHolder(role,ok,source);')
patch("privateFile(r,role));}catch(e){report('holderResult',e.message,'bad')}","privateFile(r,role),'Demo card');}catch(e){failedCard(e)}")
patch("},e=>report('holderResult',e.message,'bad'));","},failedCard);")
patch('function retireRehearsal(){','function retireRehearsal(){\n  separate=null;')
patch("  if(e.id==='net'||e.id==='type')pathDefault();","  separate=null;\n  if(e.id==='net'||e.id==='type')pathDefault();")
patch("  $('restore').focus();","  addressExample=true;$('restore').focus();")
patch("  if(!r){\n    for(const id of ['source'", "  if(!r){\n    drawPack();\n    for(const id of ['source'")
patch('    reportRecovery(credited,walletError,wanted,got);',"""    markRehearsal(credited,match,got&&wanted?got===wanted:null,walletError);
    reportRecovery(credited,walletError,wanted,got);""")
patch("},e=>{item('Could not complete this rehearsal'", """},e=>{separate={words:'failed',original:'unconfirmed',address:'unconfirmed'};item('Could not complete this rehearsal'""")
patch("  evidence.recovery=match;", """  stamp('recovery',manual?'Typed pair':'Session pair');
  stamp('address',addressExample?'Published example':'Entered address');
  evidence.recovery=match;""")
patch('  paintChecks();\n  page(\'split\');',"""  for(const k of ['A','B','recovery','address'])stamp(k,'Wizard demo');
  paintChecks();
  page('split');""")
patch("const status=state===true?'Passed':state===false?'Mismatch':'Unconfirmed';",
      "const status=statusRows().find(r=>r.key===k).status;")
# Privacy fixes apply to this version only. Keep the archived build reproducible.
patch("    reset(null);\n    for(const el of all('input,textarea'))", "    for(const el of all('input,textarea'))")
patch("    $('wizardAddress').textContent='';\n    $('tourPass').value='';",
      "    reset(null);\n    $('wizardAddress').textContent='';\n    $('tourPass').value='';")
patch(s[s.index('cover.oncancel='):s.index('function setAway(mode)')],(here/'privacy.js').read_text())
patch(s[s.index('function onAway(){'):s.index("setAway('cover');\n\n// Track only")],"")
patch("f.contentWindow.addEventListener('keydown',hideShortcut,true);",
      "f.contentWindow.addEventListener('keydown',hideShortcut,true);watchNative(f.contentWindow);")
patch('The browser controls when the page becomes hidden.',
      'The browser controls when the page becomes hidden. For two seconds after a file picker, download or print request, the first hide covers the screen and retains the demo. This can include a tab switch.')
(root/'editions/hatxor_v7_4.html').write_text(s)
