"""Build HatXOR 7.3.0 without changing the archived 7.2.2 distribution."""
import hashlib
from pathlib import Path
here=Path(__file__).resolve().parent
root=here.parents[1]
(root/'editions').mkdir(exist_ok=True)

def one(s,a,b):
    if s.count(a)!=1:
        raise ValueError('Changed integration point '+a[:70])
    return s.replace(a,b)

def read(name):
    return (here/name).read_text()

def render():
    raw=(root/'editions/hatxor_v7_2_2.html').read_bytes()
    if hashlib.sha256(raw).hexdigest()!='a38c7603597d401f63d765e7a8199c91df4eb9b85734349b9c0dc45bdd49428a':
        raise ValueError('Expected frozen HatXOR 7.2.2')
    s=raw.decode()
    for marker in ('<title>HatXOR · v7.2.2 ·','HatXOR <small>v7.2.2</small>'):
        s=one(s,marker,marker.replace('v7.2.2','v7.3.0'))
    s=one(s,'</style>',read('privacy.css')+'</style>')
    s=one(s,'<div class="tools">','<div class="tools"><button id="privacyButton" aria-keyshortcuts="Control+Shift+H">Hide</button>')
    s=one(s,'<div id="error"','<p id="eraseWarning" hidden>Automatic clearing is on. Hiding this tab discards unsaved work. Change this in Safety.</p><div id="error"')
    s=one(s,'<div id="safetyPanel" hidden>','<div id="safetyPanel" hidden>'+read('controls.html'))
    s=one(s,'<dialog id="popup"',"""<dialog id="screenCover" aria-labelledby="coverTitle" aria-describedby="coverNote">
<h2 id="coverTitle">Screen hidden</h2><p id="coverNote"></p><button class="primary wide" id="uncover">Show workspace</button></dialog>
<dialog id="popup" """.rstrip())
    for target,button in [('close','coverCard'),('tourClose','coverWizard'),('cancel','coverWait')]:
        tag='<button id="'+target+'"'
        s=one(s,tag,'<button class="lite" id="'+button+'">Hide</button>'+tag)
    s=one(s,'<article id="review7">','''<article id="review7"><p class="scope"><b>What does the proof cover?</b> Two committed shares satisfy A ⊕ B = E at the stated width. Compare the enrollment ID with a trusted copy. Each holder checks their own card separately. To check the wallet, rehearse recovery with the correct passphrase, network and path, then compare an independently saved address.</p>''')
    s=one(s,"  if(!pair||job)return;","""  if(job){
    const message='A proof or recovery check is running. Wait for it to finish or cancel it before changing routes.';
    $('pairWait').textContent=message;
    mapAlert(message);return;
  }
  if(!pair){mapAlert('This pair is no longer active. Open Split to select a route.');return}""")
    s=one(s,'<p id="jobNote"></p>','<p id="jobNote"></p><p id="pairWait" role="status"></p>')
    s=one(s,"finally{job=null;$('wait').close();}","finally{job=null;$('wait').close();if($('pairWait').textContent){$('pairWait').textContent='';mapAlert()}}")
    s=one(s,'child=f.contentWindow.v7map;',"""child=f.contentWindow.v7map;
        f.contentWindow.addEventListener('keydown',hideShortcut,true);""")
    s=one(s,'startupChecks();\n\nmapFour(5);',read('privacy.js')+'\nstartupChecks();\n\nmapFour(5);')
    s=one(s,"    reset(null);\n    for(const b of all('button'))", """    reset(null);
    // The startup panel now owns the failure message. Leave later RNG failures fail-closed.
    $('rngStop')?.remove();
    for(const b of all('button'))""")
    s=one(s,'<div id="checks"></div>',"""<div id="reviewEntry" class="row wraprow">
<a href="#reviewer" rel="noopener noreferrer" target="_blank">Open public review in a new tab ↗</a>
<a href="#holder" rel="noopener noreferrer" target="_blank">Open one-card check in a new tab ↗</a>
</div><p id="entryNote">Each link starts an empty session without carrying over your demo or files.</p>
<div id="checks"></div>""")
    s=one(s,"  if(coreChecksOK){reset(enroll(undefined,128));page('explore')}", """  if(coreChecksOK&&['#reviewer','#holder'].includes(location.hash)){
    const reviewer=location.hash==='#reviewer';
    reset(null);page('verify');
    $('entryNote').textContent=reviewer?'Public review · Load only the public proof. Obtain the expected ID and route separately.':
      'Private holder check · Verify the public record first. Then enter one card and its matching private check file.';
    $('holder').closest('article').hidden=reviewer;
    $('holder').querySelector('details').open=!reviewer;
    $('useProof').hidden=$('localHolder').hidden=true;
    $('reviewEntry').hidden=true;
  }else if(coreChecksOK){reset(enroll(undefined,128));page('explore')}""")
    s=one(s,"  if(!freshSession){measurements=[];renderMeasurements()}","""  if(!freshSession){measurements=[];renderMeasurements()}
  else{
    $('entryNote').textContent='Each link starts an empty session without carrying over your demo or files.';
    $('holder').closest('article').hidden=$('reviewEntry').hidden=$('useProof').hidden=$('localHolder').hidden=false;
  }""")
    return s

if __name__=='__main__':
    (root/'editions/hatxor_v7_3.html').write_text(render())
