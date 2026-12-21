// ZIP store method. Input names are fixed ASCII, never supplied by the user.
function storeZip(files){
  const bytes=(...seq)=>new Uint8Array(seq),u16=x=>bytes(x,x>>>8),u32=x=>bytes(x,x>>>8,x>>>16,x>>>24);
  let offset=0,size=0;
  const body=[],central=[];
  for(const [filename,data] of Object.entries(files)){
    const name=TE.encode(filename),value=TE.encode(data+'\n');
    let crc=-1;
    for(const b of value){
      crc^=b;
      for(let i=0;i<8;i++)crc=(crc>>>1)^((crc&1)?0xedb88320:0);
    }
    const meta=bcat(u16(20),u16(0),u16(0),u16(0),u16(33),u32(~crc),u32(value.length),u32(value.length),u16(name.length),u16(0));
    const head=bcat(u32(0x04034b50),meta,name);
    const row=bcat(u32(0x02014b50),u16(20),meta,u16(0),u16(0),u16(0),u32(0),u32(offset),name);
    body.push(head,value);central.push(row);
    offset+=head.length+value.length;size+=row.length;
  }
  const n=central.length;
  return new Blob([...body,...central,u32(0x06054b50),u32(0),u16(n),u16(n),u32(size),u32(offset),u16(0)],{type:'application/zip'});
}
function makeKit(s,r,kind){
  ensure(r?.proof&&s.routes[r.n-1]===r,'Create a proof for this route first.');
  const rec=unpack(r.proof);
  ensure(rec.id===s.id&&rec.route===r.n&&rec.width===s.width,'Route or enrollment changed.');
  const files={},label='HatXOR research demo · Route '+r.n+' · '+countFor(s.width)+' words\n';
  if(kind==='A'||kind==='B'){
    const phrase=words(r[kind],s.width),file=privateFile(r,kind);
    ensure(checkHolder(rec,kind,phrase,file),'Card check failed.');
    files['Share-'+kind+'.txt']=phrase;
    files['Private-check-'+kind+'.json']=file;
    files['Read-me.txt']=label+'PRIVATE · Holder '+kind+' only. Unencrypted. Keep apart from the other holder.\nUse the matching public proof, expected ID and route obtained separately in HatXOR Verify. Select holder '+kind+' and check this card with the private JSON. Recovery needs both cards. Never fund or import these demo words into a wallet.';
  }else if(kind==='reviewer'){
    files['Public-proof.json']=r.proof;
    files['Read-me.txt']=label+'Open a trusted offline copy of HatXOR Verify. Load the public JSON and compare the enrollment ID and route obtained separately from the owner. The proof establishes a committed XOR relation only. The record can link routes. Never request either card.';
  }else{
    ensure(kind==='owner','Unknown package.');
    files['Enrollment.json']=JSON.stringify({format:'hatxor-enrollment-1',enrollment:s.id,route:r.n,wordCount:countFor(s.width),proofSHA256:rec.ref},null,2);
    files['Recovery.txt']=label+'PRIVATE METADATA · Keep this enrollment reference separately from the public proof. Authenticate it to the reviewer and holders. Record the wallet network, type, path and an independently obtained address separately. Preserve any passphrase securely.\nTo rehearse, bring both matching demo cards to a trusted offline environment. In Recover select Type demo words and enter the two cards. Set wallet options and compare the separately recorded address. Verify alone cannot establish wallet recovery.';
  }
  return files;
}
let kitRole='',frames=[],position=0;
function clearTransfer(){
  frames=[];position=0;kitRole='';
  $('qrImage').width=1;$('qrImage').height=1;
  $('qrView').hidden=$('kitConfirm').hidden=true;
  $('kitNote').textContent=$('partText').textContent=$('kitWarning').textContent='';
}
function renderPart(){
  const code=qrCore.make(frames[position]),matrix=code.modules,c=$('qrImage'),scale=8;
  c.width=c.height=(matrix.size+8)*scale;
  const ctx=c.getContext('2d');
  ctx.fillStyle='#fff';ctx.fillRect(0,0,c.width,c.height);ctx.fillStyle='#000';
  matrix.data.forEach((bit,i)=>{if(bit)ctx.fillRect((4+i%matrix.size)*scale,(4+Math.floor(i/matrix.size))*scale,scale,scale)});
  $('partText').textContent=(kitRole==='reviewer'?'Public proof':'Private check '+kitRole)+' · '+(position+1)+' of '+frames.length;
  $('prevPart').disabled=!position;$('nextPart').disabled=position+1===frames.length;
  $('qrView').hidden=false;
}
function executeKit(kind,qr){
  const r=active();
  try{
    const files=makeKit(session,r,kind);
    if(qr){
      kitRole=kind;
      const pub=kind==='reviewer';
      frames=framesFor(pub?'P':kind,files[pub?'Public-proof.json':'Private-check-'+kind+'.json']);
      renderPart();
    }else{
      const name='HatXOR-'+kind+'-'+labelOf(session)+'-route-'+r.n+'.zip';
      saveCardBlob(storeZip(files),name);
      if(kind==='reviewer')requested(r,'Public proof');
      if(['A','B'].includes(kind)){requested(r,kind+' words');requested(r,kind+' check file')}
      $('kitNote').textContent='Requested '+name+'. Check the extracted contents before handing it over.';
    }
  }catch(e){clearTransfer();$('kitNote').textContent=e.message}
}
for(const b of all('[data-kit]'))b.onclick=()=>{
  clearTransfer();
  const kind=b.dataset.kit,qr=b.hasAttribute('data-qr');
  if(kind==='reviewer')return executeKit(kind,qr);
  kitRole=kind;
  $('kitConfirm').hidden=false;
  $('kitWarning').textContent=kind==='owner'?'Contains linkable enrollment metadata and recovery instructions. Keep separately.':
    qr?'Only holder '+kind+' should scan this private check file. The code contains openings, never the words. Use a trusted offline scanner.':
    'This unencrypted ZIP contains Share '+kind+' words and its private check file. Save only to that holder’s private location. Never put both ZIPs together.';
  $('kitAccept').textContent=qr?'Show private QR':'Download '+kind+' ZIP';
  $('kitAccept').onclick=()=>{
    if(!kitRole||$('kitConfirm').hidden)return;
    $('kitConfirm').hidden=true;executeKit(kitRole,qr);
  };
  $('kitCancel').focus();
};
$('kitCancel').onclick=$('closeParts').onclick=clearTransfer;
$('prevPart').onclick=()=>{if(position>0){position--;renderPart()}};
$('nextPart').onclick=()=>{if(position+1<frames.length){position++;renderPart()}};
$('partSave').onclick=()=>{
  if(!frames.length)return;
  const data=qrPng(qrCore.make(frames[position]).modules.data);
  const name='HatXOR-'+kitRole+'-'+labelOf(session)+'-route-'+current+'-part-'+(position+1)+'-of-'+frames.length+'.png';
  saveCardBlob(new Blob([data],{type:'image/png'}),name);
};
$('kits').addEventListener('toggle',()=>{if(!$('kits').open)clearTransfer()});
document.addEventListener('visibilitychange',()=>{if(document.hidden)clearTransfer()});
