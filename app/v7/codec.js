// Explicit width is essential. Leading zeroes are part of the original.
const english=@@DICTIONARY@@;
const lookup=new Map(english.map((w,i)=>[w,i]));
const ensure=(ok,m)=>{ if(!ok)throw Error(m) };
function countFor(width){
  ensure(width===128||width===256,'Choose 128 or 256 bits.');
  return width===128?12:24;
}
function payload(v,width){
  countFor(width);
  ensure(typeof v==='bigint'&&v>=0n&&v<(1n<<BigInt(width)),'Value does not fit this width.');
  return be32(v).slice(32-width/8);
}
function checksum(v,width){
  return sha256(payload(v,width))[0]>>>(8-width/32);
}
function encode(v,width=256){
  const x=(v<<BigInt(width/32))|BigInt(checksum(v,width));
  return Array.from({length:countFor(width)},(_,i)=>english[Number((x>>BigInt(11*(countFor(width)-1-i)))&2047n)]);
}
function parseWords(text,expected){
  const list=text.normalize('NFKD').trim().toLowerCase().split(/\s+/);
  ensure([12,24].includes(list.length),'Expected 12 or 24 English words.');
  const width=list.length===12?128:256;
  if(expected)ensure(width===expected,'This check requires '+countFor(expected)+' words.');
  let x=0n;
  for(const [i,w] of list.entries()){
    ensure(lookup.has(w),'Check the spelling of word '+(i+1)+'.');
    x=(x<<11n)|BigInt(lookup.get(w));
  }
  const cs=BigInt(width/32),value=x>>cs;
  ensure((x&((1n<<cs)-1n))===BigInt(checksum(value,width)),'Checksum mismatch. Check word order and spelling.');
  return {value,width};
}
const decode=(s,width)=>parseWords(s,width).value;
