// Embedded verbatim in both documents. Public fixtures never serve as a fallback.
function randomFailure(){
  const message='Secure randomness failed. Stop this demo. Discard its results and reopen in a trusted browser.';
  if(typeof document!=='undefined'&&!document.getElementById('rngStop')){
    const box=document.createElement('dialog');
    box.id='rngStop';
    box.setAttribute('role','alertdialog');
    box.textContent=message;
    box.style.cssText='max-width:min(380px,90vw);padding:24px;background:white;color:#942e1d;border:2px solid;border-radius:14px;line-height:1.6';
    box.oncancel=e=>e.preventDefault();
    document.body.append(box);
    box.showModal();
  }
  throw Error(message);
}
function secureFill(bytes){
  try{
    if(globalThis.crypto.getRandomValues(bytes)===bytes)return bytes;
  }catch{}
  return randomFailure();
}
function secureBelow(limit){
  if(limit<1n)throw RangeError('Empty sampling range.');
  if(limit===1n)return 0n;
  const bits=(limit-1n).toString(2).length;
  const buf=new Uint8Array(Math.ceil(bits/8));
  for(let i=0;i<64;i++){
    secureFill(buf);
    buf[0]&=255>>>(buf.length*8-bits);
    const value=numOf(buf);
    if(value<limit)return value;
  }
  return randomFailure();
}
function randomKey(){
  for(let i=0;i<64;i++){
    const x=numOf(secureFill(new Uint8Array(32)));
    if(x>0n&&x<NN)return x;
  }
  return randomFailure();
}
