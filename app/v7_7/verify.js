const $=id=>document.getElementById(id);
let proof='',opening='',accepted=null,epoch=0;
const readers={public:transferReader(),private:transferReader()};
function say(id,text='',state=''){
  $(id).textContent=text;$(id).className=state;
}
function discard(kind){
  readers[kind].reset();
  for(const k of ['File','Images','Text'])$(kind+k).value='';
  say(kind+'Status');
  if(kind==='private'){
    opening='';$('words').value='';say('holderResult');
  }else proof='';
}
function invalidate(){
  ++epoch;accepted=null;discard('private');$('gate').disabled=true;$('legacy').hidden=true;
  $('verify').disabled=!proof;$('info').hidden=true;$('info').open=false;
  say('record');say('result');
}
function clear(){
  discard('public');invalidate();
  for(const id of ['id','digest','route'])$(id).value='';
  $('role').value='A';
  for(const el of document.querySelectorAll('details'))el.open=false;
}
function load(kind,data){
  const text=data.trim();
  if(kind==='public'){
    const record=unpack(text);
    proof=text;$('verify').disabled=false;
    say('publicStatus','Public file ready · '+record.width+' bits · check the proof below.');
  }else{
    ensure(accepted,'Verify the public record first.');
    const d=readFileText(text,receipts[accepted.width]);
    ensure(d.role===$('role').value&&d.ref===accepted.ref,'Different role or record.');
    opening=text;say('privateStatus','Private file loaded. Check your words below.');
  }
  readers[kind].reset();
}
async function receive(kind,files,text,images){
  if(kind==='public'){
    invalidate();proof='';$('verify').disabled=true;
  }else{
    ++epoch;opening='';say('holderResult');
  }
  const token=epoch;
  say(kind+'Status','Reading…');
  try{
    if(!images&&files.length){
      ensure(files[0].size<10000,'Choose an extracted JSON file under 10 KB.');
      const contents=await files[0].text();
      if(token===epoch)load(kind,contents);
      return;
    }
    ensure(files.length<=13,'Choose up to 13 parts of one transfer.');
    const parts=text?text.trim().split(/\r?\n/):[];
    for(const f of files){parts.push(await readImage(f));if(token!==epoch)return}
    ensure(parts.length>=1&&parts.length<=13,'Add one transfer at a time.');
    let done=null;
    for(const part of parts){
      ensure(!done,'Unexpected extra parts. Clear and retry.');
      const item=readers[kind].add(part,kind==='public'?'P':$('role').value);
      if(item.data)done=item.data;
      else say(kind+'Status',item.count+' of '+item.total+' parts received. Add the remaining parts.');
    }
    if(done)load(kind,done);
  }catch(e){
    if(token===epoch)say(kind+'Status',e.message,'error');
  }
}
for(const kind of ['public','private']){
  for(const suffix of ['File','Images']){
    const input=$(kind+suffix);
    input.onchange=()=>{
      const files=Array.from(input.files);input.value='';
      if(files.length)receive(kind,files,'',suffix==='Images');
    };
  }
  $(kind+'Add').onclick=()=>{
    const field=$(kind+'Text'),value=field.value;field.value='';
    receive(kind,[],value,false);
  };
  $(kind+'Reset').onclick=()=>{
    ++epoch;discard(kind);if(kind==='public')invalidate();
  };
}
for(let i=1;i<=8;i++)$('route').add(new Option('Route '+i,i));
for(const id of ['id','digest','route'])$(id).oninput=invalidate;
$('example').onclick=()=>{clear();load('public',exampleFile)};
$('verify').onclick=async()=>{
  invalidate();const token=epoch;
  $('verify').disabled=true;say('result','Checking…');
  try{
    const id=$('id').value.trim().toLowerCase(),route=$('route').value,digest=$('digest').value.trim().toLowerCase();
    ensure([id,digest].every(x=>!x||/^[a-f0-9]{64}$/.test(x)),'Check the reference format.');
    const rec=await verifyRecord(proof,()=>{ensure(token===epoch,'Cancelled')});
    if(token!==epoch)return;
    const checks=[['Enrollment ID',id,rec.id],['Route',route,String(rec.route)],['Proof digest',digest,rec.ref]];
    const mismatch=checks.some(([,a,b])=>a&&a!==b);
    const lines=checks.map(([name,a,b])=>name+' · '+(!a?'unconfirmed':a===b?'matched':'MISMATCH'));
    say('result',['Public proof valid',...lines].join('\n'),mismatch?'error':id&&route?'good':'warning');
    $('info').hidden=false;
    say('record','Enrollment ID\n'+rec.id+'\nRoute '+rec.route+'\nProof SHA-256\n'+rec.ref);
    if(!mismatch){accepted=rec;$('gate').disabled=false;$('legacy').hidden=rec.rev!==1}
  }catch(e){if(token===epoch)say('result',e.message,'error')}
  finally{if(token===epoch)$('verify').disabled=!proof}
};
$('role').onchange=()=>{++epoch;discard('private')};
$('words').oninput=()=>say('holderResult');
$('check').onclick=()=>{
  try{
    ensure(accepted,'Verify the record first.');
    ensure(accepted.rev===2||opening,'This 7.6 proof also needs the holder’s private check file.');
    ensure(checkHolder(accepted,$('role').value,$('words').value,accepted.rev===2?null:opening),'Card mismatch.');
    discard('private');say('holderResult','Holder '+$('role').value+' matched this record. Private inputs cleared.','good');
  }catch(e){say('holderResult',e.message,'error')}
};
$('wipe').onclick=clear;
function hide(){
  document.body.classList.add('covered');
  if(!$('cover').open)$('cover').showModal();
}
$('cover').oncancel=e=>e.preventDefault();
$('cover').onclose=()=>{if(document.body.classList.contains('covered'))hide()};
$('show').onclick=()=>{document.body.classList.remove('covered');$('cover').close()};
$('erase').onclick=()=>{clear();$('show').click()};
$('hide').onclick=hide;
document.addEventListener('visibilitychange',()=>{if(document.hidden)hide()});
window.addEventListener('pagehide',clear);
clear();
