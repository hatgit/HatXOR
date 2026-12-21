  // The classic key split and the mnemonic split use different role names.
  let trace7=null;
  const roleButtons=['P','K','X'].map(r=>$('t_use'+r));
  const roleCaption=roleButtons[0].previousElementSibling;
  const multiLabel=$('t_multi').parentElement;
  const note7=multiLabel.parentElement.nextElementSibling;
  const classicTitles=roleButtons.map(b=>b.title);
  const classicNote=note7.textContent;
  function labelTrace(rows){
    if(!rows&&!trace7)return;
    trace7=rows;
    const labels=rows?['E','A','B']:['P','K','X'];
    roleCaption.textContent=rows?'Mnemonic split':'Key split';
    multiLabel.title='Trace '+labels.join(', ')+' together';
    multiLabel.querySelectorAll('span').forEach((span,i)=>span.textContent=labels[i]);
    roleButtons.forEach((b,i)=>{
      b.textContent=(i?'Share ':rows?'Original ':'')+labels[i];
      b.title=rows?'Trace '+b.textContent+' in the selected mnemonic pair':classicTitles[i];
    });
    note7.textContent=rows?'A ⊕ B = E. Select any of the three values to inspect its list of pairs. Repeated values share a trace.':classicNote;
    const hint=$('v7hint');
    if(hint&&document.body.classList.contains('v-tri'))hint.textContent=rows?
      'Mnemonic pair selected. The outlined cell contains the original and both shares.':
      'Trace any value through its unordered triples. Use the page controls to inspect pairs.';
  }
  function traceSet() {
    if(trace7&&multi)return trace7;
