"""Build HatXOR 7.5.1, the first public edition, from the pinned 7.5.0 application.

Only text changes. The manuscript and implementation guide links point at
the public repository, the paper label moves to v3.5.2 and the version label
changes. Scripts outside the Classic lab, proof formats and the standalone
verifier are unchanged.
"""
from hashlib import sha256
from pathlib import Path
import re

here = Path(__file__).resolve().parent
root = here.parents[1]
(root/'editions').mkdir(exist_ok=True)
raw = (root/'editions/hatxor_v7_5.html').read_bytes()
if sha256(raw).hexdigest() != '2a872d2e67049de9f445cb030610abf41b202c7710ad6e1a66416311aec3d0b9':
    raise ValueError('Expected archived HatXOR 7.5.0')
s = raw.decode()


def patch(before, after):
    global s
    if s.count(before) != 1:
        raise ValueError('Check integration point ' + before[:90])
    s = s.replace(before, after)


def lab(text):
    """Escape text the way the embedded Classic lab source stores it."""
    return text.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n').replace('<', '\\u003c')


for label in ('<title>HatXOR · v7.5.0 ·', 'HatXOR <small>v7.5.0</small>'):
    patch(label, label.replace('7.5.0', '7.5.1'))

GUIDE = 'https://github.com/hatgit/HatXOR/blob/main/examples/IMPLEMENTATION.md'
PAPER = 'https://github.com/hatgit/HatXOR/blob/main/paper/'
patch(lab('<a href="examples/IMPLEMENTATION.md" download>Implementation guide ↓</a>'),
      lab('<a href="' + GUIDE + '" target="_blank" rel="noopener noreferrer">Implementation guide ↗</a>'))

# The frozen 7.2.1 source names a private review file in a comment. Drop the reference from the shipped app.
note = re.search(r'// HatXOR 7\.2\.1 review fixes for the outer document\. See [a-z-]+\.md\.', s)[0]
patch(note, '// HatXOR 7.2.1 review fixes for the outer document.')

patch(lab('Paper I · Research draft v3.5.1 &nbsp;'), lab('Paper I · Research draft v3.5.2 &nbsp;'))
patch(lab('<p>The ZIP and TeX source are Paper I v3.5.1. The older PDF is for comparison. '
          'These links require the extracted companion files.</p>\n'
          '        <div class="actions"><a href="paper/vxs_overleaf_v3_5_1.zip" download>Overleaf ZIP ↓</a>'
          '<a href="paper/vxs_paper_draft_v2.pdf" target="_blank" rel="noopener">Archived v2 PDF ↗</a>'
          '<a href="paper/vxs_paper_draft_v3_5_1.tex" download>LaTeX source ↓</a></div>'),
      lab('<p>Paper I v3.5.2 is published in the project repository under CC BY 4.0. '
          'Open the TeX source or upload the ZIP to Overleaf to typeset it.</p>\n'
          '        <div class="actions"><a href="' + PAPER + 'vxs_paper_draft_v3_5_2.tex" target="_blank" rel="noopener noreferrer">LaTeX source ↗</a>'
          '<a href="' + PAPER + 'vxs_overleaf_v3_5_2.zip" target="_blank" rel="noopener noreferrer">Overleaf ZIP ↗</a></div>'))

if re.search(r'href=\\?"(paper|examples)/', s):
    raise ValueError('Relative companion link remains')

if __name__ == '__main__':
    (root/'editions/hatxor_v7_5_1.html').write_text(s)
