"""Build HatXOR 7.6.0 from the pinned 7.5.2 application.

Adds a witness view to Recover. It hides the word inputs, the recovery report
and the reconstructed words, and lists only results the app already tracks:
public proof, enrollment ID, route, each holder check, the recovery rehearsal
and the address match. When the expected address was filled in by the app from
this session's original or from the published demo, the view says so. No new
state is recorded, and proof formats, defaults, downloads and the standalone
verifier are unchanged.

The Classic lab defaults to the Exact profile (vxs-bp-exact-1) and lists it
first. Sigma and legacy Bulletproofs remain available. Its paper links point to
Paper I v3.6.2, including the compiled PDF.
"""
from hashlib import sha256
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
(root/'editions').mkdir(exist_ok=True)
raw = (root/'editions/hatxor_v7_5_2.html').read_bytes()
if sha256(raw).hexdigest() != '8948e5cc2857fa6d3dac5bbd721032fa32377ff1df93e9a79c41a8d5bf668a40':
    raise ValueError('Expected archived HatXOR 7.5.2')
s = raw.decode()


def patch(before, after):
    global s
    if s.count(before) != 1:
        raise ValueError('Check integration point ' + before[:90])
    s = s.replace(before, after)


def lab(before, after):
    """Patch text the way the embedded Classic lab source stores it."""
    def stored(text):
        return text.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n').replace('<', '\\u003c')
    patch(stored(before), stored(after))


# Exact is the default Classic profile and is listed first.
lab("SH.zkSys = 'bp';", "SH.zkSys = 'exact';")
lab('<select id="system6"><option value="bp">Legacy Bulletproofs</option><option value="sigma">Sigma</option>'
    '<option value="exact">Exact</option></select>',
    '<select id="system6"><option value="exact">Exact</option><option value="sigma">Sigma</option>'
    '<option value="bp">Legacy Bulletproofs</option></select>')
chip_bp = ("    '<button class=\"chip' + (bp ? ' on' : '') + '\" data-act=\"zksys-bp\"' + (busy ? ' disabled' : '') + "
           "'>Legacy Bulletproofs · ~1.1 KB</button>' +\n")
chip_sigma = ("    '<button class=\"chip' + (SH.zkSys === 'sigma' ? ' on' : '') + '\" data-act=\"zksys-sigma\"' + "
              "(busy ? ' disabled' : '') + '>Sigma protocols · ~121 KB</button>' +\n")
chip_exact = ("    '<button class=\"chip' + (ex ? ' on' : '') + '\" data-act=\"zksys-exact\"' + (busy ? ' disabled' : '') + "
              "' title=\"Paper I profile vxs-bp-exact-1\">Exact words · ~1.2 KB</button></div>');")
lab(chip_bp + chip_sigma + chip_exact,
    chip_exact.replace("</div>');", "' +\n") + chip_sigma + chip_bp.replace("' +\n", "</div>');"))

# Paper I v3.6.2, now with a compiled PDF.
lab('Paper I · Research draft v3.6.1 &nbsp;', 'Paper I · Research draft v3.6.2 &nbsp;')
lab('<p>Paper I v3.6.1 is published in the project repository under CC BY 4.0. Open the TeX source or upload the ZIP to Overleaf to typeset it.</p>',
    '<p>Paper I v3.6.2 is published in the project repository under CC BY 4.0. Read the PDF, open the TeX source or upload the ZIP to Overleaf.</p>')
lab('<div class="actions"><a href="https://github.com/hatgit/HatXOR/blob/main/paper/vxs_paper_draft_v3_6_1.tex"',
    '<div class="actions"><a href="https://github.com/hatgit/HatXOR/blob/main/paper/vxs_paper_draft_v3_6_2.pdf" '
    'target="_blank" rel="noopener noreferrer">PDF ↗</a><a href="https://github.com/hatgit/HatXOR/blob/main/paper/vxs_paper_draft_v3_6_2.tex"')
lab('blob/main/paper/vxs_overleaf_v3_6_1.zip', 'blob/main/paper/vxs_overleaf_v3_6_2.zip')

for label in ('<title>HatXOR · v7.5.2 ·', 'HatXOR <small>v7.5.2</small>'):
    patch(label, label.replace('7.5.2', '7.6.0'))

# A toggle next to the Split button on Recover.
patch('<p>Decode both shares, XOR their entropy and compute a fresh BIP39 checksum.</p></div>'
      '<button data-go="split"><i data-icon="back"></i>Split</button></div>',
      '<p>Decode both shares, XOR their entropy and compute a fresh BIP39 checksum.</p></div>'
      '<div class="actions"><button id="witnessToggle" aria-pressed="false" aria-controls="witness">'
      '<i data-icon="list"></i>Witness view</button>'
      '<button data-go="split"><i data-icon="back"></i>Split</button></div></div>')

# The witness panel replaces both Recover columns while it is open.
patch('A wrong pair can still make a valid mnemonic.</p></details>\n</article></div></section>',
      'A wrong pair can still make a valid mnemonic.</p></details>\n</article></div>\n'
      '<article id="witness" hidden>\n'
      '<div class="between"><h2>Witness view</h2><span class="tag">Words hidden</span></div>\n'
      '<p>Results of checks already run in this tab. No words, private files or addresses are shown, '
      'and nothing new is checked here.</p>\n'
      '<div id="witnessRows" role="status" aria-live="polite"></div>\n'
      '<p id="witnessNote"></p>\n'
      '<button class="wide" id="witnessClose"><i data-icon="eye"></i>Show recovery inputs</button>\n'
      '</article></section>')

patch('#observations strong.bad{background:#ffede9;color:#942e1d}',
      '#observations strong.bad{background:#ffede9;color:#942e1d}\n'
      '#recover .intro .actions{display:flex;gap:8px;flex-wrap:wrap}\n'
      '#witness{max-width:720px}\n'
      '#witnessRows>div{padding:10px 0;display:flex;justify-content:space-between;align-items:center;gap:10px;'
      'border-top:1px solid var(--line);font-size:14px}\n'
      '#witnessRows small{display:block;color:var(--soft);font-size:12px;margin-top:2px}\n'
      '#witnessRows small.demo{color:#8a4b12}\n'
      '#witnessRows strong{border-radius:7px;padding:4px 8px;font-size:12px;text-align:center;background:#eef1ef;'
      'max-width:48%;flex:none}\n'
      '#witnessRows strong.ok{background:#dcf6e6;color:#13563f}\n'
      '#witnessRows strong.bad{background:#ffede9;color:#942e1d}')

# Redraw whenever the existing checks change.
patch("  $('checks').replaceChildren(...lines);\n  addressStatus();\n}",
      "  $('checks').replaceChildren(...lines);\n  addressStatus();\n  drawWitness();\n}")

patch("  if(credited){separate=null;return}\n  const verdict=v=>v==null?'unconfirmed':v?'matched':'mismatch';\n"
      "  separate={words:'passed',original:verdict(match),address:walletError?'unavailable':verdict(address)};\n}",
      "  if(credited){separate=null;drawWitness();return}\n  const verdict=v=>v==null?'unconfirmed':v?'matched':'mismatch';\n"
      "  separate={words:'passed',original:verdict(match),address:walletError?'unavailable':verdict(address)};\n"
      "  drawWitness();\n}")

patch("$('saveReport').onclick=()=>download(JSON.stringify(snapshot(),null,2),'hatxor-local-report.json');",
      "$('saveReport').onclick=()=>download(JSON.stringify(snapshot(),null,2),'hatxor-local-report.json');\n"
      r"""// Witness view. Reads the existing evidence only; shows no words, files or addresses.
const witnessNames={proof:'Public proof',target:'Enrollment ID',route:'Route',A:'Holder A check',
  B:'Holder B check',recovery:'Recovery rehearsal',address:'Address match'};
function addressOrigin(){
  const from=sources.address;
  if(evidence.address!=null){
    if(from==='Session reference')return ['Autofilled from this demo’s original. Not an independent reference.',true];
    if(from==='Published example')return ['Autofilled with the published BIP84 demo address.',true];
    return ['Entered by hand.',false];
  }
  if($('expectedAddress').value.trim()&&(localAddress||addressExample))
    return ['The expected address was autofilled from the demo. '+
      (separate?'Its result is in the separate rehearsal below.':'Not compared yet.'),true];
  return ['',false];
}
function drawWitness(){
  if($('witness').hidden)return;
  const rows=statusRows().map(({key,status,source})=>{
    const row=node('div'),label=node('span',witnessNames[key]);
    let detail=source,demo=false;
    if(key==='address'){const [text,auto]=addressOrigin();if(text){detail=text;demo=auto}}
    if(detail)label.append(node('small',detail,demo?'demo':''));
    row.append(label,node('strong',status,evidence[key]===true?'ok':evidence[key]===false?'bad':''));
    return row;
  });
  $('witnessRows').replaceChildren(...rows);
  $('witnessNote').textContent=(separate?'Separate rehearsal · not linked to the public proof. Word checks '+
    separate.words+'. Original '+separate.original+'. Address '+separate.address+'. ':'')+guidance();
}
function witnessView(open){
  $('witness').hidden=!open;
  $('recover').querySelector('.layout').hidden=open;
  $('witnessToggle').setAttribute('aria-pressed',String(open));
  if(open&&$('popup').open)$('popup').close();
  drawWitness();
  (open?$('witness'):$('witnessToggle')).scrollIntoView({block:'nearest'});
}
$('witnessToggle').onclick=()=>witnessView($('witness').hidden);
$('witnessClose').onclick=()=>witnessView(false);
$('recover').addEventListener('input',drawWitness);
$('applyPublished').addEventListener('click',drawWitness);""")

if __name__ == '__main__':
    (root/'editions/hatxor_v7_6.html').write_text(s)
