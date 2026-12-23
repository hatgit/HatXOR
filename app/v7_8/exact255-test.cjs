// The experimental 255-bit profile in the HatXOR 7.8 Classic lab: digest, prover,
// verifier and receipts checked against the Python reference both ways, then the
// lab's share, key and proof-panel logic. Logic only; the DOM doubles measure no layout.
'use strict';
const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path'),assert=require('node:assert/strict');
const {sandbox,realm}=require('./lab-realm.cjs')();
const {execFileSync}=require('node:child_process');
const root=path.resolve(__dirname,'../..');
const S=sandbox,R=src=>vm.runInContext(src,realm);
const py=(args,input)=>execFileSync('python3',['-B',...args],{cwd:root,input,encoding:'utf8',stdio:['pipe','pipe','pipe']});
const rejects=async(f,why)=>{let err=null;try{await f()}catch(e){err=e}assert.ok(err&&err.exact,'expected rejection: '+why);if(why)assert.match(err.message,why)};
const NN=R('NN'),LIMIT=1n<<255n,SH=R('SH'),fits=R('fits255'),word=R('e2Word');
const pub=q=>R('q=>bytesToHex(compressed(jToAffine(mulG(q))))')(q);
const narrowPair=()=>{let k,x;for(;;){k=S.rand256()&(LIMIT-1n);x=S.rand256()&(LIMIT-1n);if(k&&x&&(k^x))return [k,x]}};
(async()=>{
 // Profile.
 assert.equal(typeof S.exact255Prove,'function','255-bit profile is part of the Classic lab');
 const manifest=fs.readFileSync(path.join(root,'specification/exact255/circuit.json'),'utf8');
 assert.equal(R('exCanonical(e2Manifest())'),manifest,'manifest bytes match the canonical file');
 assert.equal(R('bytesToHex(e2Digest())'),'b89bd727342de6c0c98d4df62353464356a7c2d69e80c1a19d41442aa59a2354');
 assert.equal(R('e2Rows().length'),1539);
 console.log('PASS manifest is byte-identical to specification/exact255/circuit.json');
 const fixture=JSON.parse(fs.readFileSync(path.join(root,'specification/exact255/public.json'),'utf8'));
 const fKey='0292adeba904c725f0a6672619ac7694588807ed12439516a287cff8f07bee4dbe',fCtx='disposable route 1';
 await S.exact255Verify(fixture,fKey,fCtx);
 await rejects(()=>S.exact255Verify(fixture,fKey,'route 2'),/context/);
 await rejects(()=>S.exact255Verify(fixture,pub(5n),fCtx),/public key/);
 await rejects(()=>S.exact255Verify({...fixture,that:fixture.taux},fKey,fCtx),/key knowledge/);
 await rejects(()=>S.exact255Verify({...fixture,a:fixture.b},fKey,fCtx),/inner product|key knowledge/);
 await rejects(()=>S.exact255Verify({...fixture,circuit:'00'.repeat(32)},fKey,fCtx),/circuit digest/);
 await rejects(()=>S.exact255Verify({...fixture,system:'vxs-bp-exact-1'},fKey,fCtx),/profile/);
 await rejects(()=>S.exact255Verify({...fixture,L:fixture.L.slice(1)},fKey,fCtx),/length/);
 await rejects(()=>S.exact255Verify({...fixture,extra:1},fKey,fCtx),/fields/);
 await rejects(()=>S.exact255Verify({...fixture,CK:fixture.CK.toUpperCase()},fKey,fCtx),/noncanonical/);
 // A full-width record never passes as a 255-bit one, and the other way round.
 const wide=JSON.parse(fs.readFileSync(path.join(root,'specification/exact/public.json'),'utf8'));
 await rejects(()=>S.exact255Verify({...wide,system:'vxs-bp-exact255-1'},null,fCtx),/circuit digest|length/);
 await rejects(()=>S.exactVerify({...fixture,system:'vxs-bp-exact-1'},null,fCtx),/circuit digest|length/);
 console.log('PASS JS accepts the Python record; rejects wrong context, key, scalars, digest, profile, lengths, fields, encodings and cross-profile records');

 // Witness domain: nonzero 255-bit words with a nonzero XOR.
 for(const [k,x] of [[0n,5n],[5n,0n],[LIMIT,5n],[5n,LIMIT],[7n,7n],[NN-1n,1n]])
   assert.throws(()=>S.e2Witness(k,x),/255-bit/);
 assert.equal(word(LIMIT-1n),true);assert.equal(word(LIMIT),false);assert.equal(word(0n),false);
 const half=R('halfKey');for(let i=0;i<200;i++){const v=half();assert.ok(v>=1n&&v<=(NN-1n)/2n&&v<LIMIT)}
 console.log('PASS witness domain is [1, 2^255) with K ⊕ X ≠ 0; new keys lie in [1, (n−1)/2]');

 // Browser prover, browser and Python verifiers, holders on both sides.
 const [k,x]=narrowPair(),key=pub(k^x),ctx='browser route \u007f1';
 let t=performance.now();const proof=await S.exact255Prove(k,x,ctx);const pMs=performance.now()-t;
 assert.equal(proof.rec.Q,key);assert.equal(proof.size,1149);assert.equal(Object.keys(proof.rec).length,20);
 assert.equal(proof.rec.L.length,10);
 t=performance.now();await S.exact255Verify(proof.rec,key,ctx);const vMs=performance.now()-t;
 for(const f of proof.files)assert.equal(await S.exact255Holder(proof.rec,f.role,f,key,ctx,proof.ref),true);
 await rejects(()=>S.exact255Holder(proof.rec,'X',proof.files[0],key,ctx,proof.ref),/role/);
 await rejects(()=>S.exact255Holder(proof.rec,'K',{...proof.files[0],word:proof.files[1].word},key,ctx,proof.ref),/mismatch/);
 await rejects(()=>S.exact255Holder(proof.rec,'K',{...proof.files[0],ref:'00'.repeat(32)},key,ctx,proof.ref),/reference/);
 await rejects(()=>S.exact255Holder(proof.rec,'K',proof.files[0],key,ctx,''),/independent/);
 await rejects(()=>S.exact255Holder(proof.rec,'K',proof.files[0],key,'route 2',proof.ref),/context/);
 const plusN=(BigInt('0x'+proof.files[0].word)+NN).toString(16);
 await rejects(()=>S.exact255Holder(proof.rec,'K',{...proof.files[0],word:plusN},key,ctx,proof.ref),/scalar|word|noncanonical/);
 console.log('PASS JS proof verifies in JS; both receipts accepted; wrong role, word, reference, context and K + n rejected');
 console.log('  prove '+(pMs/1000).toFixed(2)+' s, verify '+(vMs/1000).toFixed(2)+' s');
 const dir=fs.mkdtempSync(path.join(require('node:os').tmpdir(),'exact255-')),file=path.join(dir,'public.json');
 fs.writeFileSync(file,JSON.stringify(proof.rec));
 const out=py(['verifier/check.py',file,'--key',key,'--context',ctx]);
 fs.rmSync(dir,{recursive:true});
 assert.match(out,/^ACCEPT vxs-bp-exact255-1/);
 const holder=`import json,sys
from verifier.exact255 import holder, recover
d=json.loads(sys.stdin.read())
for f in d['files']:
    holder(d['rec'],f['role'],f,d['key'],d['ctx'],d['ref'],d.get('neg',False))
w={f['role']:int(f['word'],16) for f in d['files']}
print('python holder ok', hex(recover(w['K'],w['X'],d['orig'])))`;
 const pyOut=py(['-c',holder],JSON.stringify({rec:proof.rec,files:proof.files,key,ctx,ref:proof.ref,orig:key}));
 assert.match(pyOut,/python holder ok/);assert.ok(pyOut.trim().endsWith('0x'+(k^x).toString(16)));
 const canon='import json,sys,hashlib\nfrom verifier.exact255 import canonical\nprint(hashlib.sha256(canonical(json.loads(sys.stdin.read()))).hexdigest())';
 assert.equal(py(['-c',canon],JSON.stringify(proof.rec)).trim(),proof.ref);
 const odd={...proof.rec,ctx:'réseau \u007f 🔑 "1"\\\n'};
 assert.equal(R('d=>bytesToHex(sha256(TE.encode(exCanonical(d))))')(odd),py(['-c',canon],JSON.stringify(odd)).trim());
 console.log('PASS Python accepts the browser record and both receipts, recovers the key; canonical references agree');

 // An existing key P ≥ 2^255 replaced by n − P: the record proves −Q.
 {
  let P;do P=S.randomKey();while(P<LIMIT);
  const Pn=NN-P;assert.ok(Pn<LIMIT);
  let a,b;do{a=S.rand256()&(LIMIT-1n);b=a^Pn}while(!a||!b);
  const neg=await S.exact255Prove(a,b,'route 1'),Qkey=pub(P);
  assert.equal(neg.rec.Q.slice(2),Qkey.slice(2),'same x-coordinate');assert.notEqual(neg.rec.Q,Qkey);
  await rejects(()=>S.exact255Holder(neg.rec,'K',neg.files[0],Qkey,'route 1',neg.ref),/public key/);
  assert.equal(await S.exact255Holder(neg.rec,'K',neg.files[0],Qkey,'route 1',neg.ref,true),true);
  const o=py(['-c',holder],JSON.stringify({rec:neg.rec,files:neg.files,key:Qkey,ctx:'route 1',ref:neg.ref,neg:true,orig:Qkey}));
  assert.ok(o.trim().endsWith('0x'+P.toString(16)),'Python restores P from Q');
  console.log('PASS n − P: holder needs allowNegated in JS and Python; recovery restores P from Q');
 }

 // Lab wrappers: changed copy, unspendable key, dispatch, export, import, holder ranges.
 {
  const [k,x]=narrowPair(),P=k^x,Q=R('q=>jToAffine(mulG(q))')(P);
  const bad=await S.exact255Lab(k,x^4n,P,Q,null,'route 1');
  const v1=await S.exact255LabVerify(bad.pf);assert.equal(v1.ok,false);assert.match(v1.fail.part,/circuit polynomial/);
  const tt=S.randomKey(),Qbad=R('(P,t)=>jToAffine(jAdd(mulG(P),mulH(t)))')(P,tt);
  const atk=await S.exact255Lab(k,x,P,Qbad,null,'route 1',tt);
  const v2=await S.exact255LabVerify(atk.pf);assert.equal(v2.ok,false);assert.match(v2.fail.part,/knowledge/);
  const ok=await S.exact255Lab(k,x,P,Q,null,'route 1');
  assert.equal(ok.pf.sys,'exact255');
  assert.equal((await S.verifyXor(ok.pf)).ok,true,'verifyXor dispatches the 255-bit profile');
  assert.deepEqual(S.proofJSON(ok.pf,ok.size),ok.pf.rec);
  const back=S.readPublicProof(JSON.parse(JSON.stringify(ok.pf.rec)),ok.pf.rec.Q,'route 1');
  assert.equal(back.sys,'exact255');assert.equal((await S.verifyXor(back)).ok,true);
  const opens=R('(pf,v,r)=>opens(pf.CK,v,r,holderLow(pf),holderHigh(pf))');
  assert.equal(opens(ok.pf,k,ok.sec.rK),true);
  assert.equal(R('holderLow')(ok.pf),1n);assert.equal(R('holderHigh')(ok.pf),LIMIT);
  assert.equal(R('holderHigh')({sys:'exact'}),NN);assert.equal(R('holderHigh')({sys:'sigma'}),NN);
  // A commitment to a word of 2^255 or more never opens under this profile's range.
  const r=S.randomKey(),v=LIMIT+5n,C=R('(v,r)=>jToAffine(jAdd(mulG(v),mulH(r)))')(v,r);
  assert.equal(R('(C,v,r)=>opens(C,v,r,1n)')(C,v,r),true);
  assert.equal(opens({...ok.pf,CK:C},v,r),false);
  console.log('PASS lab: changed copy fails the circuit, Q\' = P·G + t·H fails key knowledge, dispatch, export, import and holder range [1, 2^255)');
 }

 // Lab state: shares, keys and the explicit choices in the proof panel.
 {
  const act=S.shareAction,html=()=>R('zkSection()'),msg=()=>S.document.getElementById('smsg').textContent;
  S.document.getElementById('sreuse').checked=false;
  // Narrow key, 255-bit profile selected first: both shares are 255-bit words.
  act('zksys-exact255');assert.equal(SH.zkSys,'exact255');
  S.setKey(half());assert.equal(S.splitKey(),true);
  assert.ok(word(SH.K)&&word(SH.X)&&(SH.K^SH.X)===SH.P&&fits());
  assert.doesNotMatch(html(),/wide255/);
  assert.match(html(),/Exact words · 255-bit · ~1\.1 KB · experimental/);
  for(let i=0;i<20;i++){S.addRoute()}
  assert.equal(SH.routes.length,7);assert.ok(SH.routes.every(r=>word(r.K)&&word(r.X)&&(r.K^r.X)===SH.P)&&fits());
  S.clearRoutes();
  for(let i=0;i<40;i++){S.tamperX();if(SH.X!==SH.X0){assert.ok(word(SH.X)&&SH.X!==SH.K&&fits());S.tamperX()}}
  S.anyKeyFitsX();assert.ok(SH.cand.P<LIMIT&&word(SH.cand.K));
  // Build and verify through the panel's own path; corrupt and attack demonstrations.
  await S.zkBuild();assert.equal(SH.zk.sys,'exact255');assert.equal(SH.zk.ver.ok,true);assert.equal(SH.zk.size,1149);
  assert.match(html(),/K and X nonzero 255-bit words/);assert.match(html(),/each word in \[1, 2\^255\)/);
  await S.zkVerify(true);assert.equal(SH.zk.bad.ok,false);assert.ok(SH.zk.badBit<255);
  await S.zkAttack();assert.equal(SH.zk.atk.v.ok,false);
  await S.proveRoutes();assert.ok(SH.routesZk.every(r=>r.ok&&r.opens));
  // Full-width shares under the 255-bit profile: a notice, no silent re-split, then an explicit one.
  act('zksys-exact');let tries=0;
  do{S.setKey(half());S.splitKey();tries++}while(word(SH.K)&&word(SH.X)&&tries<20);
  const before=[SH.P,SH.K,SH.X];act('zksys-exact255');
  assert.deepEqual([SH.P,SH.K,SH.X],before,'switching profiles keeps the split');
  assert.equal(fits(),false);assert.match(html(),/These shares are not all 255-bit words/);assert.match(html(),/zk255split/);
  assert.match(html(),/data-act="zkprove"[^>]*disabled/);
  await assert.rejects(()=>S.zkBuild(),/needs a key below 2\^255/);
  act('zk255new');assert.ok(SH.P<=(NN-1n)/2n&&fits());
  act('zksys-exact');do{S.splitKey()}while(word(SH.K)&&word(SH.X));act('zksys-exact255');
  const P0=SH.P;act('zk255split');assert.equal(SH.P,P0);assert.ok(fits());assert.match(msg(),/Split again with two 255-bit shares/);
  // A key of 2^255 or more: two explicit choices.
  let big;do big=S.randomKey();while(big<LIMIT);
  S.setKey(big);S.splitKey();assert.equal(SH.P,big);assert.equal(fits(),false);
  assert.match(html(),/This key is 2\^255 or larger/);assert.match(html(),/zk255new/);assert.match(html(),/zk255neg/);
  act('zk255split');assert.equal(SH.P,big,'Split again does nothing for a key of 2^255 or more');
  act('zk255neg');assert.equal(SH.P,NN-big);assert.ok(fits());assert.match(msg(),/n − \(K ⊕ X\)/);
  assert.match(html(),/id="neg255"/);await S.zkBuild();assert.equal(SH.zk.ver.ok,true);assert.match(html(),/This key is n − P[\s\S]*n − \(K ⊕ X\)/,'note survives a proof build');
  assert.equal(pub(SH.P).slice(2),pub(big).slice(2));
  act('zk255neg');assert.equal(SH.P,NN-big,'n − P applies only to keys of 2^255 or more');
  S.setKey(big);S.splitKey();act('zk255new');assert.ok(SH.P<=(NN-1n)/2n&&fits());assert.match(msg(),/New demo key below 2\^255/);
  assert.doesNotMatch(html(),/neg255/,'the note leaves with the key');
  // Random keys follow the selected profile.
  S.document.getElementById('rand').onclick();assert.ok(SH.P===null&&R('K')<=(NN-1n)/2n);
  assert.match(S.document.getElementById('origin712').textContent,/\(n−1\)\/2/);
  act('zksys-exact');S.document.getElementById('rand').onclick();
  assert.match(S.document.getElementById('origin712').textContent,/full valid range/);
  // Other profiles are untouched: full-width shares, full-width holder range.
  S.splitKey();assert.equal(SH.zkSys,'exact');await S.zkBuild();assert.equal(SH.zk.ver.ok,true);assert.equal(SH.zk.sys,'exact');
  console.log('PASS lab state: 255-bit shares, routes, copies and candidates; explicit split, new-key and n − P choices; random keys; other profiles unchanged');
 }
 if(process.argv.includes('--times'))console.log(JSON.stringify({prove:pMs,verify:vMs}));
})().catch(e=>{console.error(e);process.exit(1)});
