// Track only display categories. No form text, imported JSON, timestamps or identifiers enter downloads.
let sources={}, observed={}, separate=null, roleView='', localInputs={}, addressExample=false;
const now=()=>performance.now();
function stamp(key,source){
  sources[key]=source;observed[key]=now();
}
function reviewMode(mode){
  roleView=mode;
  const onlyPublic=mode==='audit';
  $('holder').closest('article').hidden=onlyPublic;
  $('holder').querySelector('details').open=mode==='holder';
  $('verify').classList.toggle('publicOnly',onlyPublic);
  $('reviewHeading').textContent=onlyPublic?'Audit a backup':mode==='holder'?'Check my share':'Verify a split';
  $('reviewHint').textContent=onlyPublic?'Use the public JSON. Compare both expectations with a trusted record obtained separately.':
    mode==='holder'?'Verify the public JSON, then select your role and check one card with its matching file.':'Check the public statement, then let each holder check one private copy.';
}
function task(id,mode=''){
  if(id==='verify')reviewMode(mode||(!session&&location.hash==='#reviewer'?'audit':''));
  page(id);
  if(mode==='holder'&&verified)$('role').focus();
}
$('auditTask').onclick=()=>task('verify','audit');
$('holderTask').onclick=()=>task('verify','holder');
$('rehearseTask').onclick=()=>task('recover');
$('createTask').onclick=()=>{
  if(!session){$('restart').click();return}
  task('split');
};
function statusRows(){
  return Object.entries(checks).map(([key,name])=>{
    const value=evidence[key];
    let status='Unconfirmed';
    if(value===false)status=key==='proof'?'Rejected':key==='A'||key==='B'?'Check failed':'Mismatch';
    if(value===true)status=key==='proof'?'Verified':
      sources[key]==='Session reference'?'Local match':
      sources[key]==='Demo card'||sources[key]==='Wizard demo'?'Demo match':'Matched';
    return {key,name,status,source:value==null?'':sources[key]||'Local check'};
  });
}
function snapshot(){
  return {format:'hatxor-observations-1',scope:'Unsigned local observations. No proof of custody, wallet ownership or independent sourcing.',
    demoPreparation:raw&&raw!==active()?.proof?null:preparationStatus(),checks:statusRows(),separateRehearsal:separate};
}
function guidance(){
  if(evidence.proof===false)return 'Proof rejected. Check the public file and its format before continuing.';
  if(evidence.target===false||evidence.route===false)return 'Stop here. Resolve the enrollment or route mismatch with the sender.';
  if(['A','B'].some(k=>evidence[k]===false))return 'Check the role, words and private file against the same record.';
  if(evidence.address===false||evidence.recovery===false)return 'Review the pair, passphrase, network and path before relying on this backup.';
  if(separate?.words==='failed'||separate?.original==='mismatch'||separate?.address==='mismatch')return 'The separate rehearsal needs attention. Review its inputs in Recover.';
  if(!evidence.proof)return raw?'Verify the loaded public proof to begin.':'Create a proof in Split or open a public JSON in Audit.';
  if(!evidence.target||!evidence.route)return 'Enter a separately recorded ID and route in Verify, then verify again.';
  if(!evidence.A||!evidence.B)return 'Each holder checks their own copy privately. Results from other devices stay there.';
  if(!evidence.recovery)return 'Rehearse this route only where both cards can safely be brought together.';
  if(!evidence.address)return 'Compare a separately recorded wallet address during recovery.';
  return 'All listed checks matched locally. Confirm the source of your references and the availability of the stored copies separately.';
}
function drawHome(){
  drawPack();
  $('demoBadge').textContent=session?countFor(session.width)+' words · Demo route '+current:'No local demo';
  $('recordSource').textContent=raw?(raw===active()?.proof?'Current demo record':'External record · separate from the demo'):'No public proof loaded';
  const lines=statusRows().map(({key,name,status,source})=>{
    const row=node('div'),label=node('span',name);
    if(source){
      const age=Math.max(0,Math.floor((now()-observed[key])/60000));
      label.append(node('small',source+' · '+(age?age+' min ago':'just checked')));
    }
    row.append(label,node('strong',status,evidence[key]===true?'ok':evidence[key]===false?'bad':''));
    return row;
  });
  $('observations').replaceChildren(...lines);
  $('otherRun').hidden=!separate;
  $('otherRun').textContent=separate?'Separate rehearsal · No link to the public proof. Word checks '+separate.words+'. Original '+separate.original+'. Address '+separate.address+'.':'';
  $('nextCheck').textContent=guidance();
  $('saveReport').disabled=!session&&!separate&&!Object.values(evidence).some(v=>v!=null);
}
$('saveReport').onclick=()=>download(JSON.stringify(snapshot(),null,2),'hatxor-local-report.json');
function proofError(e){
  evidence.proof=false;stamp('proof','Public file');paintChecks();
  report('proofResult',e.message,'bad');
}
function failedCard(e){
  recordHolder($('role').value,false,'Card check');
  report('holderResult',e.message,'bad');
}
function markRehearsal(credited,match,address,walletError){
  if(credited){separate=null;return}
  const verdict=v=>v==null?'unconfirmed':v?'matched':'mismatch';
  separate={words:'passed',original:verdict(match),address:walletError?'unavailable':verdict(address)};
}
$('expectedAddress').addEventListener('input',()=>{addressExample=false});
$('holderWords').addEventListener('input',()=>recordHolder($('role').value,null));
$('opening').addEventListener('change',()=>recordHolder($('role').value,null));
$('taskReport').onclick=()=>page('home');
// Download requests are local UI events. No access to the user's filesystem.
const requests=new WeakMap();
function requested(route,key){
  if(!route)return;
  if(!requests.has(route))requests.set(route,new Set());
  requests.get(route).add(key);drawPack();
}
function preparationStatus(){
  const route=active();
  if(!route)return null;
  const hasProof=!!route.proof;
  const list=['A words','B words'];
  if(hasProof||verifiable)list.push('Public proof','A check file','B check file');
  return {proof:hasProof?'created':verifiable?'pending':'optional',
    files:list.map(item=>({item,requested:requests.get(route)?.has(item)===true}))};
}
function drawPack(){
  const p=preparationStatus();
  $('packHelp').textContent=p?.proof==='optional'?'Save each holder’s words separately. Seed XOR has no check files.':'Open each card separately for its words and private check file. Save the public proof once. Keep each holder’s files separate.';
  $('pack').hidden=!p;
  $('packList').replaceChildren(...(p?.files||[]).map(({item,requested})=>
    node('li',item+' · '+(requested?'requested':'pending'),requested?'ok':'')));
}
for(const id of ['savePDF','saveWords','receipt']){
  $(id).addEventListener('click',()=>{
    if(!visibleCard()||!card.route||!session||session.label!==card.set)return;
    if(id==='receipt'&&!card.receipt)return;
    requested(session.routes[card.route-1],card.role+(id==='receipt'?' check file':' words'));
  });
}
$('save').addEventListener('click',()=>{if(active()?.proof)requested(active(),'Public proof')});
$('download').addEventListener('click',()=>{
  if(raw&&active()?.proof===raw)requested(active(),'Public proof');
});
