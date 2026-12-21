// The main report only credits an actual recovery of the selected proof's own local pair.
function addressStatus(){
  const route=session?.routes.find(r=>r.proof&&r.proof===raw);
  const ready=!!route&&evidence.proof===true&&evidence.target!==false&&evidence.route!==false;
  let title='Expected address is optional', reason='The public proof checks the split. A separate wallet address can be compared locally in Recover.';
  if(evidence.proof&&(!route||!ready)){
    title=route?'Check the proof target first':'No matching local pair';
    reason=route?'Resolve the enrollment or route mismatch before checking this pair.':'Imported proofs contain no words. You can compare typed demo cards in Recover, but that result cannot be linked to this record without its original session.';
  }else if(ready){
    if(evidence.address===true){
      title='Address matched locally';
      reason='The recovered address matched the supplied reference. This wallet comparison is separate from the public XOR proof.';
    }else if(evidence.address===false){
      title='The addresses differ';
      reason='Confirm the expected address, network, address type, path and passphrase. A different setting can give a different address even with the correct cards.';
    }else{
      title=evidence.recovery===true?'Rehearsal passed · address unconfirmed':'Check an address during recovery';
      reason='Use a separately saved address for this demo in Recover. A blank field skips this check. Matching the original within this tab is a separate result.';
    }
  }
  $('addressJump').hidden=!ready;
  $('addressJump').textContent=evidence.address===true?'Review settings':evidence.address===false?'Review mismatch':'Check address';
  $('addressTitle').textContent=title;$('addressReason').textContent=reason;
}
$('addressJump').onclick=()=>{
  const route=session?.routes.find(r=>r.proof===raw);
  if(!verified||!route)return;
  if(!manual){
    const n=String(route.n);
    if($('pickA').value!==n||$('pickB').value!==n){
      $('pickA').value=$('pickB').value=n;resetResults();
    }
  }
  page('recover');
  const target=manual?$('auto'):$('expectedAddress');
  target.focus({preventScroll:true});target.scrollIntoView({block:'center'});
};
$('backChecks').onclick=()=>page('verify');
function reportRecovery(credited,error,wanted,got){
  const el=$('linkResult');
  el.hidden=false;
  $('backChecks').hidden=!verified;
  let msg=error?'The address check could not run. Check the wallet settings and try again.':
    !wanted?'Expected address is unconfirmed. Leave it blank if you have no separate reference.':
    got!==wanted?'Check the network, type, path and passphrase against your reference.':'This local match concerns only this address and these settings.';
  if(!credited&&verified)msg+=' The verification report was unchanged. Only the verified record’s own local pair can update it.';
  el.textContent=msg;
}

// Public BIP84 account 0, first receiving address. This literal never comes from the recovery result.
// Source: https://bips.dev/84/#test-vectors
const published84='bc1qcr8te4kr609gcawutmrza0j4xv80jy8z306fyu';
// Never derive the expected value from the pair under test.
function showPublishedOption(){
  $('applyPublished').hidden=!(session?.E===0n&&session.width===128&&!manual&&!$('expectedAddress').value.trim());
}
$('applyPublished').onclick=()=>{
  if(session?.E!==0n||session.width!==128||manual||$('expectedAddress').value.trim())return;
  $('net').value='bc';$('type').value='84';pathDefault();$('pass').value='';
  $('expectedAddress').value=published84;
  $('expectedAddress').dispatchEvent(new Event('input',{bubbles:true}));
  $('restore').focus();
};
const tutorialPath="m/84'/0'/0'/0/0";
let lesson=null;
const lessons=[
  ['Prove the split','Create a public proof for one pair of 12-word cards. The lab checks the proof, the enrollment ID and the route against this practice session.'],
  ['Check both holders','The public proof passed. Now check each card against the commitment for its role. Keep the words and private files away from public reviewers.'],
  ['Recover the original','Both private checks passed. In Recover, choose the two cards from the same route. For this first run, leave Expected address empty.'],
  ['Why only six passed?','The words and the two session addresses agree. The last check still needs an address from another source. Use the published BIP84 example below.']
];
const statuses=['Public proof','Enrollment ID','Route','Holder A','Holder B','Rehearsal','Expected address'];
function tourPaint(){
  const total=lesson.values.filter(v=>v===true).length;
  $('tourScore').textContent=total+' of 7 passed';
  $('tourMeter').replaceChildren(...statuses.map((label,i)=>{
    const v=lesson.values[i],el=node('div');
    el.className=v===true?'yes':v===false?'no':'';
    const detail=v===true?'Passed':v===false?'Mismatch':'Unconfirmed';
    el.title=label+' · '+detail;
    el.append(node('b',v===true?'✓':v===false?'×':String(i+1)),node('span',label));
    el.setAttribute('aria-label',el.title);
    return el;
  }));
  $('tourDone').hidden=total!==7;
  $('tourExplain').textContent=total===7?'Optional experiment · Change the passphrase and compare again. The mnemonic stays the same.':'Use the empty passphrase for the published example.';
  const mismatch=lesson.values[6]===false;
  $('tourTitle').textContent=total===7?'All seven checks passed':mismatch?'The address changed':lessons[lesson.step][0];
  $('tourInfo').textContent=total===7?'The published address matches your rehearsal. Six checks concern the split and recovery. The seventh compares one wallet address.':
    mismatch?'The same mnemonic with a different passphrase produces a different wallet. Select Empty and compare again.':lessons[lesson.step][1];
}
function tourStage(index){
  lesson.step=index;
  $('tourStep').textContent='Step '+(index+1)+' of 4';
  ['tourSplit','tourHolders','tourRecover','tourAddress'].forEach((id,i)=>$(id).hidden=index!==i);
  report('tourFeedback');tourPaint();
  $('tour').scrollTop=0;
  $('tourTitle').focus({preventScroll:true});
}
function startTour(){
  if(job)return;
  if(!$('tour').open){
    $('tour').showModal();
    $('tourToggle').setAttribute('aria-expanded','true');
  }
  lesson={step:0,values:Array(7).fill(null),expected:''};
  $('tourPass').value='';$('tourExpected').hidden=true;$('tourExpected').textContent='';
  $('tourLoad').hidden=false;$('tourCompare').disabled=true;
  $('tourNext').disabled=true;
  $('holderHint').textContent='In Verify, choose a holder and check their share. Repeat for the other holder. Here we simulate both checks locally.';
  for(const role of ['A','B']){
    const button=$('tour'+role);button.disabled=false;button.textContent='Check holder '+role;
  }
  tourStage(0);
}
function discardLesson(){
  lesson=null;
  $('tourToggle').setAttribute('aria-expanded','false');
  $('tourExpected').textContent='';report('tourFeedback');$('tourDone').hidden=true;
}
function endTour(){
  if($('tour').open)$('tour').close();
  discardLesson();
}
$('tour').onclose=()=>{if(!$('tour').open)discardLesson()};
$('tourToggle').onclick=$('addressTour').onclick=$('addressPractice').onclick=$('tourRestart').onclick=startTour;
$('tourReturn').onclick=$('tourClose').onclick=endTour;
function practice(title,action){
  const local=lesson;
  if(!local||job)return;
  report('tourFeedback');
  return busy(title,async(progress,token)=>{
    const valid=()=>!token.cancel&&lesson===local&&$('tour').open;
    await action(local,progress,valid);
  },e=>{if(lesson===local)report('tourFeedback',e.message,'bad')});
}
$('tourIssue').onclick=()=>practice('Creating the practice proof',async(t,progress,valid)=>{
  const s=enroll(0n,128,'zero'),r=split(s);
  r.proof=await issue(s,r,progress);
  if(!valid())return;
  // issue() verifies the record before returning it. Compare ID and route separately.
  const rec=unpack(r.proof);
  ensure(rec.id===s.id&&rec.route===r.n,'Practice enrollment or route did not match.');
  Object.assign(t,{s,r,rec});
  t.values.splice(0,3,true,rec.id===s.id,rec.route===r.n);
  tourStage(1);
});
for(const [i,role] of ['A','B'].entries()){
  $('tour'+role).onclick=()=>{
    if(!lesson||lesson.step!==1)return;
    const {r,rec}=lesson;
    try{
      const ok=checkHolder(rec,role,words(r[role],128),privateFile(r,role));
      ensure(ok,'Holder check failed. Restart the tour.');
      lesson.values[3+i]=ok;
      const btn=$('tour'+role);
      btn.textContent='✓ '+role+' matched';btn.disabled=true;
      $('tourNext').disabled=!(lesson.values[3]&&lesson.values[4]);
      $('holderHint').textContent=$('tourNext').disabled?'Now check the other holder.':'Both cards matched. Next, reconstruct the original using this pair.';
      tourPaint();
      ($('tourNext').disabled?$('tour'+(i?'A':'B')):$('tourNext')).focus({preventScroll:true});
    }catch(e){report('tourFeedback',e.message,'bad')}
  };
}
$('tourNext').onclick=()=>tourStage(2);
$('tourLoad').onclick=()=>{
  lesson.expected=published84;
  $('tourExpected').textContent=lesson.expected;$('tourExpected').hidden=false;
  $('tourLoad').hidden=true;$('tourCompare').disabled=false;$('tourCompare').focus();
};
$('tourPass').oninput=()=>{
  lesson.values[6]=null;tourPaint();report('tourFeedback');
};
function practiceRecovery(withReference){
  return practice('Checking the practice address',async(t,progress,valid)=>{
    const pair=t.r;
    const result=recover(words(pair.A,128),words(pair.B,128));
    const options=[withReference?$('tourPass').value:'','bc','84',tutorialPath];
    progress('wallet',0.1);
    const originalAddress=await wallet(words(t.s.E,128),...options);
    if(!valid())return;
    progress('wallet',0.6);
    const got=await wallet(result.phrase,...options);
    if(!valid())return;
    t.values[5]=result.width===t.s.width&&result.E===t.s.E;
    ensure(t.values[5]&&originalAddress===got,'The practice recovery did not match the original.');
    if(!withReference){tourStage(3);return}
    ensure(t.expected===published84,'Load the published address first.');
    t.values[6]=got===t.expected;
    tourPaint();
    report('tourFeedback',t.values[6]?'':'Expected address mismatch. Recovered '+got+'.','bad');
    $('tour').scrollTop=0;
  });
}
$('tourRecoverBtn').onclick=()=>practiceRecovery(false);
$('tourCompare').onclick=()=>practiceRecovery(true);
