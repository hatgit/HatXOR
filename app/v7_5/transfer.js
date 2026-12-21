// HatXOR transport. Each QR symbol holds one printable ASCII part of one file.
const frameSize=320;
function framesFor(kind,data){
  ensure(['P','A','B'].includes(kind)&&data.length>0&&data.length<=4096,'Invalid transfer.');
  const sum=hashText(data),n=Math.ceil(data.length/frameSize);
  return Array.from({length:n},(_,i)=>['HX1',kind,sum,i+1,n,data.slice(i*frameSize,(i+1)*frameSize)].join('|'));
}
function transferReader(){
  let id='',parts=new Map();
  return {
    reset(){id='';parts.clear()},
    add(str,kind){
      const m=/^HX1\|([PAB])\|([0-9a-f]{64})\|([1-9]\d?)\|([1-9]\d?)\|([\x20-\x7e]{1,320})$/.exec(str.trim());
      ensure(m&&m[1]===kind,'Use the correct HatXOR file type and holder.');
      const [,role,digest,index,total,piece]=m,key=[role,digest,total].join('/');
      ensure(+total<=13&&+index<=+total&&(+index===+total||piece.length===frameSize),'Invalid part number or length.');
      ensure(!id||id===key,'Different transfer. Clear these parts before starting another file.');
      ensure(!parts.has(index)||parts.get(index)===piece,'Conflicting parts. Clear and rescan.');
      id=key;parts.set(index,piece);
      if(parts.size!==+total)return {count:parts.size,total:+total};
      const data=Array.from({length:+total},(_,i)=>parts.get(String(i+1))).join('');
      this.reset();
      ensure(data.length<=4096&&hashText(data)===digest,'Transfer checksum failed. Rescan the file.');
      return {data};
    }
  };
}

// Fixed-size 1-bit grayscale PNG. One uncompressed DEFLATE block is enough for
// all 680 scanlines. This keeps exports independent of platform canvas codecs.
function qrPng(grid){
  ensure(grid.length===77*77,'Unsupported symbol.');
  const u32=v=>new Uint8Array([v>>>24,v>>>16,v>>>8,v]);
  function chunk(tag,bytes){
    const payload=bcat(TE.encode(tag),bytes);
    let crc=-1;
    for(const b of payload){
      crc^=b;
      for(let i=0;i<8;i++)crc=(crc>>>1)^((crc&1)?0xedb88320:0);
    }
    return bcat(u32(bytes.length),payload,u32(~crc));
  }
  const rows=new Uint8Array(680*86).fill(255);
  for(let y=0;y<680;y++){
    rows[y*86]=0;
    const row=(y>>3)-4;
    if(row>=0&&row<77)for(let x=0;x<77;x++)if(grid[row*77+x])rows[y*86+5+x]=0;
  }
  const n=rows.length;
  let a=1,b=0;
  for(const x of rows){a=(a+x)%65521;b=(b+a)%65521}
  const body=bcat(new Uint8Array([120,1,1,n,n>>>8,~n,~n>>>8]),rows,u32((b<<16)|a));
  return bcat(new Uint8Array([137,80,78,71,13,10,26,10]),
    chunk('IHDR',bcat(u32(680),u32(680),new Uint8Array([1,0,0,0,0]))),
    chunk('IDAT',body),chunk('IEND',new Uint8Array()));
}
