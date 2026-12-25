"""Build XOR Lab 7.1.1 from the reproducible 7.1 release."""
from pathlib import Path
from hashlib import sha256

root = Path(__file__).resolve().parents[2]
(root/'editions').mkdir(exist_ok=True)
def render():
    source = (root/'editions/xor_key_share_map_v7_1.html').read_bytes()
    if sha256(source).hexdigest() != '5715b006b32a05d9cf7c2755fa026af38217c180ddd65e834de32dba58e568f6':
        raise ValueError('Rebuild v7.1 first with python3 -B app/v7_1/build.py')
    html = source.decode()
    def edit(old, new):
        nonlocal html
        if html.count(old) != 1:
            raise ValueError('Unexpected v7.1 integration point: '+old[:70])
        html = html.replace(old,new)

    edit('XOR Lab · v7.1 ·','XOR Lab · v7.1.1 ·')
    edit('XOR Lab <small>v7.1</small>', 'XOR Lab <small>v7.1.1</small>')
    edit('Research draft v2 &nbsp;', 'Paper I · Research draft v3.1 &nbsp;')
    edit('paper/vxs_overleaf_v2.zip','paper/vxs_overleaf_v3_1.zip')
    edit('paper/vxs_paper_draft_v2.tex','paper/vxs_paper_draft_v3_1.tex')
    edit('Reading PDF ↗','Archived v2 PDF ↗')
    edit('Open the files alongside this app in the complete research package.', 'The ZIP and TeX source are Paper I v3.1. The older PDF is for comparison. These links require the extracted companion files.')
    # Changing the pair or running a different rehearsal retires the earlier pair results.
    edit('function resetResults(){',"""function retireRehearsal(){
  if(evidence.recovery==null&&evidence.address==null)return;
  evidence.recovery=null;evidence.address=null;paintChecks();
}
function resetResults(){""")
    edit("  manual=v;showPublishedOption();","  if(manual!==v)retireRehearsal();\n  manual=v;showPublishedOption();")
    edit("  if(e.id==='net'||e.id==='type')pathDefault();","""  if(['pickA','pickB','typedA','typedB','localCompare'].includes(e.id))retireRehearsal();
  if(e.id==='net'||e.id==='type')pathDefault();""")
    edit("  if(session.routes.length===1){split(session);showRoute();}", """  retireRehearsal();
  if(session.routes.length===1){
    split(session);
    for(const id of ['route','pickA','pickB'])routeOptions($(id));
    $('routeTag').textContent='Route '+current+' / '+session.routes.length;
  }""")
    edit("  resetResults();$('reports').replaceChildren();","  retireRehearsal();resetResults();$('reports').replaceChildren();")
    edit("The verification report was unchanged. Only the verified record’s own local pair can update it.", "The rehearsal and address checks remain unconfirmed for the verified record. Use its exact local pair.")
    edit("  if(!manual){\n    const n=String(route.n);","  if(manual)setManual(false);\n  {\n    const n=String(route.n);")
    edit("  const target=manual?$('auto'):$('expectedAddress');","  const target=$('expectedAddress');")
    edit("Last checks for this record in this tab. Only a rehearsal of the exact local pair counts here.", "Only a rehearsal of this record’s exact local pair counts here. Changing the pair or starting a rehearsal clears the prior recovery and address results.")
    # Downloading the local proof must never turn a failed comparison into a local pass.
    edit("$('save').onclick=()=>{loadPublic(active().proof,true);exportPublic();page('verify');describe(unpack(raw))};", """$('save').onclick=()=>{
  const file=active()?.proof;
  if(!file)return;
  const d=unpack(file);
  download(file,'vxs-public-'+d.id.slice(0,10)+'-route-'+d.route+'.json');
  if(file===raw)page('verify');
  else report('saveNotice','Saved the selected route. Your separate verification record and expectations are unchanged.','note');
};""")
    edit('<p>Open each share card to save its private check file.</p>', '<p>Open each share card to save its private check file.</p><div id="saveNotice" role="status" hidden></div>')
    edit("  hideBits();clearRehearsal();","  report('saveNotice');hideBits();clearRehearsal();")
    edit("  card=null;$('copy').value='';", """  card=null;
  for(const id of ['cardTag','cardNote','cardFoot'])$(id).textContent='';
  $('copy').value='';""")
    edit("  if(!r)return;\n  const num=countFor(session.width);","""  if(!r){
    for(const id of ['source','routeTag','wordBits'])$(id).textContent='';
    $('issued').hidden=true;
    return;
  }
  const num=countFor(session.width);""")
    edit("  if(r.proof){loadPublic(r.proof,true);page('verify');$('verifyBtn').click();return}", """  if(r.proof){
    if(raw!==r.proof)loadPublic(r.proof,true);
    page('verify');
    if(!verified)$('verifyBtn').click();
    return;
  }""")
    # A declined private check should be clearly distinguished from an unchecked field.
    edit("  const file=await smallFile($('opening').files[0]);", """  const chosen=$('opening').files[0];
    ensure(chosen,'Choose the private check file for this holder.');
    const file=await smallFile(chosen);""")
    return html

if __name__ == '__main__':
    out = root/'editions/xor_key_share_map_v7_1_1.html'
    out.write_text(render(), encoding='utf8')
    print(out.name, out.stat().st_size, 'bytes')
