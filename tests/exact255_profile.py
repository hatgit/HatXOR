"""Functional checks for the experimental 255-bit profile. All data are disposable.
Run from the repository root."""
from pathlib import Path
import sys
from copy import deepcopy
from hashlib import sha256

root = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from verifier import check as v, exact as e, exact255 as f
from verifier.prove_exact255 import prove, witness, split, new_key

def require(ok, what='unexpected test result'):
    if not ok:
        raise ValueError(what)

def reject(fn,*args,**kw):
    try:
        fn(*args,**kw)
    except v.InvalidProof:
        return
    raise ValueError('expected rejection')

def constraints(wires,values):
    W=dict(zip('LRO',wires))
    if not all((l*r-o)%f.n==0 for l,r,o in zip(*wires)):
        return False
    for c,vs,terms in f.rows():
        if (sum(W[a][i]*b for a,i,b in terms)-c-f.dot(vs,values))%f.n:
            return False
    return True

def main():
    n, LIMIT = f.n, f.LIMIT
    require(len(f.rows())==1539 and f.ACTIVE==768 and f.N==1024 and f.LOG==10, 'circuit shape')
    require(f.digest()!=e.digest() and f.PROFILE!=e.PROFILE, 'distinct profile')
    require(f.digest().hex()=='b89bd727342de6c0c98d4df62353464356a7c2d69e80c1a19d41442aa59a2354', 'circuit digest')
    require(f.canonical(f.manifest())==(root/'specification/exact255/circuit.json').read_bytes(), 'manifest bytes')
    fixture255=v.read_proof(root/'specification/exact255/public.json')
    f.verify(fixture255,None,'disposable route 1')
    reject(f.verify,fixture255,None,'other')
    # Witness domain: both words in [1, 2^255) with a nonzero XOR.
    for k,x in [(0,1),(1,0),(2,2),(LIMIT,1),(1,LIMIT),(n-1,1),(1,n+1),(LIMIT+5,5)]:
        reject(witness,k,x)
    for k,x in [(1,2),(LIMIT-1,1),(1<<128,(1<<128)-1),(LIMIT-1,LIMIT-2)]:
        vals=[k,x,k^x]
        wires=witness(k,x)
        require(constraints(wires,vals), 'honest witness')
        require(not constraints(wires,[k+1,x,k^x]), 'wrong value')
        for i in (0, f.W-1, f.W, 2*f.W-1, 2*f.W, 3*f.W-1, 3*f.W, 3*f.W+1, 3*f.W+2):
            modified=deepcopy(wires)
            modified[0][i]=(modified[0][i]+1)%n
            modified[2][i]=modified[0][i]*modified[1][i]%n
            require(not constraints(modified,vals), 'changed wire %d'%i)
    print('PASS circuit shape, witness domain and changed bit, product and nonzero wires', flush=True)

    # New key: sampled in [1,(n-1)/2], recovered by pure XOR.
    ctx='pair 1'
    P=new_key()
    require(0<P<=(n-1)//2)
    k,x=split(P)
    require(0<k<LIMIT and 0<x<LIMIT and k^x==P)
    key=v.enc(v.mul(P,v.G)).hex()
    record,files=prove(k,x,ctx)
    f.verify(record,key,ctx)
    ref=sha256(f.canonical(record)).hexdigest()
    for role,file in zip(('K','X'),files):
        f.holder(record,role,file,key,ctx,ref)
    require(f.recover(k,x,key)==P)
    check=lambda file,**kw: f.holder(record,'K',file,key,ctx,ref,**kw)
    reject(check,files[1])
    for name,val in [('word',v.be32(k+LIMIT).hex() if k+LIMIT<n else v.be32(LIMIT).hex()),
                     ('word',format(n+k,'064x')),('word','00'*32),('word','01'),
                     ('word',v.be32(n-1).hex()),
                     ('opening',v.be32((int(files[0]['opening'],16)+1)%n).hex()),
                     ('ref','00'*32)]:
        reject(check,{**files[0],name:val})
    reject(f.holder,record,'K',files[0],v.enc(v.jneg(v.dec(key))).hex(),ctx,ref)
    reject(f.holder,record,'K',files[0],key,'other',ref)
    # Unspendable and negated keys are rejected by the proof itself.
    q=v.dec(record['Q'])
    for bad in (v.jadd(q,v.H), v.jneg(q), v.mul(2,q)):
        reject(f.verify,{**record,'Q':v.enc(bad).hex()})
    for name,val in [('system',e.PROFILE),('circuit',e.digest().hex()),('ctx','other'),
                     ('L',record['L'][:9]),('a',record['b']),('Q',record['CX']),('extra',1)]:
        reject(f.verify,{**record,name:val})
    # The two profiles never accept each other's records.
    reject(e.verify,record)
    fixture=v.read_proof(root/'specification/exact/public.json')
    reject(f.verify,fixture)
    print('PASS new key: proof, both holders, pure XOR recovery, altered words, key, context and profile', flush=True)

    # Existing key above (n-1)/2: normalised to n-P, proved for -Q, restored from Q.
    P=n-1-12345
    Pn,negated=f.normalise(P)
    require(negated and Pn==n-P and Pn<LIMIT)
    require(f.normalise(5)==(5,False) and f.normalise((n-1)//2)==((n-1)//2,False))
    reject(f.normalise,0); reject(f.normalise,n)
    k,x=split(Pn)
    key=v.enc(v.mul(P,v.G)).hex()
    record,files=prove(k,x,ctx)
    ref=sha256(f.canonical(record)).hexdigest()
    for role,file in zip(('K','X'),files):
        f.holder(record,role,file,key,ctx,ref,allow_negated=True)
        reject(f.holder,record,role,file,key,ctx,ref)
    require(f.recover(k,x,key)==P)
    reject(f.recover,k,x,v.enc(v.mul(P+1,v.G)).hex())
    print('PASS existing key: normalisation, negated record, holder orientation and recovery', flush=True)

if __name__=='__main__':
    main()
