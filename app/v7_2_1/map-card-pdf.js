// Single-card PDF writer for map cards, from Codex's app/v7_2/cards.js at 6cadce3.
function cardPDF(c,words,title){
  let stream='';
  function line(x,y,size,text,bold=false,color='0.09 0.17 0.16'){
    const safe=String(text).replace(/[\\()]/g,'\\$&');
    stream+=color+' rg BT /'+(bold?'B':'R')+' '+size+' Tf '+x+' '+y+' Td ('+safe+') Tj ET\n';
  }
  const share=c.scalar?c.role!=='P':c.role==='A'||c.role==='B';
  const accent=c.role==='A'?'0.35 0.20 0.57':c.role==='B'?'0.58 0.24 0.05':'0.03 0.35 0.29';
  stream+=accent+' rg 42 744 528 5 re f\n';
  line(42,718,11,'HATXOR     /     PRIVATE     /     RESEARCH DEMO ONLY',true,accent);
  line(42,668,32,title,true);
  line(42,642,12,(c.set?'Set '+c.set:'Local rehearsal')+(c.route?'    /    Route '+c.route:'')+'    /    '+words.length+' English words');
  line(42,609,12,share?'For holder '+c.role+' only. Keep separate from the other share.':'Full mnemonic. Anyone with these words can bypass the split.',true,accent);
  line(42,588,11,c.scalar?'BIP39 encoding of 32 bytes. Do not use wallet seed import.':c.published?'Public teaching example. The two shares are identical. Never fund it.':'Read each row from left to right. Never fund a demonstration wallet.');
  words.forEach((word,i)=>{
    const x=42+(i%3)*176,y=528-Math.floor(i/3)*(words.length===24?48:76);
    stream+='0.94 0.96 0.95 rg '+x+' '+(y-11)+' 164 36 re f\n';
    line(x+9,y,11,String(i+1).padStart(2,'0'),true,accent);
    line(x+34,y,15,word,true);
  });
  line(42,125,11,c.scalar?(share?'Decode K and X from the same set and route. XOR their bytes to recover P.':'This card encodes the entire private key P. Keep it secret.'):share?'Recover with Share '+(c.role==='A'?'B':'A')+' from the same set and route using XOR.':'Protect the entire phrase. This file contains no passphrase.',true);
  line(42,103,11,c.scalar?(share?'The private check file is for verification. Store each card separately.':'Decode the words directly to 32 bytes. Never share this card.'):share?'Keep your private check file separately from the public proof.':'A recovered mnemonic still requires an independent wallet check.');
  line(42,66,10,'Downloads, cloud folders and print queues can retain copies.',false,accent);
  const objects=[
    '<< /Type /Catalog /Pages 2 0 R >>',
    '<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
    '<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /R 4 0 R /B 5 0 R >> >> /Contents 6 0 R >>',
    '<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>',
    '<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>',
    '<< /Length '+stream.length+' >>\nstream\n'+stream+'endstream'
  ];
  let pdf='%PDF-1.4\n',xref='xref\n0 7\n0000000000 65535 f \n';
  objects.forEach((body,i)=>{
    xref+=String(pdf.length).padStart(10,'0')+' 00000 n \n';
    pdf+=(i+1)+' 0 obj\n'+body+'\nendobj\n';
  });
  const at=pdf.length;
  return pdf+xref+'trailer\n<< /Size 7 /Root 1 0 R >>\nstartxref\n'+at+'\n%%EOF\n';
}
