function linkedPair(){
    if(!trace7||readNumber().value!==K)return null;
    const values=trace7.map(t=>t.v);
    return window.v7map?.pairInfo(values,n);
  }
  function resume(add=false){
    if(!linkedPair())return false;
    window.v7map.returnPair(trace7.map(t=>t.v),n,add);
    return true;
  }
  $('pairBack').onclick=()=>resume();
  $('pairAdd').onclick=()=>resume(true);
  function preview(){
    const {value,error,radix,width}=readNumber();
    const linked=linkedPair();
    const label=$('traceTarget');
    document.body.classList.toggle('pairMode',!!linked);
    $('t_split').textContent=linked?'Back to mnemonic split':'Split P with XOR';
    if(linked){
      const hex=trace7[0].v.toString(16).padStart(n/4,'0');
      const short=hex.slice(0,6)+'…'+hex.slice(-10);
      const name='Route '+linked.number+' · '+n+' bits · '+(n===128?12:24)+' words';
      $('pairTitle').textContent=name;
      $('pairOriginal').textContent='A ⊕ B = E · 0x'+short;
      $('pairAdd').disabled=linked.full;
      $('pairAdd').textContent=linked.full?'8 routes saved in this tab':'Add XOR route for E';
      $('traceHint').textContent=name+'. '+(value===trace7[0].v?'Tracing the original E.':'Inspecting a share. E stays the original.');
      label.textContent='';
      $('t_split').disabled=false;
      return;
    }
    const valid=!error&&validKey(value);
    const hex=valid?value.toString(16).padStart(Math.ceil(width/4),'0'):'';
    const copy=hex.length>18?hex.slice(0,6)+'…'+hex.slice(-10):hex;
    label.textContent=valid?'Next key split uses P = 0x'+copy+' · '+radix.toUpperCase()+'. Your mnemonic stays unchanged.':
      error||'Map point only. Splitting needs a scalar from 1 through n − 1.';
    $('t_split').disabled=!valid;
    $('traceHint').textContent=label.textContent;
  }
