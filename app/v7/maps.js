// A coordinate is a BigInt and a width. The shared coordinate never implicitly
// creates an enrollment. The three-bit illustration runs independently.
const publicPoint=()=>({v:fixedDemo>>128n,width:128,source:'Example'});
let pointState=publicPoint(),mapKind='entropy',child=null,frame=null,wordVisible=false;
let pendingMap=false;
let byteIndex=15,entropyWidth=128,expanded=false,transferring=false;
const hexByte=x=>x.toString(16).padStart(2,'0').toUpperCase();
const activeEntropyWidth=()=>pointState.width<=128?128:256;
function mapAlert(msg=''){
  const el=$('mapWarning');el.textContent=msg;el.hidden=!msg;
}
function setExpanded(v){
  expanded=v;
  document.body.classList.toggle('wideMaps',v);
  $('mapsFull').textContent=v?'Exit':'Expand';
  $('mapsFull').setAttribute('aria-pressed',String(v));
  if(child)child.refresh();
}
function setKind(kind){
  mapKind=kind;
  all('[data-map]').forEach(el=>el.setAttribute('aria-pressed',String(el.dataset.map===kind)));
  const native=kind==='entropy';
  if(native&&expanded)setExpanded(false);
  $('mapsFull').hidden=native;
  $('frameBox').hidden=native;
  $('entropyBody').hidden=!native;
  document.body.classList.toggle('canvasMaps',!native&&view==='explore');
  height();
}
function height(){
  document.documentElement.style.setProperty('--space',Math.ceil(document.querySelector('header').getBoundingClientRect().height+$('explore').querySelector('.atlasTop').getBoundingClientRect().height+($('mapWarning').hidden?0:$('mapWarning').offsetHeight))+'px');
}
window.addEventListener('resize',height);
function hidePreview(){
  wordVisible=false;
  $('wordToggle').textContent='Reveal words';
  $('wordPreview').replaceChildren();
  $('editBox').hidden=true;$('numberInput').value='';
}
function disposeMaps(){
  child?.quiet();
  frame?.remove();child=null;frame=null;pendingMap=false;
  pointState=publicPoint();entropyWidth=128;byteIndex=15;
  hidePreview();mapAlert();setExpanded(false);setKind('entropy');
  for(const name of ['lattice','byteChips','checkBits','pointSource'])$(name).replaceChildren();
}
function takeSelection(){
  if(!child||pendingMap||!['key','tri'].includes(mapKind))return;
  const s=child.selected();
  if(!s)return;
  if(s.traces&&s.v!==pointState.v){
    const i=s.traces.indexOf(s.v);
    pointState={v:s.v,width:s.width,source:'Mnemonic split · '+['E','A','B'][i],pair:s.traces.filter((_,j)=>j!==i),traces:s.traces};
    return;
  }
  if(s.v!==pointState.v||(s.kind==='tri'&&s.width!==pointState.width)){
    const width=s.width??(s.v<(1n<<BigInt(pointState.width))?pointState.width:256);
    pointState={v:s.v,width,source:s.kind==='tri'?'XOR trace':'Raw scalar'};
  }
}
function leaveMaps(){
  takeSelection();child?.quiet();setExpanded(false);hidePreview();
  document.body.classList.remove('canvasMaps');
}
function enterMaps(){
  if(mapKind==='entropy')return displayMap('entropy');
  setKind(mapKind);
  if(child&&pendingMap)displayMap(mapKind);
  else child?.refresh();
}
function navigate(kind){
  takeSelection();
  displayMap(kind);
}
function displayMap(kind){
  mapAlert();
  const {v,width,pair}=pointState;
  if(kind==='key'&&(v===0n||v>=NN)){
    mapAlert('The selected integer is outside the Bitcoin private-key range. The selection is unchanged. Choose a value from 1 through n − 1.');
    height();$('mapWarning').scrollIntoView({block:'nearest'});return;
  }
  if(kind==='entropy'){
    child?.quiet();
    const w=activeEntropyWidth();
    if(w!==entropyWidth)byteIndex=w/8-1;
    entropyWidth=w;
    setKind(kind);paint();return;
  }
  hidePreview();hideBits();
  if(!frame){
    pendingMap=true;
    setKind(kind);
    const f=node('iframe');
    frame=f;f.title='Interactive Bitcoin key, XOR triplet and Fano maps';
    f.onload=()=>{
      if(frame!==f)return;
      try{
        child=f.contentWindow.v7map;
        if(!child)throw Error('No map controller');
        child.attach({navigate,notify(k){if(!transferring&&frame===f){mapAlert();setKind(k)}},
          exit(){if(expanded)setExpanded(false)}});
        if(mapKind!=='entropy'&&view==='explore')displayMap(mapKind);
      }catch(err){
        f.remove();child=frame=null;
        setKind('entropy');paint();mapAlert('Could not start the embedded maps. Open the downloaded HTML directly in a current browser.');
      }
    };
    f.srcdoc=classicSource;
    $('frameBox').replaceChildren(f);
    return;
  }
  if(!child){setKind(kind);return;}
  pendingMap=false;
  const old=mapKind;
  setKind(kind);
  transferring=true;
  try{
    if(!child.go(kind,v,width,pair,pointState.traces)){
      setKind(old);mapAlert('The tour is stopping. Select the map again when it finishes.');
    }else if(view==='explore')frame.focus({preventScroll:true});
  }finally{transferring=false}
}
all('[data-map]').forEach(b=>b.onclick=()=>{navigate(b.dataset.map);window.scrollTo(0,0)});
$('mapsFull').onclick=()=>setExpanded(!expanded);
window.addEventListener('keydown',e=>{
  if(view!=='explore'||e.target.closest?.('input,textarea,select,dialog')||e.ctrlKey||e.altKey||e.metaKey)return;
  if(e.key==='Escape'&&expanded)setExpanded(false);
  const to=({1:'key',2:'tri',3:'fano',4:'entropy'})[e.key];if(to)navigate(to);
});
function traceDemo(role,triplet){
  if(!active())return;
  const {A,B}=active(),E=session.E;
  const pair=role==='E'?[A,B]:role==='A'?[B,E]:[A,E];
  if(view!=='explore')page('explore');
  pointState={v:({A,B,E})[role],width:session.width,source:'Route '+current+' · '+role,pair,traces:[E,A,B]};
  hidePreview();byteIndex=session.width/8-1;
  displayMap(triplet?'tri':'entropy');window.scrollTo(0,0);
}
$('pairTrace').onclick=()=>traceDemo('E',true);
all('[data-point]').forEach(b=>b.onclick=()=>traceDemo(b.dataset.point,false));
$('smallTrace').onclick=()=>{
  pointState={...toyPair,source:'Four-bit pair'};
  displayMap('tri');window.scrollTo(0,0);
};
$('splitPoint').onclick=()=>popup('map','Split '+countFor(entropyWidth)+' demo words?');
$('confirmMap').onclick=()=>reset(enroll(pointState.v,entropyWidth,'map'));
function pickWidth(width){
  if(pointState.v>=1n<<BigInt(width)){
    mapAlert('This value requires more than 128 bits. Choose a smaller point first. No bits were discarded.');
    $('mapWarning').scrollIntoView({block:'nearest'});return;
  }
  mapAlert();
  if(width!==entropyWidth){
    pointState={v:pointState.v,width,source:'Resized example'};
    byteIndex=width/8-1;entropyWidth=width;hidePreview();
  }
  paint();
}
$('w128').onclick=()=>pickWidth(128);
$('w256').onclick=()=>pickWidth(256);
function selectNumber(v){
  mapAlert();$('editBox').hidden=true;$('numberInput').value='';pointState={v,width:entropyWidth,source:'Map point'};paint();
}
$('shuffle').onclick=()=>{hidePreview();selectNumber(fresh(entropyWidth))};
$('editValue').onclick=()=>{
  $('editBox').hidden=!$('editBox').hidden;
  if(!$('editBox').hidden){$('numberInput').value='0x'+pointState.v.toString(16);$('numberInput').select();}
};
$('numberInput').onkeydown=e=>{if(e.key==='Enter')$('locate').click()};
$('cancelEdit').onclick=()=>{hidePreview();paint()};
$('locate').onclick=()=>{
  const s=$('numberInput').value.trim();
  if(!/^(?:0x[\da-f]{1,64}|\d{1,78})$/i.test(s)){
    mapAlert('Enter a nonnegative integer in decimal or hexadecimal.');return;
  }
  const v=BigInt(s);
  if(v>=1n<<256n){mapAlert('That integer needs more than 256 bits.');return;}
  if(v>=1n<<128n){entropyWidth=256;byteIndex=31;}
  hidePreview();selectNumber(v);
};
function byteJump(i){
  byteIndex=i;
  paint();
}
$('prior').onclick=()=>byteJump(byteIndex-1);
$('next').onclick=()=>byteJump(byteIndex+1);
$('wordToggle').onclick=()=>{wordVisible=!wordVisible;paintPhrase()};
function paintPhrase(){
  const phrase=encode(pointState.v,entropyWidth);
  $('wordToggle').textContent=wordVisible?'Hide words':'Reveal words';
  $('wordPreview').replaceChildren(...phrase.map((s,i)=>{
    const hot=i===phrase.length-1||(11*i<8*(byteIndex+1)&&11*(i+1)>8*byteIndex);
    const tag=node('div',undefined,hot?'affected':'');
    tag.append(node('small',String(i+1).padStart(2,'0')),wordVisible?s:'••••');
    return tag;
  }));
}
function paint(){
  const width=entropyWidth, len=width/8, bytes=payload(pointState.v,width);
  const at=bytes[byteIndex],scale=width===128?15:255;
  $('pointSource').textContent=pointState.source;
  setPressed('w128',width===128);setPressed('w256',width===256);
  $('prior').disabled=byteIndex===0;$('next').disabled=byteIndex===len-1;
  $('whichByte').textContent='Byte '+(byteIndex+1)+' of '+len+'  ·  '+hexByte(at);
  $('checkRange').textContent='00 – '+hexByte(scale);
  $('checkBits').textContent=checksum(pointState.v,width).toString(2).padStart(width/32,'0');
  $('byteChips').replaceChildren(...Array.from(bytes,(b,i)=>{
    const e=node('button',hexByte(b));
    e.setAttribute('aria-label','Byte '+(i+1)+' · '+hexByte(b));
    e.setAttribute('aria-pressed',String(i===byteIndex));
    e.onclick=()=>{byteJump(i);$('byteChips').children[i].focus({preventScroll:true})};
    return e;
  }));
  const cells=[];
  const edit=(i,key=false)=>{
    const v=payload(pointState.v,width);
    v[byteIndex]=i;
    selectNumber(numOf(v));
    if(key)$('lattice').querySelector('[aria-pressed=true]').focus({preventScroll:true});
  };
  for(let r=-1;r<16;r++)for(let c=-1;c<16;c++){
    if(r===-1||c===-1){
      const x=Math.max(r,c);
      cells.push(node('span',x<0?'':x.toString(16).toUpperCase(),(r===-1?at%16:at>>4)===x?'axis':''));
      continue;
    }
    const i=r*16+c, e=node('button');
    bytes[byteIndex]=i;
    const cs=sha256(bytes)[0]>>>(8-width/32);
    e.style.setProperty('--tone',String(cs/scale));e.tabIndex=i===at?0:-1;
    e.title=hexByte(i)+' · checksum '+hexByte(cs);
    e.setAttribute('aria-label',e.title);e.setAttribute('aria-pressed',String(i===at));
    e.onclick=()=>edit(i,true);
    e.onkeydown=event=>{
      const step=({ArrowRight:1,ArrowLeft:-1,ArrowUp:-16,ArrowDown:16})[event.key];
      if(step){event.preventDefault();edit((i+step+256)%256,true)}
    };
    cells.push(e);
  }
  $('lattice').replaceChildren(...cells);
  paintPhrase();
}
document.addEventListener('visibilitychange',()=>{
  if(!document.hidden&&view==='explore'&&mapKind==='entropy')paintPhrase();
});
mapFour(5);loss();
try{reset(enroll(undefined,128));page('explore')}catch(e){reset(null);showError(e)}
