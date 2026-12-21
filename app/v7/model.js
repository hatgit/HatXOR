// Mnemonic entropy has no scalar validity filter.
const fresh=(width=256)=>{countFor(width);return numOf(crypto.getRandomValues(new Uint8Array(width/8)))};
function randomKey(){
  for(let i=0;i<64;i++){const x=fresh();if(x>0n&&x<NN)return x;}
  throw Error('Random number generation failed. Stop this session.');
}
function limbs(v,width=256){
  payload(v,width);
  if(width===128)return [v];
  ensure(typeof v==='bigint' && v>=0n && v<1n<<256n,'Expected 256 bits.');
  return [v&((1n<<128n)-1n),v>>128n];
}
const pointHex=p=>bytesToHex(compressed(p));
const scalarHex=x=>bytesToHex(be32(x));
const hashText=s=>bytesToHex(sha256(TE.encode(s)));
function commitWord(v,r){
  return limbs(v,128*r.length).map((x,i)=>{
    const p=jToAffine(jAdd(mulG(x),mulH(r[i])));
    ensure(p,'Unable to encode this commitment. Start a fresh demo.');
    return pointHex(p);
  });
}
const target=C=>hashText((C.length===1?'VXS-entropy-target-128-1/':'VXS-entropy-target-1/')+C.join(''));
const openings=count=>Array.from({length:count},randomKey);
function enroll(E,width=256,source='random'){
  countFor(width);
  if(E===undefined)E=fresh(width);
  const r=openings(width/128), id=target(commitWord(E,r));
  return {E,r,width,id,source,routes:[]};
}
function split(s){
  ensure(s.routes.length<8,'This demo holds up to eight routes.');
  const width=s.width,A=fresh(width),B=A^s.E,n=s.routes.length+1;
  const route={A,B,n,width,open:openings(width/64),proof:null};
  s.routes.push(route);
  return route;
}
const profiles={128:'vxs-entropy-bp-128-research-1',256:'vxs-entropy-bp-research-1'};
const receipts={128:'vxs-opening-128-research-1',256:'vxs-opening-research-1'};
const ctxOf=(n,width)=>'bip39-en-'+width+'/route/'+n;
function pack(p,n,width){
  return JSON.stringify({profile:profiles[width],route:n,C:p.C.map(pointHex),AI:pointHex(p.AI),AO:pointHex(p.AO),S:pointHex(p.S),
    T:p.T.map(pointHex),taux:scalarHex(p.taux),mu:scalarHex(p.mu),that:scalarHex(p.that),
    L:p.L.map(pointHex),R:p.R.map(pointHex),a:scalarHex(p.a),b:scalarHex(p.b)});
}
function scalar(str){
  ensure(typeof str==='string'&&/^[0-9a-f]{64}$/.test(str),'Invalid scalar encoding.');
  const n=BigInt('0x'+str);
  ensure(n<NN,'Scalar outside the field.');
  return n;
}
function point(str){
  ensure(typeof str==='string'&&/^0[23][0-9a-f]{64}$/.test(str),'Invalid compressed point.');
  const p=liftX(BigInt('0x'+str.slice(2)));
  ensure(p,'Invalid point.');
  return str[1]==='2'?p:[p[0],P-p[1]];
}
function readFileText(raw,kind){
  ensure(typeof raw==='string' && raw.length<10000,'File too large.');
  ensure(!/[^\x09\x0a\x0d\x20-\x7e]/.test(raw),'Use an ASCII demo file.');
  let d;
  try{d=JSON.parse(raw);}catch{throw Error('Cannot read the JSON file.');}
  ensure(d&&(kind==='public'?Object.values(profiles).includes(d.profile):d.profile===kind),'Wrong file type or version.');
  // Canonical compact files only. No duplicate fields, alternate escapes or hidden fields.
  ensure(JSON.stringify(d)===raw.trim(),'Use the unedited compact JSON export.');
  return d;
}
function unpack(raw){
  const d=readFileText(raw,'public');
  const width=d.profile===profiles[128]?128:256,k=width/128,rounds=Math.log2(width*4);
  ensure(Number.isInteger(d.route)&&d.route>=1&&d.route<=8,'Invalid route.');
  const list=(v,n)=>{ensure(Array.isArray(v)&&v.length===n,'Incomplete proof.');return v.map(point)};
  const p={ctx:ctxOf(d.route,width),C:list(d.C,3*k),AI:point(d.AI),AO:point(d.AO),S:point(d.S),T:list(d.T,5),
    taux:scalar(d.taux),mu:scalar(d.mu),that:scalar(d.that),L:list(d.L,rounds),R:list(d.R,rounds),a:scalar(d.a),b:scalar(d.b)};
  ensure(pack(p,d.route,width)===raw.trim(),'Unexpected fields or file order.');
  return {p,width,id:target(d.C.slice(2*k)),route:d.route,ref:hashText(raw.trim())};
}
async function verifyRecord(raw,progress,measure){
  const started=performance.now();
  const record=unpack(raw);
  const result=await engines[record.width].bpVerify(record.p,progress);
  ensure(result.ok,'Proof rejected. The record did not verify.');
  measure?.(record.width,'verify',started,raw.trim().length);
  return record;
}
async function issue(s,r,progress,measure){
  const started=performance.now();
  ensure((r.A^r.B)===s.E,'Mismatched enrollment.');
  const p=await engines[s.width].bpProve(r.A,r.B,[...r.open,...s.r],ctxOf(r.n,s.width),progress);
  const raw=pack(p,r.n,s.width);
  measure?.(s.width,'prove',started,raw.length);
  const rec=await verifyRecord(raw,progress,measure);
  ensure(rec.id===s.id,'Proof target differs from enrollment.');
  return raw;
}
function privateFile(r,role){
  ensure(r.proof && ['A','B'].includes(role),'Create the proof first.');
  const k=r.width/128, start=role==='A'?0:k;
  return JSON.stringify({profile:receipts[r.width],ref:hashText(r.proof),role,opening:r.open.slice(start,start+k).map(scalarHex)});
}
function checkHolder(rec,role,words,raw){
  const k=rec.width/128,receipt=receipts[rec.width],d=readFileText(raw,receipt);
  ensure((role==='A'||role==='B')&&d.role===role&&d.ref===rec.ref,'This private file belongs to another record or holder.');
  ensure(Array.isArray(d.opening)&&d.opening.length===k&&JSON.stringify({profile:receipt,ref:d.ref,role,opening:d.opening})===raw.trim(),'Invalid private file.');
  const value=decode(words,rec.width), offset=role==='A'?0:k;
  const C=commitWord(value,d.opening.map(scalar));
  return C.every((p,i)=>p===pointHex(rec.p.C[offset+i]));
}
function recover(a,b){
  const {value:A,width}=parseWords(a),B=decode(b,width),E=A^B;
  return {E,width,phrase:encode(E,width).join(' ')};
}
// BIP39 seed and BIP32 child derivation run only in the private rehearsal.
async function seedFrom(phrase,pass){
  ensure(globalThis.crypto?.subtle,'Web Crypto is unavailable. Open the saved HTML in a modern browser.');
  const key=await crypto.subtle.importKey('raw',TE.encode(phrase.normalize('NFKD')),'PBKDF2',false,['deriveBits']);
  const salt=TE.encode(('mnemonic'+pass).normalize('NFKD'));
  return new Uint8Array(await crypto.subtle.deriveBits({name:'PBKDF2',hash:'SHA-512',salt,iterations:2048},key,512));
}
function indices(path){
  ensure(/^m(?:\/(?:0|[1-9][0-9]{0,9})'?){1,10}$/.test(path),"Use m followed by 1–10 levels, for example m/84'/1'/0'/0/0.");
  return path.split('/').slice(1).map(v=>{
    const n=Number(v.replace("'",""));
    ensure(n<0x80000000,'Path index is too large.');
    return n+(v.endsWith("'")?0x80000000:0);
  });
}
async function wallet(phrase,pass,net,type,path){
  ensure(['tb','bc'].includes(net)&&['44','49','84','86'].includes(type),'Choose a network and address type.');
  const levels=indices(path);
  const seed=await seedFrom(phrase,pass);
  let k=masterFromSeed(seed);
  seed.fill(0);
  ensure(k,'Invalid BIP32 root. Stop this example.');
  for(const i of levels){
    k=ckdPriv(k.k,k.cc,i);
    ensure(k,'Invalid BIP32 child at this exact path.');
  }
  const pub=jToAffine(mulG(k.k)), key=compressed(pub);
  if(type==='44')return p2pkhOf(hash160(key),net);
  if(type==='49'){
    const redeem=bcat(new Uint8Array([0,20]),hash160(key));
    return base58check(bcat(new Uint8Array([net==='tb'?196:5]),hash160(redeem)));
  }
  if(type==='84')return p2wpkhOf(key,net);
  return p2trOf(pub,net);
}
