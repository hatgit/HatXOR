"""Build the offline guided edition from the archived v7 release, without modifying v7."""
from pathlib import Path
import hashlib

base = Path(__file__).resolve().parent
root = base.parents[1]
(root/'editions').mkdir(exist_ok=True)

def render():
    source = (root / 'editions/xor_key_share_map_v7.html').read_bytes()
    if hashlib.sha256(source).hexdigest() != '33452173852de7bb24d77be3323af68456fdfab91ae2742bdaa451828af7ed80':
        raise ValueError('Expected the archived v7 HTML. Rebuild with app/v7/build.py first.')
    html = source.decode('utf8')
    def replace(before, after):
        nonlocal html
        if html.count(before) != 1:
            raise ValueError('Unexpected integration point: '+before[:60])
        html = html.replace(before, after)

    def read(name):
        return (base/name).read_text(encoding='utf8')

    replace('XOR Lab · v7 ·','XOR Lab · v7.1 ·')
    replace('XOR Lab <small>v7</small>','XOR Lab <small>v7.1</small>')
    replace('</style>',read('tour.css')+'\n</style>')
    replace('<button class="lite" id="safety">','''<button id="tourToggle" aria-label="Guided tour" aria-haspopup="dialog" aria-controls="tour" aria-expanded="false"><svg width="16" height="16" viewBox="0 0 20 20" fill="none" aria-hidden="true"><circle cx="10" cy="10" r="9" stroke="currentColor" stroke-width="1.5"/><path fill="currentColor" d="M8 5.5 14.5 10 8 14.5Z"/></svg>Tour</button><button class="lite" id="safety">''')
    replace('<dialog id="wait"',read('tour.html')+'\n<dialog id="wait"')
    replace('<div id="checks"></div><p>Last checks for this record in this tab. A rehearsal counts here only for the same local pair. An address requires a separate expectation. Editing the target or verifying again resets this report.</p>', '''<div id="checks"></div>
<div id="addressStatus"><div><strong id="addressTitle"></strong><p id="addressReason"></p></div><div class="row wraprow"><button id="addressJump">Check address</button><button class="lite" id="addressTour">Try the tour</button></div></div>
<p>Last checks for this record in this tab. Only a rehearsal of the exact local pair counts here. Editing the proof target or verifying again resets the report.</p>''')
    replace('id="expectedAddress" placeholder=', 'id="expectedAddress" aria-describedby="addressHelp" placeholder=')
    replace('<button class="primary wide" id="restore">','''<p id="addressHelp">Use a demo address saved independently for this network, type, path and passphrase. Leave blank to skip. Copying the recovered address back here would only compare it with itself.</p>
<button id="applyPublished" class="wide" hidden>Load BIP84 address and settings · public zero demo</button>
<button id="addressPractice" class="lite">Practice with a published address</button>
<button class="primary wide" id="restore">''')
    replace('<details><summary>How the address is checked</summary>', '''<p id="linkResult" hidden></p><button id="backChecks" class="wide" hidden>Return to verification report<i data-icon="arrow"></i></button>
<details><summary>How the address is checked</summary>''')
    replace("  $('checks').replaceChildren(...lines);","  $('checks').replaceChildren(...lines);\n  addressStatus();")
    replace("  evidence.recovery=match;evidence.address=address;paintChecks();","  evidence.recovery=match;evidence.address=address;paintChecks();return true;")
    replace("  restored=null;$('recovered').hidden=true;","  restored=null;$('recovered').hidden=true;\n  $('backChecks').hidden=true;$('linkResult').hidden=true;")
    replace("  manual=v;setPressed('manual',v);", "  manual=v;showPublishedOption();setPressed('manual',v);")
    replace("  if(e.id==='net'||e.id==='type')pathDefault();","""  if(e.id==='net'||e.id==='type')pathDefault();
  showPublishedOption();
  if(['net','type','path','pass','expectedAddress'].includes(e.id)&&evidence.address!=null){
    evidence.address=null;paintChecks();
  }""")
    replace("    recordRun(match,got&&wanted?got===wanted:null);","""    const credited=recordRun(match,got&&wanted?got===wanted:null);
    reportRecovery(credited,walletError,wanted,got);""")
    replace("item('Independently supplied address',!wanted?'No address supplied'", "item('Expected address',!wanted?'No address supplied · optional check skipped'")
    replace("  if(view!=='explore'||e.target.closest?.('input,textarea,select,dialog')","  if($('tour').open||view!=='explore'||e.target.closest?.('input,textarea,select,dialog')")
    replace("  report('error');$('jobTitle').textContent=title;", "  if(!$('tour').open)report('error');$('jobTitle').textContent=title;")
    replace("  if(job)job.cancel=true;\n  reset(null);","  if(job)job.cancel=true;\n  endTour();reset(null);")
    replace("mapFour(5);loss();",read('tour.js')+"\nmapFour(5);loss();")
    return html

if __name__ == '__main__':
    out=root/'editions/xor_key_share_map_v7_1.html'
    out.write_text(render(),encoding='utf8')
    print(out.name,out.stat().st_size,'bytes')
