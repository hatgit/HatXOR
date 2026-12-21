// Local fallback for intact, square HatXOR PNG exports. Re-encode every module
// before accepting. Photos need a native detector or an offline text scanner.
function readModules(grid){
  const {blocks,bytes}=qrCore;
  const base=Math.floor(bytes/blocks),short=blocks-bytes%blocks;
  for(let mask=0;mask<8;mask++){
    const m=qrCore.make('HX1',mask).modules;
    if(grid.length!==m.data.length||m.data.some((v,i)=>m.reservedBit[i]&&grid[i]!==v))continue;
    m.data.set(grid);qrCore.unmask(mask,m);
    const stream=new Uint8Array(bytes);
    let bit=0,dir=-1;
    for(let x=m.size-1;x>0&&bit<bytes*8;x-=2){
      if(x===6)x--;
      for(let j=0;j<m.size;j++){
        const y=dir<0?m.size-1-j:j;
        for(let col=x;col>=x-1;col--)if(!m.isReserved(y,col)){
          stream[bit>>3]|=m.get(y,col)<<(7-bit%8);bit++;
        }
      }
      dir=-dir;
    }
    const data=[];
    for(let b=0;b<blocks;b++){
      for(let i=0;i<base;i++)data.push(stream[i*blocks+b]);
      if(b>=short)data.push(stream[base*blocks+b-short]);
    }
    const n=(data[0]&15)*4096+data[1]*16+(data[2]>>4);
    if(data[0]>>4!==4||n>bytes-3)continue;
    let out='';
    for(let j=0;j<n;j++)out+=String.fromCharCode((data[j+2]&15)*16+(data[j+3]>>4));
    if(out.startsWith('HX1|')&&qrCore.make(out,mask).modules.data.every((v,i)=>grid[i]===v))return out;
  }
  throw Error('Use an intact HatXOR PNG or paste the decoded QR text.');
}
async function readImage(file){
  ensure(file.size<=8000000&&['image/png','image/jpeg'].includes(file.type),'Choose a PNG or JPEG under 8 MB.');
  // Sample the fixed scanline layout only for a byte-exact native export.
  if(file.size===58548){
    const bytes=new Uint8Array(await file.arrayBuffer());
    const grid=Uint8Array.from({length:77*77},(_,i)=>
      bytes[48+(32+8*Math.floor(i/77))*86+5+i%77]===0?1:0);
    if(qrPng(grid).every((b,i)=>b===bytes[i]))return readModules(grid);
  }
  const img=new Image(),url=URL.createObjectURL(file);
  try{
    img.src=url;await img.decode();
    if('BarcodeDetector' in window){
      let hits=[];
      try{hits=await new BarcodeDetector({formats:['qr_code']}).detect(img)}catch{}
      if(hits.length===1)return hits[0].rawValue;
    }
    ensure(img.naturalWidth===img.naturalHeight,'Import the exported PNG or paste scanner text.');
    const canvas=document.createElement('canvas');canvas.width=canvas.height=85;
    const g=canvas.getContext('2d');g.imageSmoothingEnabled=false;g.drawImage(img,0,0,85,85);
    const rgb=g.getImageData(4,4,77,77).data;
    return readModules(Uint8Array.from({length:77},(_,i)=>rgb[4*i]<128?1:0));
  }finally{URL.revokeObjectURL(url)}
}
