// v7.7 share openings (profile research-2). Uses the v6bip39 primitives:
// sha512, mulG, mulH, jAdd, jToAffine, compressed, bytesToHex, numOf, bcat, TE, NN.
// Every limb's opening hashes the whole share and the public context.
const OPENING_TAG=bcat(TE.encode('HatXOR/share-opening/1'),new Uint8Array([0]));
function openingMessage(width,enrollment,route,role,index,share){
  if(width!==128&&width!==256)throw Error('Unknown width.');
  if(typeof enrollment!=='string'||!/^[0-9a-f]{64}$/.test(enrollment))throw Error('Expected a 64-digit enrollment ID.');
  if(!Number.isInteger(route)||route<1||route>8)throw Error('Unknown route.');
  if(role!=='A'&&role!=='B')throw Error('Unknown role.');
  if(!Number.isInteger(index)||index<0||index>=width/128)throw Error('Unknown limb.');
  if(typeof share!=='bigint'||share<0n||share>=1n<<BigInt(width))throw Error('Share out of range.');
  const id=new Uint8Array(32),bytes=new Uint8Array(width/8);
  for(let i=0;i<32;i++)id[i]=parseInt(enrollment.slice(2*i,2*i+2),16);
  let v=share;for(let i=bytes.length-1;i>=0;i--){bytes[i]=Number(v&255n);v>>=8n}
  return bcat(OPENING_TAG,new Uint8Array([width>>8,width&255]),id,new Uint8Array([route]),TE.encode(role),new Uint8Array([index]),bytes);
}
function shareOpenings(width,enrollment,route,role,share){
  return Array.from({length:width/128},(_,i)=>{
    const r=numOf(sha512(openingMessage(width,enrollment,route,role,i,share)))%NN;
    if(r===0n)throw Error('Zero opening.');
    return r;
  });
}
function shareCommitments(width,enrollment,route,role,share){
  const mask=(1n<<128n)-1n;
  return shareOpenings(width,enrollment,route,role,share).map((r,i)=>{
    const p=jToAffine(jAdd(mulG((share>>BigInt(128*i))&mask),mulH(r)));
    if(!p)throw Error('Unable to encode this commitment.');
    return bytesToHex(compressed(p));
  });
}
