const $=id=>document.getElementById(id);
const fixedDemo=numOf(Uint8Array.from({length:32},(_,i)=>i));
const all=selector=>Array.from(document.querySelectorAll(selector));
const icons={
  shield:'M12 2 3 6v6q0 6 9 10 9-4 9-10V6Z M8 12l3 3 5-6',
  trash:'M3 6h18M9 6V3h6v3M5 6l1 15h12l1-15M10 10v7m4-7v7',
  flask:'M9 3h6M10 3v7L4 20q0 1 1 1h14q1 0 1-1l-6-10V3M7 15h10',
  refresh:'M3 10a9 9 0 0 1 16-3l2 3M21 4v6h-6M21 14a9 9 0 0 1-16 3l-2-3 M3 20v-6h6',
  key:'M14 12a5.5 5.5 0 1 0-2-2L3 19v3h4v-3h3v-3h2ZM17 7h.01',
  lock:'M5 10h14v11H5ZM8 10V7a4 4 0 1 1 8 0v3M12 14v3',
  eye:'M2 12Q12-4 22 12Q12 28 2 12ZM15 12a3 3 0 1 0-6 0 3 3 0 1 0 6 0',
  split:'M12 3v6Q12 12 9 12H6v9m6-12q0 3 3 3h3v9M3 18l3 3 3-3m6 0 3 3 3-3',
  tune:'M3 7h4m4 0h10M3 17h10m4 0h4M11 7a2 2 0 1 0-4 0 2 2 0 1 0 4 0M17 17a2 2 0 1 0-4 0 2 2 0 1 0 4 0',
  plus:'M12 5v14M5 12h14',arrow:'M4 12h16m-6-6 6 6-6 6',back:'M20 12H4l6-6m-6 6 6 6',
  download:'M12 3v12m-5-5 5 5 5-5M4 16v5h16v-5',upload:'M12 15V3m-5 5 5-5 5 5M4 16v5h16v-5',
  close:'M5 5l14 14M5 19 19 5',list:'M10 5h11M10 12h11M10 19h11M3 5l1 1 2-2M3 12l1 1 2-2M3 19l1 1 2-2',
  printer:'M6 9V3h12v6M6 18H3V9h18v9h-3M6 15h12v6H6Z'
};
function icon(id){
  const ns='http://www.w3.org/2000/svg',svg=document.createElementNS(ns,'svg'),p=document.createElementNS(ns,'path');
  svg.setAttribute('viewBox','0 0 24 24');svg.setAttribute('aria-hidden','true');p.setAttribute('d',icons[id]);svg.append(p);
  const i=document.createElement('i');i.append(svg);return i;
}
all('[data-icon]').forEach(i=>i.replaceWith(icon(i.dataset.icon)));
function node(tag,content,cls){
  const e=document.createElement(tag);
  if(content!==undefined)e.textContent=content;
  if(cls)e.className=cls;
  return e;
}
function report(id,msg='',type=''){
  const el=$(id);el.textContent=msg;el.className=type;el.hidden=!msg;
}
function showError(error){
  report('error',error.message||'The operation could not be completed.','bad');
  $('error').scrollIntoView({block:'nearest'});
}
const setPressed=(id,on)=>$(id).setAttribute('aria-pressed',String(on));
const words=(v,width=session.width)=>encode(v,width).join(' ');
let session=null,current=0,verifiable=true,raw='',verified=null,job=null,manual=false,restored=null,card=null,view='split';
const active=()=>session?.routes[current-1];
function resetWords(){
  card=null;$('copy').value='';$('wordGrid').replaceChildren();report('copyResult');
}
function hideBits(){
  $('bits').textContent='Reveal private bits';
  $('fullBits').hidden=true;$('fullBits').replaceChildren();
}
function clearHolder(){
  $('opening').value='';$('holderWords').value='';report('holderResult');
}
function clearRehearsal(){
  $('typedA').value='';$('typedB').value='';resetResults();
}
function page(id){
  if(view==='explore'&&id!=='explore')leaveMaps();
  report('error');hideBits();clearHolder();
  if(view==='recover'&&id!=='recover')clearRehearsal();
  if(!session && id==='split')id='empty';
  view=id;
  all('.view').forEach(s=>s.hidden=s.id!==id);
  all('[data-page]').forEach(b=>b.setAttribute('aria-current',b.dataset.page===id?'page':'false'));
  if(id==='explore')enterMaps();
  $('work').focus({preventScroll:true});window.scrollTo(0,0);
}
all('[data-page],[data-go]').forEach(b=>b.onclick=()=>page(b.dataset.page||b.dataset.go));
function popup(panel,title){
  for(const id of ['card','clear','safety','new','map'])$(id+'Panel').hidden=id!==panel;
  $('popupTitle').textContent=title;
  $('popup').showModal();$('popup').scrollTop=0;
}
$('changeLength').onclick=$('new').onclick=$('restart').onclick=()=>{
  $('newWidth').value=String(session?.width||128);
  popup('new','New demo');
};
$('clear').onclick=()=>popup('clear','Clear this demo?');
$('safety').onclick=()=>popup('safety','What stays private?');
$('close').onclick=()=>$('popup').close();
$('popup').onclose=resetWords;
function pathDefault(){
  $('path').value="m/"+$('type').value+"'/"+($('net').value==='tb'?1:0)+"'/0'/0/0";
}
function reset(freshSession){
  if($('popup').open)$('popup').close();
  if(!freshSession){measurements=[];renderMeasurements()}
  disposeMaps();resetWords();session=freshSession;current=0;
  if(session)current=split(session).n;
  verifiable=true;
  for(const id of ['proofFile','expectedAddress','pass'])$(id).value='';
  $('type').value='84';$('net').value='tb';pathDefault();
  $('bits').disabled=!session;$('auto').disabled=!session;
  $('role').value='A';$('localCompare').checked=!!session;$('compareOption').hidden=!session;
  $('metadata').open=false;
  all('details').forEach(d=>d.open=false);
  setManual(!session);showRoute();page('split');
  $('enrolled').textContent=session?.id||'';
}
$('erase').onclick=()=>reset(null);
$('random').onclick=()=>reset(enroll(undefined,Number($('newWidth').value)));
$('sequence').onclick=()=>{
  const width=Number($('newWidth').value);
  reset(enroll(fixedDemo>>BigInt(256-width),width,'fixed'));
};
$('vector').onclick=()=>reset(enroll(0n,Number($('newWidth').value),'zero'));
$('xorInfo').onclick=()=>traceDemo('E',true);
$('mapSplit').onclick=()=>traceDemo('E',true);
function routeOptions(el){
  el.replaceChildren();
  for(const r of session?.routes||[])el.add(new Option('Route '+r.n,r.n));
  el.value=String(current);
}
function showRoute(){
  hideBits();clearRehearsal();
  for(const el of ['route','pickA','pickB'])routeOptions($(el));
  const r=active();
  loadPublic(r?.proof||'',true);
  $('useProof').disabled=!r?.proof;
  $('sessionNote').textContent=r?'Current demo · '+session.id.slice(0,10)+'. Recovery uses this session unless you type other demo cards. Imported public proofs do not load shares.':'No active original. Use transcribed demo cards and a separately saved address.';
  $('enrollRoute').textContent=r?'Current selection · Route '+current:'';
  $('traceBox').hidden=!r;
  $('traceId').textContent=r?'Route '+current+' · '+session.width+' bits':'';
  if(!r)return;
  const num=countFor(session.width);
  $('wordBits').textContent=num+' words · '+session.width+' bits of entropy';
  all('.numWords').forEach(el=>el.textContent=num);
  $('changeLength').textContent=num+' words · Change';
  $('source').textContent=session.E===0n?'Zero demo · A = B':session.source==='map'?'Visible map demo':session.source==='fixed'?'Fixed public demo':'Fresh demo';
  $('routeTag').textContent='Route '+current+' / '+session.routes.length;
  $('add').disabled=session.routes.length>=8;
  method();
}
function method(){
  setPressed('plain',!verifiable);setPressed('zk',verifiable);
  const title=node('h3');title.append(icon(verifiable?'shield':'split'),verifiable?'Add a public check':'Recover with two cards');
  const text=verifiable?'Create a proof for this pair. Each holder gets a separate private file for checking their words. Wallet addresses are checked during recovery.':'Keep only the two matching word cards. Seed XOR has no public proof. A checksum can catch a copying mistake but cannot tell which pair to use.';
  $('why').replaceChildren(title,node('p',text));
  const done=!!active()?.proof;
  $('issue').hidden=!verifiable;
  $('issue').replaceChildren(done?'Review proof':'Create proof',icon('arrow'));
  $('issued').hidden=!done;
  $('toRecover').classList.toggle('primary',!verifiable);
  if(done&&!verifiable)$('why').append(node('p','This route already has a proof. It remains available for the same cards.'));
}
$('plain').onclick=()=>{verifiable=false;method()};
$('zk').onclick=()=>{verifiable=true;method()};
$('route').onchange=()=>{current=Number($('route').value);showRoute()};
$('add').onclick=()=>{current=split(session).n;showRoute()};
$('toRecover').onclick=()=>{setManual(false);page('recover')};
function download(raw,name,type='application/json'){
  const url=URL.createObjectURL(new Blob([raw+'\n'],{type}));
  const a=node('a');a.href=url;a.download=name;document.body.append(a);a.click();a.remove();
  setTimeout(()=>URL.revokeObjectURL(url),1500);
}
function exportPublic(){
  if(raw){const d=unpack(raw);download(raw,'vxs-public-'+d.id.slice(0,10)+'-route-'+d.route+'.json');}
}
$('download').onclick=exportPublic;
$('save').onclick=()=>{loadPublic(active().proof,true);exportPublic();page('verify');describe(unpack(raw))};
function showCard(role){
  resetWords();
  const orig=role==='E', recovered=role==='R',share=!orig&&!recovered;
  const r=active();
  card={role,width:recovered?restored.width:session.width,value:recovered?restored.E:orig?session.E:r[role]};
  $('cardTag').textContent=recovered?'Rehearsal result':'Set '+session.id.slice(0,10)+(share?' · Route '+r.n:'');
  $('cardNote').textContent=share?'Only holder '+role+' should keep this card. To recover the original, combine it with '+(role==='A'?'B':'A')+' from the same route.':recovered?'These are the reconstructed words. Confirm the report before relying on any match.':'This is the entire mnemonic. Anyone with it can bypass both holders.';
  $('cardFoot').textContent='Read left to right, top to bottom. '+(share?'A wallet will treat this one share as a separate mnemonic. Use XOR recovery first. ':'')+'Printouts and printer queues can retain secrets.';
  $('receipt').hidden=!share||!r?.proof;
  reveal();
  popup('card',orig?'Original mnemonic':recovered?'Reconstructed mnemonic':'Share '+role+' · '+countFor(card.width)+' words');
}
function reveal(){
  $('practicePanel').hidden=true;$('copy').value='';report('copyResult');
  $('wordGrid').hidden=false;$('cardButtons').hidden=false;
  $('wordGrid').replaceChildren(...encode(card.value,card.width).map(w=>node('li',w)));
}
all('[data-show]').forEach(b=>b.onclick=()=>showCard(b.dataset.show));
$('practice').onclick=()=>{
  $('wordGrid').replaceChildren();$('wordGrid').hidden=true;$('cardButtons').hidden=true;
  $('practicePanel').hidden=false;$('copy').focus();
};
$('again').onclick=reveal;
$('copy').oninput=()=>report('copyResult');
$('checkCopy').onclick=()=>{
  try{
    const v=decode($('copy').value,card.width);
    ensure(v===card.value,'Checksum passed, but these words belong to a different value.');
    $('copy').value='';report('copyResult','Exact match. All words agree with the demo card.','pass');
  }catch(e){report('copyResult',e.message,'bad')}
};
$('print').onclick=()=>window.print();
$('receipt').onclick=()=>download(privateFile(active(),card.role),'PRIVATE-vxs-'+session.id.slice(0,10)+'-route-'+current+'-'+card.role+'.json');
// Keep one operation active. Cancelling discards the result at the next checkpoint.
async function busy(title,fn,onError=showError){
  if(job)return;
  const token={cancel:false};job=token;
  report('error');$('jobTitle').textContent=title;
  $('bar').removeAttribute('value');$('jobNote').textContent='Only this device is working. Please keep the tab open.';
  $('wait').showModal();
  const progress=(stage,x)=>{
    if(token.cancel)throw Error('Cancelled');
    $('jobNote').textContent=({gens:'Preparing the commitment generators',prove:'Building the XOR proof',verify:'Checking the proof equations',wallet:'Deriving the requested address'})[stage]+'…';
    $('bar').value=stage==='gens'?10*x:stage==='prove'?10+65*x:stage==='verify'?75+25*x:x*100;
  };
  try{await yieldUI();if(!token.cancel)await fn(progress,token);}
  catch(e){if(!token.cancel)onError(e);}
  finally{job=null;$('wait').close();}
}
$('cancel').onclick=()=>{if(job)job.cancel=true;$('jobNote').textContent='Stopping at the next checkpoint…'};
$('wait').oncancel=e=>{e.preventDefault();$('cancel').click()};
function invalidate(){
  clearChecks();
  verified=null;$('holder').disabled=true;clearHolder();
  $('metadata').hidden=true;$('recordDetails').replaceChildren();report('proofResult');
  $('holderIntro').textContent='Verify a proof first. A holder can then compare their words and private check file with the corresponding commitments.';
}
function loadPublic(file,local){
  invalidate();raw='';$('proofFile').value='';
  $('expected').value=local&&file?session.id:'';
  $('expectedRoute').value=local&&file?String(current):'';
  $('trust').textContent=local&&file?'These expectations come from this session’s enrollment. For an independent review, compare with your own saved ID and route.':'Get the enrollment ID and route separately from a trusted source. Empty fields leave them unconfirmed.';
  $('loaded').textContent='No public file loaded.';$('verifyBtn').disabled=true;
  if(!file)return;
  const rec=unpack(file);raw=file.trim();$('verifyBtn').disabled=false;
  $('loaded').textContent=countFor(rec.width)+' words · Route '+rec.route+' · '+raw.length+' bytes · '+(local?'This session':'Imported proof');
}
function describe(rec){
  const id=$('expected').value.trim().toLowerCase(),route=$('expectedRoute').value;
  recordProof(id,route,rec);
  const mismatch=(id&&rec.id!==id)||(route&&route!==String(rec.route));
  const msg=['Proof accepted.',!id?'Enrollment unconfirmed.':id===rec.id?'Enrollment matched.':'Enrollment mismatch.',
    !route?'Route unconfirmed.':route===String(rec.route)?'Route matched.':'Route mismatch.'].join(' ');
  report('proofResult',msg,mismatch?'bad':id&&route?'pass':'note');
  $('metadata').hidden=false;
  $('recordDetails').replaceChildren(node('p','Enrollment ID'),node('code',rec.id),node('p','Record SHA-256'),node('code',rec.ref),node('p','Experimental Bulletproofs circuit · '+rec.p.C.length+' commitments · '+3*rec.width+' active multiplication gates · '+(6*rec.width+rec.p.C.length)+' linear constraints.'));
  if(mismatch)return;
  verified=rec;
  $('holderIntro').textContent='Check one holder against the submitted proof. This check says nothing about the other holder.'+(!id||!route?' The expected enrollment or route remains unconfirmed.':'');
  $('holder').disabled=false;
  $('localHolder').disabled=!session?.routes.some(r=>r.proof===raw);
}
$('issue').onclick=()=>{
  const s=session,r=active();
  if(r.proof){loadPublic(r.proof,true);page('verify');$('verifyBtn').click();return}
  busy('Creating a public proof',async(progress,token)=>{
    const file=await issue(s,r,progress,logMeasure);
    if(token.cancel)return;
    r.proof=file;showRoute();page('verify');describe(unpack(file));
  });
};
$('useProof').onclick=()=>loadPublic(active().proof,true);
$('expectedRoute').add(new Option('Unconfirmed',''));
for(let i=1;i<=8;i++)$('expectedRoute').add(new Option('Route '+i,i));
for(const id of ['expected','expectedRoute'])$(id).oninput=()=>{invalidate();$('trust').textContent='Compare with a trusted enrollment. Empty fields remain unconfirmed.'};
$('sample').onclick=()=>{
  loadPublic(exampleFile,false);
  $('loaded').textContent='Public example · Route 1 · No private copies';
  $('trust').textContent='This standalone example has no independent target. Verify it to see which conclusions remain open.';
};
$('choose').onclick=()=>$('proofFile').click();
async function smallFile(file){
  ensure(file&&file.size<10000,'Choose one small demo JSON file under 10 KB.');
  return await file.text();
}
$('proofFile').onchange=()=>{
  const f=$('proofFile').files[0];if(!f)return;
  loadPublic('',false);
  busy('Opening public file',async(_,token)=>{
    const file=await smallFile(f);
    if(!token.cancel)loadPublic(file,false);
  },e=>report('proofResult',e.message,'bad'));
};
$('verifyBtn').onclick=()=>{
  invalidate();
  busy('Checking public proof',async(progress,token)=>{
    const rec=await verifyRecord(raw,progress,logMeasure);
    if(!token.cancel)describe(rec);
  },e=>report('proofResult',e.message,'bad'));
};
$('role').onchange=clearHolder;
$('holderWords').oninput=$('opening').onchange=()=>report('holderResult');
function holderCheck(phrase,file){
  const role=$('role').value;
  recordHolder(role,null);
  const ok=checkHolder(verified,role,phrase,file);
  recordHolder(role,ok);
  ensure(ok,'The words do not match this commitment.');
  clearHolder();
  report('holderResult','Share '+role+' matched the commitment data for route '+verified.route+'.','pass');
}
$('localHolder').onclick=()=>{
  const r=session.routes.find(r=>r.proof===raw),role=$('role').value;
  try{holderCheck(words(r[role]),privateFile(r,role));}catch(e){report('holderResult',e.message,'bad')}
};
$('checkFile').onclick=()=>{
  recordHolder($('role').value,null);
  report('holderResult');
  busy('Checking your demo card',async(_,token)=>{
    const file=await smallFile($('opening').files[0]);
    if(!token.cancel)holderCheck($('holderWords').value,file);
  },e=>report('holderResult',e.message,'bad'));
};
function resetResults(){
  restored=null;$('recovered').hidden=true;
  $('reports').replaceChildren(node('p','Choose a pair and run the rehearsal to see the results.','tile'));
}
function setManual(v){
  manual=v;setPressed('manual',v);setPressed('auto',!v);
  $('fromSession').hidden=v;$('typed').hidden=!v;
  clearRehearsal();
}
$('manual').onclick=()=>setManual(true);
$('auto').onclick=()=>setManual(false);
$('mix').onclick=()=>{
  if(session.routes.length===1){split(session);showRoute();}
  $('pickB').value=$('pickA').value==='1'?'2':'1';resetResults();
};
all('#recover input,#recover select,#recover textarea').forEach(e=>e.oninput=()=>{
  if(e.id==='net'||e.id==='type')pathDefault();
  resetResults();
});
function item(name,text,cls='',value=''){
  const div=node('div');div.append(node('strong',name),node('span',text,cls));
  if(value)div.append(node('code',value));
  $('reports').append(div);
}
$('restore').onclick=()=>{
  resetResults();$('reports').replaceChildren();
  busy('Rehearsing recovery',async(progress,token)=>{
    const pair=manual?[$('typedA').value,$('typedB').value]:['A','B'].map(role=>words(session.routes[Number($('pick'+role).value)-1][role]));
    for(const [i,str] of pair.entries()){
      try{decode(str)}catch(e){throw Error('Share '+(i?'B':'A')+' · '+e.message);}
    }
    const start=performance.now(),result=recover(...pair);
    logMeasure(result.width,'recover',start);
    const options=[$('pass').value,$('net').value,$('type').value,$('path').value.trim()];
    const compare=!!session&&(!manual||$('localCompare').checked);
    const original=compare&&words(session.E);
    const match=compare?session.width===result.width&&session.E===result.E:null;
    const wanted=$('expectedAddress').value.trim();
    let reference,got,walletError;
    try{
      progress('wallet',.1);
      if(original)reference=await wallet(original,...options);
      progress('wallet',.55);
      got=await wallet(result.phrase,...options);
    }catch(e){walletError=e.message}
    if(token.cancel)return;
    item('Word checks','Both BIP39 checksums passed','ok');
    if(!manual){
      const same=$('pickA').value===$('pickB').value;
      item('Card labels',same?'Both cards from route '+$('pickA').value:'Different routes selected',same?'ok':'bad');
    }
    item('Exact original entropy',!compare?'No session reference':match?'Matched all '+result.width+' bits':'Different from this session’s original',!compare?'note':match?'ok':'bad');
    if(walletError)item('Address check unavailable',walletError,'note');
    else{
      item('Recovered address',options[1]==='tb'?'Bitcoin testnet':'Bitcoin mainnet · never fund', '',got);
      if(original)item('Address from original demo',reference===got?'Same session address':'Different session address',reference===got?'ok':'bad',reference);
      item('Independently supplied address',!wanted?'No address supplied':got===wanted?'Matched expected address':'Expected address mismatch',!wanted?'note':got===wanted?'ok':'bad');
    }
    recordRun(match,got&&wanted?got===wanted:null);
    restored=result;$('recovered').hidden=false;
    if(match===false)$('reports').append(node('p','Even an unrelated pair produces valid words. Check both cards and the route label.','tile bad'));
    if(manual){$('typedA').value='';$('typedB').value='';}
    if(window.innerWidth<=780)$('reports').scrollIntoView({block:'start'});
  },e=>{item('Could not complete this rehearsal',e.message,'bad');$('reports').scrollIntoView({block:'nearest'});});
};
const bin4=n=>n.toString(2).padStart(4,'0');
let toyPair;
function mapFour(E,chosen){
  $('four').value=E;$('fourTitle').textContent=E+' · '+bin4(E);
  $('numbers').replaceChildren();$('pairMap').replaceChildren();
  const pairs=[];
  for(let a=0;a<16;a++){
    const b=node('button',String(a));b.setAttribute('aria-pressed',String(a===E));
    b.onclick=()=>{mapFour(a);$('numbers').children[a].focus()};$('numbers').append(b);
    if(a<=(a^E))pairs.push([a,a^E]);
  }
  const [A,B]=pairs.find(([a])=>a===chosen)||pairs[1];
  const tag=n=>String(n).padStart(2,' ');
  for(const [a,b] of pairs){
    const btn=node('button',tag(a)+' ⊕ '+tag(b)+' = '+String(E).padStart(2,' '));
    btn.setAttribute('aria-pressed',String(a===A));
    btn.onclick=()=>{mapFour(E,a);$('pairMap').querySelector('[aria-pressed=true]').focus()};
    $('pairMap').append(btn);
  }
  $('pairCount').textContent=E?'8 unordered pairs including zero, 7 excluding zero.':'16 repeated pairs including zero, 15 excluding zero.';
  $('bitmath').textContent='  A   '+bin4(A)+'\n⊕ B   '+bin4(B)+'\n──────────\n  E   '+bin4(E);
  toyPair={v:BigInt(E),width:4,pair:[BigInt(A),BigInt(B)]};
}
$('four').oninput=()=>mapFour(Number($('four').value));
$('bits').onclick=()=>{
  if(!$('fullBits').hidden){hideBits();return;}
  const seq=[active().A,active().B,session.E].map(v=>v.toString(2).padStart(session.width,'0'));
  for(let i=0;i<session.width;i+=32){
    const line=seq.map((v,j)=>['A','B','E'][j]+' '+v.slice(i,i+32).match(/.{4}/g).join(' '));
    $('fullBits').append(node('pre','Route '+current+' · bits '+(session.width-1-i)+'–'+(session.width-32-i)+'\n'+line.join('\n')));
  }
  $('bits').textContent='Hide private bits';$('fullBits').hidden=false;
};
function loss(){
  const cards=all('#availability button').map(b=>b.getAttribute('aria-pressed')==='true');
  for(const id of ['lossX','lossV','lossS']){
    const ok=id==='lossS'?cards.filter(Boolean).length>=2:cards[0]&&cards[1];
    $(id).textContent=ok?'Yes':'No';$(id).className=ok?'ok':'bad';
  }
}
all('#availability button').forEach(b=>b.onclick=()=>{
  b.setAttribute('aria-pressed',String(b.getAttribute('aria-pressed')!=='true'));loss();
});
document.addEventListener('visibilitychange',()=>{
  if(!document.hidden)return;
  hidePreview();
  hideBits();
  if(card&&$('popup').open)$('popup').close();
});
window.addEventListener('pagehide',()=>{
  if(job)job.cancel=true;
  reset(null);
});

