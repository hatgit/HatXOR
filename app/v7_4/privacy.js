// Keep the cover on top even when a native cancel ignores preventDefault
// or a background operation opens another modal. Retain the underlying dialog.
const covered=()=>document.documentElement.classList.contains('screenHidden');
function restoreCover(raise=false){
  if(!covered())return;
  if(raise&&cover.open)cover.close();
  if(!cover.open)cover.showModal();
  $('uncover').focus();
}
cover.oncancel=e=>e.preventDefault();
cover.addEventListener('close',()=>restoreCover());
window.addEventListener('keydown',e=>{
  if(covered()&&e.key==='Escape'){
    e.preventDefault();e.stopImmediatePropagation();
  }
},true);
new MutationObserver(records=>{
  if(!covered())return;
  const raised=records.some(({target})=>target!==cover&&target.tagName==='DIALOG'&&target.open);
  if(raised||!cover.open)restoreCover(raised);
}).observe(document.body,{subtree:true,attributes:true,attributeFilter:['open']});
$('uncover').onclick=()=>{
  document.documentElement.classList.remove('screenHidden');
  erased=false;cover.close();
};

// Browsers do not identify the cause of visibilitychange. Allow only the
// first hide immediately following a native UI request. Never exempt pagehide.
let nativeUntil=0;
function expectNative(){nativeUntil=performance.now()+2000}
function finishNative(){nativeUntil=0}
function watchNative(win){
  win.addEventListener('click',e=>{
    if(e.target.closest?.('input[type=file],a[download]')||e.target.closest?.('a')?.download)expectNative();
    else finishNative();
  },true);
  for(const type of ['change','cancel'])win.addEventListener(type,e=>{
    if(e.target.matches?.('input[type=file]'))finishNative();
  },true);
  win.addEventListener('beforeprint',expectNative);
  win.addEventListener('afterprint',finishNative);
}
watchNative(window);
document.addEventListener('visibilitychange',()=>{
  const native=performance.now()<nativeUntil;
  finishNative();
  if(document.hidden)showCover(away==='erase'&&!native);
});
window.addEventListener('pagehide',event=>{
  finishNative();
  if(event.persisted)showCover(away==='erase');
});
