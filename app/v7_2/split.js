function splitFromMap(mode){
  if(VIEW!=='tri')return splitKey();
  const p=TRI.readForSplit();
  if(p===null)return;
  if(SH.mode!==mode){
    SH.prev=null;
    SH.mode=mode;
    document.querySelectorAll('.smode').forEach(b=>b.classList.toggle('on',b.dataset.m===mode));
  }
  if(mainKey()!==p)setKey(p,{centre:true});
  if(!splitKey())return;
  $('t_keymsg').textContent='';
  if(mode==='xor'){
    TRI.showSplit(SH.P,SH.K,SH.X0,'P',true);
    $('traceTarget').textContent='Split complete. The outlined cell contains your P and both XOR shares.';
  }else{
    TRI.traceValue(p);
    $('traceTarget').textContent='Additive split complete for the traced P.';
  }
  $('split').focus({preventScroll:true});
  $('shares').scrollIntoView({block:'start'});
}
document.querySelectorAll('.smode').forEach(b=>b.onclick=()=>{
  const had=SH.K!==null;
  if(had&&VIEW==='tri')return splitFromMap(b.dataset.m);
  document.querySelectorAll('.smode').forEach(o=>o.classList.toggle('on',o===b));
  SH.mode=b.dataset.m;SH.prev=null;
  if(had)splitKey();else renderShares();
});
$('split').onclick=()=>splitFromMap(SH.mode);
$('t_split').onclick=()=>splitFromMap('xor');
