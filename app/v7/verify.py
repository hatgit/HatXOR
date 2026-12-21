"""Offline public reader for experimental v7 or v6bip39 entropy records.
Reuses only the Python curve, hash and input helpers of the Paper I reader.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'verifier'))
from check import G,H,n,be32,dec,enc,hash_to_curve,is_inf,msm,require,sized,tagged,unique_fields

KEYS='profile route C AI AO S T taux mu that L R a b'.split()


def verify(blob, enrollment=None, route=None):
    require(0 < len(blob) < 10000, 'Unexpected length')
    text=blob.decode('ascii').strip()
    d=json.loads(text, object_pairs_hook=unique_fields)
    require(type(d) is dict and list(d)==KEYS and json.dumps(d,separators=(',',':'))==text,
            'Expected a canonical v7 or v6bip39 file')
    require(d['profile'] in ('vxs-entropy-bp-research-1','vxs-entropy-bp-128-research-1'),'Unknown profile')
    B=128 if d['profile']=='vxs-entropy-bp-128-research-1' else 256
    N=4*B
    D=B//128
    TAG='VXS/entropy-bp/research1' if B==256 else 'VXS/entropy-bp/128/research1'
    prefix='VXS-entropy-target-1/' if B==256 else 'VXS-entropy-target-128-1/'
    require(type(d['route']) is int and 1<=d['route']<=8, 'Unknown route')
    def point(s):
        require(isinstance(s,str) and s==s.lower(), 'Expected lowercase point')
        return dec(s)
    def vector(name,count):
        return [point(p) for p in sized(d[name],count,name)]
    def scalar(s):
        require(isinstance(s,str) and re.fullmatch('[0-9a-f]{64}',s) and int(s,16)<n,'Invalid scalar')
        return int(s,16)
    C,T,L,R=vector('C',3*D),vector('T',5),vector('L',N.bit_length()-1),vector('R',N.bit_length()-1)
    AI,AO,S=[point(d[k]) for k in ('AI','AO','S')]
    taux,mu,that,a,b=[scalar(d[k]) for k in ('taux','mu','that','a','b')]
    target=hashlib.sha256((prefix+''.join(d['C'][2*D:])).encode()).hexdigest()
    if enrollment is not None:
        require(target==enrollment.lower(),'Expected enrollment mismatch')
    if route is not None:
        require(route==d['route'],'Expected route mismatch')
    ctx=(f'bip39-en-{B}/route/'+str(d['route'])).encode()
    state=tagged(TAG,(TAG+'/v1').encode()+bytes([len(ctx)])+ctx)
    def absorb(points):
        nonlocal state
        state=tagged(TAG,state+b''.join(map(enc,points)))
    def challenge(label):
        v=int.from_bytes(tagged(TAG+'/challenge',state+label.encode()),'big')%n
        require(v,'Zero challenge')
        return v
    absorb(C+[AI,AO,S])
    y,z=challenge('y'),challenge('z')
    absorb(T)
    x=challenge('x')
    state=tagged(TAG,state+be32(taux)+be32(mu)+be32(that))
    w=challenge('w')
    rounds=[]
    for l,r in zip(L,R):
        absorb([l,r])
        rounds.append(challenge('ipa'))

    # Separate 128-bit equations, in addition to Booleanity and copy constraints.
    power=[pow(z,q+1,n) for q in range(6*B+3*D)]
    left,right,out=[[0]*N for _ in range(3)]
    for i in range(2*B):
        left[i]=power[i]-power[4*B+i]
        right[i]=-power[i]
        out[i]=power[2*B+i]
    weights=power[6*B:]
    for limb in range(D):
        for j in range(128):
            i=128*limb+j
            left[2*B+i]=power[4*B+i]
            right[2*B+i]=power[5*B+i]
            left[i]+=(weights[limb]+weights[2*D+limb])<<j
            left[B+i]+=(weights[D+limb]+weights[2*D+limb])<<j
            out[2*B+i]=-(weights[2*D+limb]<<(j+1))
    yi=[pow(y,-i,n) for i in range(N)]
    delta=sum(yi[i]*right[i]*left[i] for i in range(N))%n
    k=[that-x*x*(delta+sum(power[:2*B])),taux]+[-x*x*v for v in weights]+[-pow(x,e,n) for e in [1,3,4,5,6]]
    require(is_inf(msm([G,H]+C+T,k)),'Polynomial check failed')
    g=[hash_to_curve(TAG+'/g/'+str(i)) for i in range(N)]
    h=[hash_to_curve(TAG+'/h/'+str(i)) for i in range(N)]
    u=hash_to_curve(TAG+'/u')
    s=[1]
    for v in rounds:
        s=[a0*m%n for a0 in s for m in (pow(v,-1,n),v)]
    k=[a*s[i]-x*yi[i]*right[i] for i in range(N)]
    k.extend(b*s[-1-i]*yi[i]+1-yi[i]*(x*left[i]+out[i]) for i in range(N))
    k.extend([w*(a*b-that),mu,-x,-x*x,-x*x*x])
    k.extend(-v*v for v in rounds)
    k.extend(-pow(v,-2,n) for v in rounds)
    require(is_inf(msm(g+h+[u,H,AI,AO,S]+L+R,k)),'Inner-product check failed')
    return target,d['route']


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('public_file',type=Path)
    parser.add_argument('--enrollment',help='Expected 64-digit enrollment ID from a trusted source')
    parser.add_argument('--route',type=int,choices=range(1,9))
    args=parser.parse_args()
    try:
        with args.public_file.open('rb') as f:
            target,route=verify(f.read(10000),args.enrollment,args.route)
    except (ValueError,OSError,RecursionError) as exc:
        print('Record not accepted.',str(exc),file=sys.stderr)
        raise SystemExit(1)
    print('Experimental XOR proof accepted. Wallet association and possession untested.')
    print('Enrollment',target,'matched' if args.enrollment else 'unconfirmed')
    print('Route',route,'matched' if args.route else 'unconfirmed')
