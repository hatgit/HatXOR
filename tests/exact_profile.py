"""Functional checks only. All data are disposable. Run from the repository root."""
from pathlib import Path
import sys
from copy import deepcopy
from hashlib import sha256

root = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from verifier import check as v, exact as e
from verifier.prove_exact import prove,witness

def require(ok):
    if not ok:
        raise ValueError('unexpected test result')

def reject(fn,*args):
    try:
        fn(*args)
    except v.InvalidProof:
        return
    raise ValueError('expected rejection')

def constraints(wires,values):
    W=dict(zip('LRO',wires))
    if not all((l*r-o)%e.n==0 for l,r,o in zip(*wires)):
        return False
    for c,vs,terms in e.rows():
        if (sum(W[a][i]*b for a,i,b in terms)-c-e.dot(vs,values))%e.n:
            return False
    return True

def main():
    fixture=v.read_proof(root/'specification/exact/public.json')
    require(e.digest().hex()=='51d9eaf76221ad2ec505398658b26a02e5669f7135a38b0fc79368eb9a751d6f')
    v.verify(fixture,fixture['Q'],'disposable route 1')
    for ctx in ('\ud800','\udfff','a\ud800b'):
        reject(v.verify,{**fixture,'ctx':ctx})
    m=e.manifest()
    require(e.canonical(m)==(root/'specification/exact/circuit.json').read_bytes())
    m['constraints'][0][0]+=1
    changed=sha256(e.canonical(m)).hexdigest()
    require(changed!=e.digest().hex())
    for name,val in [('circuit',changed),('system','unknown'),('system','bulletproofs-v1'),
                     ('ctx','other'),('L',fixture['L'][:10]),('a',fixture['b']),
                     ('Q',fixture['CX']),('extra',1),('zq','00'*32)]:
        reject(v.verify,{**fixture,name:val})
    # Recompute with a different locally supported digest and matching metadata.
    # This checks that the prefix itself, beyond the file field, binds the circuit.
    original=e.digest
    try:
        e.digest=lambda:bytes.fromhex(changed)
        reject(v.verify,{**fixture,'circuit':changed})
    finally:
        e.digest=original
    print('PASS fixture, encoding, profile, context, transcript and circuit binding',flush=True)
    for k,x in [(0,1),(1,0),(2,2),(1,e.n-1),(e.n,2),(1,e.n),(1<<255,(1<<255)-1)]:
        reject(witness,k,x)
    for k,x in [(1,2),(e.n-1,64),(1<<128,(1<<128)-1),(1,(1<<255))]:
        vals=[k,x,k^x]
        vectors=witness(k,x)
        require(constraints(vectors,vals))
        for j in range(3):
            for off in (0,128,256,257):
                modified=deepcopy(vectors)
                i=768+258*j+off
                modified[0][i]^=1
                modified[2][i]=modified[0][i]*modified[1][i]%e.n
                require(not constraints(modified,vals))
    print('PASS all gates and rows, range limits and changed slack, carry and inverse wires',flush=True)
    ctx='pair 1'
    k,x=1,e.n-2
    key=v.enc(v.mul(k^x,v.G)).hex()
    record,files=prove(k,x,ctx)
    ref=sha256(e.canonical(record)).hexdigest()
    for role,file in zip(('K','X'),files):
        e.holder(record,role,file,key,ctx,ref)
    check=lambda file:e.holder(record,'K',file,key,ctx,ref)
    reject(check,files[1])
    for name,val in [('word',format(e.n+k,'064x')),('word','00'*32),('word','01'),
                     ('word',v.be32(3).hex()),('opening',v.be32((int(files[0]['opening'],16)+1)%e.n).hex()),
                     ('ref','00'*32)]:
        reject(check,{**files[0],name:val})
    reject(e.holder,record,'K',files[0],fixture['Q'],ctx,ref)
    reject(e.holder,record,'K',files[0],key,'other',ref)
    print('PASS fresh proof, both holders, noncanonical and altered words, role, opening, record, key and context')

if __name__=='__main__':
    main()
