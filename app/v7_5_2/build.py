"""Build HatXOR 7.5.2 from the pinned 7.5.1 application.

Only displayed text and links change, all inside the Classic lab apart from the
version label. The lab explains when additive sharing is simpler and what its
public check discloses, labels the original Bulletproofs format as legacy, lists
the Exact profile and links Paper I v3.6.1. Defaults, proof formats and the
standalone verifier are unchanged.
"""
from hashlib import sha256
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
(root/'editions').mkdir(exist_ok=True)
raw = (root/'editions/hatxor_v7_5_1.html').read_bytes()
if sha256(raw).hexdigest() != 'f68b2015c5c838cf8d67d5257a6b1e65f89895167022cd8332903335919095b8':
    raise ValueError('Expected archived HatXOR 7.5.1')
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


for label in ('<title>HatXOR · v7.5.1 ·', 'HatXOR <small>v7.5.1</small>'):
    patch(label, label.replace('7.5.1', '7.5.2'))

# When to choose additive sharing, next to the split method.
lab('an additive split follows the group law">Additive mod n</button>\n      </div>\n    </div>',
    'an additive split follows the group law">Additive mod n</button>\n      </div>\n    </div>\n'
    '    <div class="sub">For a new raw-key format, adding shares modulo n is simpler. '
    'This lab studies the case where a format requires XOR.</div>')

# What the additive public check discloses.
lab("This is how MPC wallets and FROST verify shares.'",
    "Publishing K·G and X·G links both shares to P·G and lets anyone test a guessed share.'")
lab("For additive shares the public check above already is the proof: ' +\n"
    "    'K·G + X·G = P·G follows from the group law, so anyone can verify the split from public data. XOR shares are the hard ' +\n"
    "    'case, and the proof for them is built when you switch back to XOR.",
    "For additive shares, K·G + X·G = P·G follows from the group law, so anyone can check ' +\n"
    "    'the split from public data. The check needs K·G and X·G to be public. Hiding commitments would avoid that, but this lab ' +\n"
    "    'does not implement them for additive shares. Switch back to XOR to build a proof from hiding commitments.")

# The paper keeps the original Bulletproofs format only as a comparison.
lab("'>Bulletproofs · ~1.1 KB</button>'", "'>Legacy Bulletproofs · ~1.1 KB</button>'")
lab('<option value="bp">Bulletproofs</option>', '<option value="bp">Legacy Bulletproofs</option>')
lab("z.sys === 'bp' ? 'Bulletproofs' : 'Sigma') + ' proof: <b>'",
    "z.sys === 'bp' ? 'Legacy Bulletproofs' : 'Sigma') + ' proof: <b>'")
lab('produces a public sigma-v2 or bulletproofs-v1 record.',
    'produces a public sigma-v2, vxs-bp-exact-1 or legacy bulletproofs-v1 record.')
lab('<tr><th>Bulletproofs</th><td>1,149</td></tr>',
    '<tr><th>Exact</th><td>1,215</td></tr><tr><th>Legacy Bulletproofs</th><td>1,149</td></tr>')
lab('The circuit uses 512 bit checks and 256 products, padded to 1,024 gates.',
    'The Exact circuit uses 1,542 gates, padded to 2,048, and checks that K, X and K ⊕ X are valid keys. '
    'The legacy circuit uses 768 gates, padded to 1,024, and omits those range checks. '
    'Paper I keeps it only as a comparison.')

lab('Paper I · Research draft v3.5.2 &nbsp;', 'Paper I · Research draft v3.6.1 &nbsp;')
lab('<p>Paper I v3.5.2 is published', '<p>Paper I v3.6.1 is published')
for name in ('vxs_paper_draft_v{}.tex', 'vxs_overleaf_v{}.zip'):
    lab('blob/main/paper/' + name.format('3_5_2'), 'blob/main/paper/' + name.format('3_6_1'))

if __name__ == '__main__':
    (root/'editions/hatxor_v7_5_2.html').write_text(s)
