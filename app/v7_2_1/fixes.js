// HatXOR 7.2.1 review fixes for the outer document. See claude-security-bindings.md.
// N-2: a random local label, so file names do not repeat the public enrollment ID.
// It stays fixed for one split, so Share A, Share B and their files still match.
function labelOf(s){
  if(!s.label)s.label=bytesToHex(secureFill(new Uint8Array(5)));
  return s.label;
}
// N-1: the original words bypass both shares, so opening them takes a second press.
function disarmOriginal(){
  const b=document.querySelector('[data-wcard="E"]');
  if(b){delete b.dataset.armed;b.textContent='Original words'}
}
