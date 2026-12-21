// Keep the evidence associated with one exact public record. No secret export.
let evidence={}, measurements=[];
const checks={proof:'Public proof',target:'Enrollment ID',route:'Route',A:'Holder A',B:'Holder B',recovery:'Rehearsal',address:'Expected address'};
function paintChecks(){
  const lines=Object.entries(checks).map(([k,name])=>{
    const state=evidence[k],block=node('div');
    const status=state===true?'Passed':state===false?'Mismatch':'Unconfirmed';
    block.append(node('small',name),node('strong',status,state===true?'ok':state===false?'bad':'quiet'));
    return block;
  });
  $('checks').replaceChildren(...lines);
}
function clearChecks(){evidence={};paintChecks();}
function recordProof(id,route,rec){
  evidence={proof:true,target:id?id===rec.id:null,route:route?route===String(rec.route):null};
  paintChecks();
}
function recordHolder(role,ok){evidence[role]=ok;paintChecks()}
function recordRun(match,address){
  // A manual entry may be an unrelated pair. Only credit an exact match
  // to the current local route when both original typed slots are known.
  const r=session?.routes.find(r=>r.proof===raw);
  if(!verified||!r)return;
  const same=manual?
    parseWords($('typedA').value).width===session.width&&decode($('typedA').value)===r.A&&decode($('typedB').value)===r.B:
    +$('pickA').value===r.n&&+$('pickB').value===r.n;
  if(!same)return;
  evidence.recovery=match;evidence.address=address;paintChecks();
}
function logMeasure(width,operation,start,bytes=0){
  const ms=Math.round((performance.now()-start)*1000)/1000;
  const row={width,operation,ms,public_json_bytes:bytes||'',private_opening_bytes_per_holder:width/4};
  measurements.push(row);
  renderMeasurements();
}
function renderMeasurements(){
  $('metrics').replaceChildren(...measurements.slice(-10).reverse().map(row=>{
    const tr=node('tr');
    for(const val of Object.values(row))tr.append(node('td',String(val|| (val===0?'0':'—'))));
    return tr;
  }));
  $('timings').hidden=!measurements.length;
  $('howMany').textContent=measurements.length?'Latest '+Math.min(10,measurements.length)+' of '+measurements.length+' measurements.':'Create or verify a proof, or run a recovery, to collect measurements.';
}
$('measureCSV').onclick=()=>{
  if(!measurements.length)return;
  const csv=[Object.keys(measurements[0]).join(','),...measurements.map(m=>Object.values(m).join(','))].join('\r\n');
  download(csv,'xor-lab-v7-metrics.csv','text/csv');
};
$('measureJSON').onclick=()=>download(JSON.stringify(measurements,null,2),'xor-lab-v7-metrics.json');
$('measureReset').onclick=()=>{measurements=[];renderMeasurements()};
renderMeasurements();
