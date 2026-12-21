// Read the visible input at the instant of a trace or a split. A pending
  // edit must never fall back to the key from another map.
  function readNumber(){
    const s=$('t_key').value.trim().toLowerCase().replace(/[\s_:,]/g,'');
    const fmt=$('t_keyfmt').value;
    if(!s)return {error:'Paste a disposable number in Trace a number first.'};
    if(s.length>258)return {error:'Use a number of at most 256 bits.'};
    const hex64=/^[0-9a-f]{64}$/.test(s);
    let radix=fmt,body=s;
    if(s.startsWith('0x')){radix='hex';body=s.slice(2)}
    else if(s.startsWith('0b')&&fmt!=='hex'&&!(fmt==='auto'&&hex64)){radix='bin';body=s.slice(2)}
    else if(fmt==='auto'){
      radix=hex64||/[a-f]/.test(s)?'hex':s.length===256&&/^[01]+$/.test(s)?'bin':'dec';
    }
    const ok={hex:/^[0-9a-f]+$/,dec:/^\d+$/,bin:/^[01]+$/}[radix];
    if(!ok||!ok.test(body))return {error:'Check the number and input format. Use 0x for hex or 0b for binary.'};
    const value=BigInt(({hex:'0x',bin:'0b',dec:''})[radix]+body);
    if(value>=1n<<256n)return {error:'That number exceeds 256 bits. No bits were discarded.'};
    const width=(radix==='hex'&&body.length===64)||(radix==='bin'&&body.length===256)?256:Math.max(n,bitLen(value));
    return {value,width,radix};
  }
  function preview(){
    const {value,error,radix}=readNumber();
    const label=$('traceTarget');
    const valid=!error&&validKey(value);
    label.textContent=valid?'Next split uses P = 0x'+shortHex(value)+' · '+radix.toUpperCase():
      error||'Map point only. Splitting needs a scalar from 1 through n − 1.';
    $('t_split').disabled=!valid;
    $('traceHint').textContent=label.textContent;
  }
  function readForSplit(){
    const {value,error}=readNumber();
    if(error||!validKey(value)){
      $('smsg').textContent=$('t_keymsg').textContent=error||'P must be from 1 through n − 1. The previous split is unchanged.';
      return null;
    }
    return value;
  }
  function traceInput(){
    const {value,width,error}=readNumber();
    if(error){$('t_keymsg').textContent=error;return false}
    if(n!==width)setN(width,true);
    $('t_keymsg').textContent='';
    setKey(value,{fly:true,role:roleOf(value)});
    return true;
  }
  for(const id of ['t_key','t_keyfmt'])$(id).addEventListener('input',()=>{
    $('t_keymsg').textContent='';$('smsg').textContent='';preview();
  });
  $('t_keyfmt').addEventListener('change',preview);
