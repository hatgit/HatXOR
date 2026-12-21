    get mnemonic(){return trace7?.map(t=>t.v);},
    get cell(){return mark?tripleAt(mark.col,mark.row):null;},
    get selected(){return K;},
    focusNumber(value,width,pair,traces){
      ensureInitQuiet();
      if(K===value && n===width && !pair && !trace7 && mark)return;
      cancelAnimationFrame(anim);
      if(n!==width)setN(width,true);
      $('t_keymsg').textContent='';
      setKey(value,{role:roleOf(value)});
      if(pair){
        const [a,b]=pair;
        if(traces){
          labelTrace(traces.map((v,i)=>({v,r:['E','A','B'][i],c:['#ffb048','#cf9dff','#82ebae'][i]})));
          multi=true;$('t_multi').checked=true;
        }
        mark=locate(a,b);
        page=entryIndex(value,a,b)/BigInt(PS);
        updateList();
        flyTo(mark.col,mark.row);
      }else if(width<=8)fit();
      else flyKey();
    },
