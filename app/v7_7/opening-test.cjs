// Check the JavaScript derivation against the Python-generated vectors.
'use strict';
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const assert=require('node:assert/strict');
const root=path.join(__dirname,'../..');
const src=fs.readFileSync(path.join(root,'app/v6bip39/primitives.js'),'utf8')+'\n'+
  fs.readFileSync(path.join(__dirname,'opening.js'),'utf8');
const m=vm.runInNewContext('(()=>{'+src+'\nreturn {openingMessage,shareOpenings,shareCommitments,bytesToHex};})()',{TextEncoder});
const doc=JSON.parse(fs.readFileSync(path.join(root,'specification/v7_7/openings.json'),'utf8'));
const hex=x=>x.toString(16).padStart(64,'0');
let count=0;
for(const v of doc.vectors){
  const share=BigInt('0x'+v.share);
  v.messages.forEach((msg,i)=>assert.equal(m.bytesToHex(m.openingMessage(v.width,v.enrollment,v.route,v.role,i,share)),msg));
  assert.deepEqual(JSON.parse(JSON.stringify(m.shareOpenings(v.width,v.enrollment,v.route,v.role,share).map(hex))),v.openings);
  assert.deepEqual(JSON.parse(JSON.stringify(m.shareCommitments(v.width,v.enrollment,v.route,v.role,share))),v.commitments);
  count++;
}
assert.throws(()=>m.shareOpenings(128,'00'.repeat(32),9,'A',0n),/route/);
assert.throws(()=>m.shareOpenings(128,'00'.repeat(32),1,'C',0n),/role/);
assert.throws(()=>m.shareOpenings(128,'AA'.repeat(32),1,'A',0n),/enrollment/);
assert.throws(()=>m.shareOpenings(128,'00'.repeat(32),1,'A',1n<<128n),/range/);
console.log('PASS JavaScript matches '+count+' opening vectors');
