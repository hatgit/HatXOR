// One screen cover for the outer document, every modal and the map iframe.
const cover=$('screenCover');
let away='cover',erased=false;
function showCover(clear=false){
  if(!coreChecksOK)return;
  if(clear&&!erased){
    erased=true;
    if(job)job.cancel=true;
    pendingDemo=null;
    endTour();
    reset(null);
    for(const el of all('input,textarea')){
      if(!['checkbox','radio','range'].includes(el.type))el.value='';
    }
    $('wizardAddress').textContent='';
    $('tourPass').value='';
    $('privacyConfirm').hidden=true;
  }
  $('coverTitle').textContent=erased?'Demo cleared':'Screen hidden';
  $('coverNote').textContent=erased?'The demo was removed when you left this tab. Saved files are unchanged.':'Your demo is still in this tab. This cover has no password.';
  $('uncover').textContent=erased?'Return to empty workspace':'Show workspace';
  document.documentElement.classList.add('screenHidden');
  if(!cover.open)cover.showModal();
  $('uncover').focus();
}
cover.oncancel=e=>e.preventDefault();
$('uncover').onclick=()=>{
  cover.close();document.documentElement.classList.remove('screenHidden');erased=false;
};
function setAway(mode){
  away=mode;
  $('privacyConfirm').hidden=true;
  $('eraseAway').checked=mode==='erase';
  $('privacyState').textContent=mode==='erase'?'Clear on hide is ON. Leaving this tab discards the demo.':'Leaving this tab covers the screen and keeps your demo.';
  $('privacyButton').classList.toggle('destructive',mode==='erase');
  $('privacyButton').title=mode==='erase'?'Hide now · automatic clearing enabled':'Hide now · Control + Shift + H';
  $('eraseWarning').hidden=mode!=='erase';
}
$('eraseAway').onchange=()=>{
  if(!$('eraseAway').checked){setAway('cover');return}
  $('eraseAway').checked=false;
  $('privacyConfirm').hidden=false;$('stayCovered').focus();
};
$('stayCovered').onclick=()=>setAway('cover');
$('enableErase').onclick=()=>{if(!$('privacyConfirm').hidden)setAway('erase')};
$('popup').addEventListener('close',()=>{$('privacyConfirm').hidden=true});
for(const id of ['privacyButton','coverCard','coverWizard','coverWait'])$(id).onclick=()=>showCover();
function hideShortcut(e){
  if(e.ctrlKey&&e.shiftKey&&e.code==='KeyH'){
    e.preventDefault();e.stopImmediatePropagation();showCover();
  }
}
window.addEventListener('keydown',hideShortcut,true);
function onAway(){showCover(away==='erase')}
document.addEventListener('visibilitychange',()=>{if(document.hidden)onAway()});
window.addEventListener('pagehide',e=>{if(e.persisted)onAway()});
setAway('cover');
