// Time proving and checking for all three profiles in the HatXOR 7.2.1 Classic lab
// code under Node. CSV on stdout. Generators are derived once, before the first run,
// and timed separately. Synthetic random keys only; nothing is written to disk.
'use strict';
const os=require('node:os'),vm=require('node:vm');
const runs=Number((process.argv.find(a=>a.startsWith('--runs='))||'--runs=20').slice(7));
if(!Number.isSafeInteger(runs)||runs<1)throw new Error('runs must be positive');
const {sandbox:S,realm}=require('../app/v7_2_1/lab-realm.cjs')();
const NN=vm.runInContext('NN',realm),Qof=vm.runInContext('q=>jToAffine(mulG(q))',realm);
const cpu=(os.cpus()[0]||{model:'unknown'}).model.replace(/,/g,' ');
const env=['node '+process.versions.node,os.platform(),os.arch(),cpu];
console.log('engine,system,architecture,cpu,profile,stage,run,seconds,payload_bytes');
const row=(profile,stage,run,ms,bytes)=>console.log([...env,profile,stage,run,(ms/1000).toFixed(6),bytes].join(','));
(async()=>{
  // Each setup starts in its own realm so a shared prefix never shortens the Exact row.
  const E=require('../app/v7_2_1/lab-realm.cjs')().sandbox;
  S.Hgen(); E.Hgen(); E.exDigest();
  let t=performance.now();await S.bpGens();row('bulletproofs-v1','generators',0,performance.now()-t,'');
  t=performance.now();await E.exGens();row('vxs-bp-exact-1','generators',0,performance.now()-t,'');
  const provers={'sigma-v2':S.proveXor,'bulletproofs-v1':S.bpProve,'vxs-bp-exact-1':E.exactLab};
  for(const [profile,prove] of Object.entries(provers)){
    const engine=profile==='vxs-bp-exact-1'?E:S;
    for(let i=1;i<=runs;i++){
      let k,x;for(;;){k=S.randomKey();x=S.randomKey();if((k^x)>0n&&(k^x)<NN)break}
      const q=k^x,Q=Qof(q);
      t=performance.now();const r=await prove(k,x,q,Q,null,'route 1');const p=performance.now()-t;
      t=performance.now();const v=await engine.verifyXor(r.pf);const c=performance.now()-t;
      if(!v.ok)throw new Error(profile+' run '+i+' rejected');
      row(profile,'prove',i,p,r.size);row(profile,'verify',i,c,r.size);
    }
  }
})().catch(e=>{console.error(e);process.exit(1)});
