all('[data-wcard]').forEach(b=>b.onclick=()=>{
  if(!lesson?.r)return;
  if(b.dataset.wcard==='E'&&b.dataset.armed!=='1'){
    b.dataset.armed='1';b.textContent='Show original words anyway';
    $('wizardNotice').textContent='The original words bypass both shares. Save or print them only if you mean to keep an unsplit copy, and never in the same place as a share.';
    return;
  }
  disarmOriginal();
  showCard(b.dataset.wcard,lesson.s,lesson.r);
});
