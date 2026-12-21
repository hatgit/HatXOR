// The wizard owns its split until the user explicitly keeps it.
const wizardPath="m/84'/1'/0'/0/0";
function paintWizard(){
  const t=lesson;
  $('wizardFiles').hidden=!t.r;
  $('wizardConfirm').hidden=$('wizardDiscard').hidden=true;
  $('wizardKeep').hidden=false;
  $('wizardResult').hidden=!(t.fresh&&t.step===3);
  $('tourAddress').hidden=t.step!==3||!!t.fresh;
  $('tourDone').hidden=t.fresh||t.values[6]!==true;
  $('wizardStepIntro').textContent=t.fresh?
    'Create an original and two '+countFor(t.fresh)+'-word cards from fresh browser randomness. The proof checks their XOR relationship. Never use demo data for funds.':
    'The public BIP84 example uses zero entropy. Cards A and B are identical because A ⊕ A = 0. Never fund this example.';
  if(t.r){
    $('wizardSet').textContent='Set '+t.s.id.slice(0,10)+' · Route '+t.r.n;
    $('wizardNotice').textContent=t.fresh?'Fresh demo · '+countFor(t.s.width)+' words per card.':'Public zero example · A and B have identical words. Use a fresh split for distinct cards.';
  }
  $('wizardChoice').hidden=t.step!==-1;
  $('tourIssue').textContent=t.fresh?'Generate cards and proof':'Create practice proof';
  $('tourStep').textContent=t.step===-1?'Choose a workflow':t.fresh?'Step '+(t.step+1)+' of 4':'Practice · Step '+(t.step+2)+' of 5';
  if(t.step===-1){
    $('tourTitle').textContent='Create and save a split';
    $('tourInfo').textContent='Generate a disposable mnemonic, check each share and rehearse recovery. Your existing session stays open.';
  }else if(t.fresh&&t.step===0){
    $('tourTitle').textContent='Generate a fresh '+countFor(t.fresh)+'-word split';
    $('tourInfo').textContent='After the proof passes, you can save each card and its matching check file.';
  }else if(t.fresh&&t.step===3){
    $('wizardAddress').textContent=t.address;
    const state=t.values[6];
    $('tourTitle').textContent=state===true?'Expected address matched':state===false?'The addresses differ':'Your pair recovered the original';
    $('tourInfo').textContent=state===true?'The reference matches for the displayed settings. This comparison is separate from the proof.':
      state===false?'Review the reference, network and derivation settings before continuing.':
      'Six checks passed. If you have a separate testnet address, compare it below. Otherwise leave the seventh check unconfirmed.';
  }
}
$('wizardCreate').onclick=()=>{
  lesson.fresh=Number($('wizardWidth').value);
  tourStage(0);
};
all('[data-wcard]').forEach(b=>b.onclick=()=>{
  if(lesson?.r)showCard(b.dataset.wcard,lesson.s,lesson.r);
});
$('wizardPublic').onclick=()=>{
  const t=lesson;
  if(t?.r)download(t.r.proof,'vxs-public-'+t.s.id.slice(0,10)+'-route-'+t.r.n+'.json');
};
$('wizardExpected').oninput=()=>{
  lesson.values[6]=null;
  $('wizardCompare').disabled=!$('wizardExpected').value.trim();
  tourPaint();
};
$('wizardCompare').onclick=()=>{
  const v=$('wizardExpected').value.trim();
  if(!v||!lesson?.address)return;
  lesson.values[6]=v===lesson.address;
  tourPaint();
};
$('wizardKeep').onclick=()=>{
  $('wizardConfirm').hidden=false;$('wizardKeep').hidden=true;
  $('wizardConfirm').scrollIntoView({block:'nearest'});
  $('wizardCancel').focus({preventScroll:true});
};
$('wizardCancel').onclick=()=>{
  $('wizardKeep').hidden=false;$('wizardConfirm').hidden=true;$('wizardKeep').focus();
};
$('wizardAccept').onclick=()=>{
  const t=lesson;
  if(!t?.r||job||$('wizardConfirm').hidden)return;
  const ref=t.fresh?$('wizardExpected').value.trim():t.expected;
  const pass=t.fresh?'':$('tourPass').value;
  endTour();
  reset(t.s);
  $('net').value=t.fresh?'tb':'bc';$('type').value='84';pathDefault();
  $('pass').value=pass;$('expectedAddress').value=ref;
  showPublishedOption();
  describe(t.rec);
  [evidence.A,evidence.B,evidence.recovery,evidence.address]=t.values.slice(3);
  paintChecks();
  page('split');
  report('saveNotice','Wizard split kept. Review the proof or open each card to save it.','pass');
};
let exitWizard=null;
function requestExit(action){
  if(!lesson?.fresh||!lesson.r)return action();
  exitWizard=action;
  $('wizardConfirm').hidden=true;$('wizardKeep').hidden=false;
  $('wizardDiscard').hidden=false;$('wizardStay').focus();
}
$('tour').oncancel=e=>{e.preventDefault();requestExit(endTour)};
$('tourClose').onclick=()=>requestExit(endTour);
$('tourRestart').onclick=()=>requestExit(startTour);
$('wizardStay').onclick=()=>{exitWizard=null;$('wizardDiscard').hidden=true;$('wizardKeep').focus()};
$('wizardLeave').onclick=()=>{const action=exitWizard;exitWizard=null;action?.()};

$('addressPractice').onclick=()=>{
  if(job)return;
  startTour();tourStage(0);
};
$('saveRehearsal').onclick=()=>{
  const t=lesson;
  if(!t?.fresh||!t.address||t.values[5]!==true)return;
  const details={demo:true,network:'testnet',type:'BIP84',path:wizardPath,passphrase:'empty',
    address:t.address,wordCount:countFor(t.s.width),enrollment:t.s.id,route:t.r.n,
    proofSHA256:t.rec.ref,source:'Local rehearsal only. Use a separate reference for verification.'};
  download(JSON.stringify(details,null,2),'PRIVATE - Rehearsal - '+t.s.id.slice(0,10)+' - Route '+t.r.n+'.json');
};
