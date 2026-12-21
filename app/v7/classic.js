  // Scoped to the original v6.1 document. Direct same-origin calls, no external messaging.
  let owner=null;
  $("engineson").checked=false;
  const subtitle=document.createElement('div');
  subtitle.id='v7hint';
  $('side').querySelector('h1').after(subtitle);
  function title(){
    $('mapLabel7').textContent=({key:'Bitcoin Key Map',tri:'XOR Triplet Map',fano:'Fano plane'})[VIEW];
    subtitle.textContent=VIEW==='key'?'A map number is used directly as a scalar here. Wallet derivation from words is in Recover.':
      VIEW==='tri'?'Trace any value through its unordered triples. Use the page controls to inspect pairs.':
      'Seven nonzero points, seven lines. This three-bit example has its own selection.';
  }
  function quiet(){
    if(playing)$('play').click();
    stopDive();
    if(touring)$('xtour').click();
    if(TOUR.running)TOUR.stop();
    document.body.classList.remove('nav');
  }
  function selected(){
    if(workspace!=='map')return null;
    if(VIEW==='key')return {v:mainKey(),kind:'key'};
    if(VIEW==='tri' && TRI.selected!==null)return {v:TRI.selected,kind:'tri',width:TRI.n,traces:TRI.mnemonic};
    return null;
  }
  window.v7map={
    attach(api){owner=api},
    quiet,selected,cell:()=>TRI.cell,toKey:()=>owner?.navigate('key'),
    refresh(){window.dispatchEvent(new Event('resize'))},
    go(kind,v,width,pair,traces){
      if(TOUR.running){TOUR.stop();return false;}
      quiet();
      if(kind==='classic'){
        document.body.classList.remove('mapped');show('guide',false);return true;
      }
      document.body.classList.add('mapped');
      show('map',false);
      setView(kind);title();
      if(kind==='key'){
        if(v<=0n||v>=NN)throw Error('Invalid scalar.');
        resize();
        if(mainKey()!==v){
          setKey(v,{centre:true});
          setDepth(Math.min(maxDepth(),readableDepth()));centreOn(v);
        }
        schedule();
      }else if(kind==='tri'){
        TRI.show();
        TRI.focusNumber(v,width,pair,traces);
      }else FANO.redraw();
      $('side').scrollTop=0;
      window.dispatchEvent(new Event('resize'));
      return true;
    }
  };
  window.mapModeChanged=()=>{title();if(owner&&workspace==='map')owner.notify(VIEW)};
  window.labModeChanged=name=>{if(owner)owner.notify(name==='map'?VIEW:'classic')};
  // Hand the three original view shortcuts to the shared selection controller.
  window.addEventListener('keydown',event=>{
    if(!owner||workspace!=='map'||TOUR.running||event.defaultPrevented||event.ctrlKey||event.altKey||event.metaKey||
       event.target.closest?.('input,textarea,select,dialog'))return;
    if(event.key==='Escape')owner.exit();
    const dest={'1':'key','2':'tri','3':'fano','4':'entropy'}[event.key];
    if(dest){event.stopImmediatePropagation();event.preventDefault();owner.navigate(dest)}
  },true);
  document.querySelectorAll('.vbtn').forEach(b=>b.onclick=()=>owner?.navigate(b.dataset.v));
  document.body.classList.add('mapped');title();
  const toggleScale=document.createElement('button');
  toggleScale.id='toggleScale';
  function scaleVisible(on){
    document.body.classList.toggle('cleanScale',!on);
    toggleScale.textContent=on?'Hide scale':'Show scale';
    toggleScale.setAttribute('aria-pressed',String(on));
  }
  toggleScale.onclick=()=>scaleVisible(document.body.classList.contains('cleanScale'));
  $('stage').append(toggleScale);
  scaleVisible(!narrow());
