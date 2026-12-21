// Only the explicit replacement controls below may replace an existing enrollment.
let pendingDemo=null;
function requestDemo(kind){
  const width=Number($('newWidth').value);
  const candidate={width,kind};
  if(!session)return replaceDemo(candidate);
  pendingDemo=candidate;
  const label={random:'a fresh random',fixed:'the public sequential',zero:'the public zero-entropy'}[kind];
  const routes=session.routes.length+' recovery route'+(session.routes.length===1?'':'s');
  $('replaceText').textContent='This removes your current '+countFor(session.width)+'-word mnemonic, '+routes+
    ', proofs and local inputs from this tab. You will start '+label+' '+countFor(width)+'-word demo. Files you saved stay on disk.';
  $('newPanel').hidden=true;$('replacePanel').hidden=false;
  $('popupTitle').textContent='Replace the current mnemonic?';
  $('keepDemo').focus();
}
function replaceDemo({width,kind}){
  const E=kind==='fixed'?fixedDemo>>BigInt(256-width):kind==='zero'?0n:undefined;
  reset(enroll(E,width,kind));
}
$('keepDemo').onclick=()=>{$('popup').close();pendingDemo=null};
$('acceptDemo').onclick=()=>{
  if(!pendingDemo||$('replacePanel').hidden||!$('popup').open)return;
  replaceDemo(pendingDemo);pendingDemo=null;
};
$('random').onclick=()=>requestDemo('random');
$('sequence').onclick=()=>requestDemo('fixed');
$('vector').onclick=()=>requestDemo('zero');
function routeFor(traces,width){
  if(!traces||session?.width!==width||session.E!==traces[0])return null;
  return session.routes.find(r=>r.A===traces[1]&&r.B===traces[2]);
}
function resumePair(traces,width,add=false){
  const pair=routeFor(traces,width);
  if(!pair||job)return;
  if(add&&session.routes.length<8){
    current=split(session).n;
    showRoute();
  }else if(pair.n!==current){
    current=pair.n;showRoute();
  }
  page('split');
}
function currentPoint(){
  return session&&pointState.v===session.E&&entropyWidth===session.width;
}
$('splitPoint').onclick=()=>{
  if(currentPoint()){
    const route=routeFor(pointState.traces,entropyWidth)||active();
    resumePair([session.E,route.A,route.B],session.width);return;
  }
  $('mapReplaceNote').textContent=session?
    'Replacing the demo removes your original '+countFor(session.width)+' words, all routes and private check files from this tab. This visible '+entropyWidth+'-bit value will become the new original. Treat it as public.':
    'This visible map value will become a public demo. Never fund it.';
  popup('map','Use this '+countFor(entropyWidth)+'-word example?');
  $('cancelMap').focus();
};
$('cancelMap').onclick=()=>$('popup').close();
$('confirmMap').onclick=()=>{
  if($('mapPanel').hidden||!$('popup').open)return;
  reset(enroll(pointState.v,entropyWidth,'map'));
};
