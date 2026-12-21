// Public proof bytes and each holder's opening travel separately.
// From Codex's app/v7_2/map-files.js at 6cadce3. The holder range follows the proof profile.
  let acceptedMap=null,cardSplit=null,holderRevision=0;
  const kitHash=d=>bytesToHex(sha256(new TextEncoder().encode(JSON.stringify(d))));
  const privateLabels=new WeakMap();
  function kitSet(j){
    const pair=(j===1?SH:SH.routes[j-2]).com;
    if(!privateLabels.has(pair)){
      const label=new Uint8Array(5);secureFill(label);
      privateLabels.set(pair,bytesToHex(label));
    }
    return privateLabels.get(pair);
  }
  function clearMapCheck(){
    holderRevision++;
    $('kitWords').value=$('kitFile').value=$('kitResult').textContent='';
  }
  function updateKit(pf=null){
    clearMapCheck();
    $('mapCheck').open=false;
    $('mapCheck').hidden=!pf;
    acceptedMap=pf?{pf,record:data,hash:kitHash(data)}:null;
    const local=localMode()&&SH.K!==null&&SH.mode==='xor';
    $('mapKit').hidden=!local;
    if(!local)return;
    const j=Number(picker.value||0)+1,good=eligible61();
    $('kitRoute').textContent='Map split · Route '+j+' · Set '+kitSet(j);
    $('kitK').disabled=$('kitX').disabled=!good;
    $('kitProof').disabled=!pf||!good;
    $('kitStep').textContent=!good?'Restore X in Guided split before saving cards.':
      pf?'Proof accepted. Save the proof and both holders’ files before clearing this split.':
      building?'Building the public proof…':'Run the public check to enable the proof and both private check files. You can save the words now.';
  }
  function kitSave(name,body,type='application/json'){
    const link=make('a','');
    const url=URL.createObjectURL(new Blob([body],{type}));
    link.download=name;link.href=url;
    document.body.append(link);link.click();link.remove();
    setTimeout(()=>URL.revokeObjectURL(url),2000);
  }
  function receipt61(){
    const role=role61.value,j=Number(route61.value);
    if(!acceptedMap||!localMode()||data!==acceptedMap.record||!eligible61()||
       role==='P'||data.ctx!=='route '+j||data.Q!==bytesToHex(compressed(SH.Q)))return null;
    const secrets=j===1?SH.zk?.sec:routeSecrets.get(data);
    const r=secrets?.['r'+role];
    if(typeof r!=='bigint'||!opens(acceptedMap.pf['C'+role],selected61(),r,holderLow(acceptedMap.pf)))return null;
    return {format:'xor-lab-map-opening-v1',proofSHA256:acceptedMap.hash,role,opening:hex64(r)};
  }
  $('kitProof').onclick=()=>{
    if(!localMode()||!eligible61()||acceptedMap?.record!==data||!data)return;
    const j=Number(picker.value||0)+1;
    kitSave('vxs-public-map-route-'+j+'-'+acceptedMap.hash.slice(0,10)+'.json',JSON.stringify(data));
  };
  function open61(role='K',j=1){
    if(!eligible61())return;
    cardSplit=SH.KG;
    route61.replaceChildren(...allRoutes().map(r=>{
      const opt=make('option','Route '+r.j);opt.value=String(r.j);return opt;
    }));
    route61.value=String(j);role61.value=role;
    select61();card61.showModal();card61.scrollTop=0;
  }
  for(const role of ['K','X'])$('kit'+role).onclick=()=>open61(role,Number(picker.value||0)+1);
  $('paperOpen61').onclick=$('mapCard61').onclick=()=>open61();
  function save61(kind){
    if($('words61').hidden||cardSplit!==SH.KG)return;
    try{
      const value=selected61(),role=role61.value,j=Number(route61.value);
      const words=wordCodec61.encode(value),full=role==='P';
      const set=kitSet(full?1:j);
      const name=full?'Entire key P':'Share '+role;
      const stem='PRIVATE-Map '+name+' - Set '+set+(full?'':' - Route '+j);
      if(kind==='receipt'){
        const file=receipt61();
        if(!file)throw Error('Verify this route first.');
        kitSave(stem+' - check.json',JSON.stringify(file));
      }else if(kind==='pdf'){
        kitSave(stem+'.pdf',cardPDF({role,set,route:full?null:j,scalar:true},words,name),'application/pdf');
      }else kitSave(stem+'.txt',words.join(' ')+'\n','text/plain;charset=utf-8');
    }catch(err){result61(err.message,true)}
  }
  for(const kind of ['receipt','pdf','txt'])$(kind+'61').onclick=()=>save61(kind);
  $('mapCheck').ontoggle=()=>{if(!$('mapCheck').open)clearMapCheck()};
  for(const id of ['kitFile','kitWords'])$(id).oninput=()=>{holderRevision++;$('kitResult').textContent=''};
  $('kitTest').onclick=async()=>{
    const file=$('kitFile').files?.[0],text=$('kitWords').value,record=acceptedMap;
    clearMapCheck();
    const rev=holderRevision;
    try{
      if(!record||!file||file.size>2048)throw Error('Choose one map check file after verifying the proof.');
      const d=parsePublicRecord(new TextDecoder('utf-8',{fatal:true}).decode(await file.arrayBuffer()));
      if(rev!==holderRevision)return;
      if(!d||d.format!=='xor-lab-map-opening-v1'||d.proofSHA256!==record.hash||
         !['K','X'].includes(d.role)||typeof d.opening!=='string'||!/^[0-9a-f]{64}$/.test(d.opening))
        throw Error('Wrong proof or private check file.');
      const r=BigInt('0x'+d.opening),v=wordCodec61.decode(text);
      if(v<holderLow(record.pf)||v>=NN)throw Error('This value is outside the exact holder range. Rehearse recovery separately.');
      if(r>=NN||!opens(record.pf['C'+d.role],v,r,holderLow(record.pf)))throw Error('Card does not match the selected opening.');
      $('kitResult').textContent='Share '+d.role+' matches the commitment and passes the exact-word range check. Rehearse recovery separately.';
    }catch(err){
      if(rev===holderRevision)$('kitResult').textContent=err instanceof SyntaxError?'Invalid check file.':err.message;
    }
  };
