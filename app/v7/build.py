"""Compile the v7 offline lab, including the full original key and triplet canvases."""
import hashlib
import json
from pathlib import Path

base=Path(__file__).resolve().parent
root=base.parents[1]
(root/'editions').mkdir(exist_ok=True)
def read(name):
    return (base/name).read_text(encoding='utf8')
def pinned(path,digest):
    b=(base/path).read_bytes()
    if hashlib.sha256(b).hexdigest()!=digest:
        raise ValueError(f'Expected pinned input {path}')
    return b.decode('utf8')
def library():
    d=pinned('../v6_1/english.txt','2f5eed53a4727b4bf8880d8f3f199efc90e58503646d9ff8eff3a2ed3b24dbda')
    codec=read('codec.js').replace('@@DICTIONARY@@',json.dumps(d.splitlines()))
    license='/* English BIP39 via @scure/bip39\n'+read('../v6_1/WORDLIST_LICENSE.txt')+'*/'
    return '\n'.join((read('../v6bip39/primitives.js'),license,codec,read('proof.js'),read('model.js')))
def maps():
    html=pinned('../../xor_key_share_map_v6_1.html','ec59319b5e97e5dcc3150f9bbb49383abe7d9069ba97a04dae6acb4faf956711')
    def patch(before,after):
        nonlocal html
        if html.count(before)!=1:
            raise ValueError('Map integration point changed: '+before[:55])
        html=html.replace(before,after)
    patch('</style>',read('classic.css')+'\n</style>')
    patch('    get n() { return n; }',read('trace.js')+'\n    get n() { return n; }')
    patch("  renderLesson();show('guide',false);","  renderLesson();show('map',false);\n"+read('classic.js'))
    patch('  VIEW = v;', "  VIEW = v;\n  window.mapModeChanged?.(v);")
    patch("  function traceSet() {", read('trace-controls.js'))
    patch("    K = v; mark = null;", "    labelTrace(null); K = v; mark = null;")
    patch("  function useSplit(role) {", """  function useSplit(role) {
    if(trace7){
      const i=['P','K','X'].indexOf(role),values=trace7.map(t=>t.v);
      TRI.focusNumber(values[i],n,values.filter((_,j)=>j!==i),values);
      return;
    }""")
    patch("const lab = t.r ?", "const lab = t.r === 'E' ? 'Original E' : t.r ?")
    patch("ctx.fillText(split && split.routes", "ctx.fillText(!trace7 && split && split.routes")
    patch("if (split && mode === 'text')", "if ((split||trace7) && mode === 'text')")
    patch("const r = roleOf(B.v[k]); if (!r) continue;", "const r = trace7 ? trace7.filter(t=>t.v===B.v[k]).map(t=>t.r).join('/') : roleOf(B.v[k]); if (!r) continue;")
    patch("ctx.fillStyle = roleCol(r); ctx.fillRect(x, y - hh", "ctx.fillStyle = trace7 ? trace7.find(t=>t.v===B.v[k]).c : roleCol(r); ctx.fillRect(x, y - hh")
    patch("  $('t_tokey').addEventListener('click', () => {","""  $('t_tokey').addEventListener('click', () => {
    if(K!==null && (trace7||n!==256) && window.v7map)return window.v7map.toKey();""")
    patch("if (VIEW !== 'key') return;                   /* hidden behind another view */", "if (VIEW !== 'key' || !view.clientWidth || !view.clientHeight) return;")
    patch("  function render(fast) {\n    if (VIEW !== 'tri') return;", "  function render(fast) {\n    if (VIEW !== 'tri' || !canvas.clientWidth || !canvas.clientHeight) return;")
    patch("    if (top < 0n) cam.cy -= top;", "    if (top < 0n) { if(halfR<1000){cam.cy=0n;cam.oy=halfR;}else cam.cy-=top; }")
    patch("    if (left < 0n) cam.cx -= left;", "    if (left < 0n) { if(halfC<1000){cam.cx=0n;cam.ox=halfC;}else cam.cx-=left; }")
    patch("    workspace=name;", "    workspace=name;\n    window.labModeChanged?.(name);")
    patch('<a class="sh-back"', '<a target="_blank" rel="noopener noreferrer" class="sh-back"')
    patch('<h1>Bitcoin Key Map <span','<h1><span id="mapLabel7">Bitcoin Key Map</span> <span')
    return html
def render():
    src=read('page.html')
    values={'STYLE':read('../v6bip39/style.css')+read('style.css'),'LIB':library(),
        'EXAMPLE':json.dumps(read('../v6bip39/public-example.json').strip()),
        'CLASSIC':json.dumps(maps(),ensure_ascii=False).replace('<',r'\u003c'),
        'UI':read('ui.js'),'REPORT':read('report.js'),'MAPS':read('maps.js'),'PANEL':read('panel.html')}
    for name,v in values.items():
        mark='@@'+name+'@@'
        assert src.count(mark)==1 and '</script' not in v
        src=src.replace(mark,v)
    return src
if __name__=='__main__':
    out=root/'editions/xor_key_share_map_v7.html'
    out.write_text(render(),encoding='utf8')
    print(out.name,out.stat().st_size,'bytes')
