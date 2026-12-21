// Run known-answer tests on public data only. They never read or replace the user's route.
let coreChecksOK=true;
async function startupChecks(){
  const checks=[
    ['Browser random source',()=>{
      if(!globalThis.crypto)return false;
      const bytes=new Uint8Array(32);
      try{return secureFill(bytes)===bytes}
      finally{bytes.fill(0)}
    }],
    ['SHA-256 · known digest',()=>hashText('abc')==='ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad'],
    ['BIP39 · 12 and 24 words',()=>[[128,'about'],[256,'art']].every(([w,end])=>{
      const text='abandon '.repeat(w===128?11:23)+end;
      return words(0n,w)===text&&decode(text,w)===0n;
    })],
    ['Invalid checksum rejected',()=>{
      try{parseWords('abandon '.repeat(12));return false}
      catch(e){return e.message.includes('Checksum mismatch')}
    }],
    ['XOR recovery · both lengths',()=>[128,256].every(width=>{
      const original=5n,mask=(1n<<BigInt(width))-1n;
      const recovered=recover(words(mask,width),words(mask^original,width));
      return recovered.width===width&&recovered.E===original;
    })],
    ['BIP84 · published address',async()=>await wallet('abandon '.repeat(11)+'about','','bc','84',tutorialPath)===published84]
  ];
  const panel=$('startupChecks'),button=$('safety');
  const rows=checks.map(([label])=>{
    const row=node('div',undefined,'testRow'),status=node('b','Checking');
    row.append(node('span',label),status);panel.append(row);return status;
  });
  let passed=0,failed=0;
  function summary(){
    const pending=passed+failed<checks.length;
    const state=failed?'failed':pending?'pending':'passed';
    const text=passed+' of '+checks.length+' passed'+(failed?' · '+failed+' failed':pending?' · checking':'');
    $('startupStatus').textContent=text;
    button.dataset.result=state;button.title='Startup checks · '+text;
    button.setAttribute('aria-label','Safety · '+text);
    $('safetyMark').textContent=failed?'!':pending?'…':'✓';
    $('startupAdvice').hidden=!failed;
  }
  summary();
  for(const [i,[,test]] of checks.entries()){
    let ok=false;
    try{
      const result=test();
      ok=(result instanceof Promise?await result:result)===true;
    }catch{}
    if(ok)passed++;
    else{
      failed++;
      if(i<checks.length-1)coreChecksOK=false;
    }
    rows[i].className=ok?'passed':'failed';rows[i].textContent=ok?'Pass':'Fail';
    summary();
  }
}
window.addEventListener('beforeunload',event=>{
  if(!session&&!lesson?.r&&!restored&&!$('typedA').value&&!$('typedB').value)return;
  event.preventDefault();event.returnValue=true;
});
startupChecks();
