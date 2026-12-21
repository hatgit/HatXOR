"""Disposable proof and in-memory holder rehearsal. Never use real wallet keys."""
import secrets
import sys
from hashlib import sha256
from .check import G, H, n, mul, msm, enc, be32, require
from .exact import (B, N, LOG, PROFILE, POINTS, SCALARS, POWERS, Transcript,
                    weights, digest, bases, powers, dot, inv, canonical, holder)

def witness(k,x):
    require(all(type(v) is int and 0<v<n for v in (k,x)) and 0<(k^x)<n,
            'all three words must be nonzero canonical scalars')
    l,r = [0]*N,[0]*N
    def bits(i,v):
        for t in range(256):
            l[i+t]=(v>>t)&1
            r[i+t]=(l[i+t]-1)%n
    bits(0,k)
    bits(256,x)
    l[512:768]=l[:256]
    r[512:768]=l[256:512]
    for j,v in enumerate((k,x,k^x)):
        i=768+j*258
        d=n-1-v
        bits(i,d)
        l[i+256]=(v%B+d%B)//B
        r[i+256]=(l[i+256]-1)%n
        l[i+257]=v.bit_count()
        r[i+257]=inv(l[i+257])
    return l,r,[a*b%n for a,b in zip(l,r)]

def rand():
    return secrets.randbelow(n)

def prove(k,x,ctx):
    al,ar,ao=witness(k,x)
    g,h,u=bases()
    q=k^x
    rk,rx,nonce,alpha,beta,rho=(rand() for _ in range(6))
    sl,sr=([rand() for _ in range(N)] for _ in range(2))
    pts=[msm([G,H],[k,rk]),msm([G,H],[x,rx]),mul(q,G),mul(nonce,G),
         msm(g+h+(H,),al+ar+[alpha]),msm(g+(H,),ao+[beta]),
         msm(g+h+(H,),sl+sr+[rho])]
    tr=Transcript(ctx,pts)
    y,z=tr.take('y'),tr.take('z')
    wl,wr,wo,wv,c,yi,delta=weights(y,z)
    yp=powers(y,N)
    left={1:[(a+b*d)%n for a,b,d in zip(al,wr,yi)],2:ao,3:sl}
    right={0:[(a-b)%n for a,b in zip(wo,yp)],
           1:[(a+b*d)%n for a,b,d in zip(wl,ar,yp)],
           3:[a*b%n for a,b in zip(yp,sr)]}
    tc=[0]*7
    for i,f in left.items():
        for j,v in right.items():
            tc[i+j]=(tc[i+j]+dot(f,v))%n
    require(tc[2]==(c+delta+dot(wv,[k,x,q]))%n,'unsatisfied circuit')
    tau=[rand() for _ in POWERS]
    ts=[msm([G,H],[tc[i],blind]) for i,blind in zip(POWERS,tau)]
    t=tr.take('x',*map(enc,ts))
    xp=powers(t,7)
    def evaluate(poly):
        return [sum(xp[j]*v[i] for j,v in poly.items())%n for i in range(N)]
    a,b=evaluate(left),evaluate(right)
    that=dot(a,b)
    taux=(xp[2]*dot(wv,[rk,rx,0])+dot([xp[i] for i in POWERS],tau))%n
    mu=dot(xp[1:4],[alpha,beta,rho])
    w=tr.take('w',be32(taux),be32(mu),be32(that))
    # Keep each folded basis as coefficients of the original points.
    gf,hf=[1]*N,yi
    L,R=[],[]
    for j in range(LOG):
        m=len(a)//2
        lo,hi=a[:m],a[m:]
        bl,bh=b[:m],b[m:]
        low=[i for i in range(N) if not i&m]
        high=[i+m for i in low]
        def cross(ii,jj,av,bv):
            points=[g[i] for i in ii]+[h[i] for i in jj]+[u]
            factors=[gf[i]*av[i%m] for i in ii]+[hf[i]*bv[i%m] for i in jj]
            return msm(points,factors+[w*dot(av,bv)])
        L.append(cross(high,low,lo,bh))
        R.append(cross(low,high,hi,bl))
        f=tr.take('ipa'+str(j),enc(L[-1]),enc(R[-1]))
        fi=inv(f)
        a=[(f*s+fi*d)%n for s,d in zip(lo,hi)]
        b=[(fi*s+f*d)%n for s,d in zip(bl,bh)]
        gf=[v*(f if i&m else fi)%n for i,v in enumerate(gf)]
        hf=[v*(fi if i&m else f)%n for i,v in enumerate(hf)]
    e=tr.take('q',be32(a[0]),be32(b[0]))
    zq=(nonce+e*q)%n
    rec=dict(system=PROFILE,curve='secp256k1',circuit=digest().hex(),ctx=ctx)
    rec.update({name:enc(pt).hex() for name,pt in zip(POINTS,pts)})
    rec.update({name:be32(v).hex() for name,v in zip(SCALARS,[taux,mu,that,a[0],b[0],zq])})
    for name,array in [('T',ts),('L',L),('R',R)]:
        rec[name]=[enc(pt).hex() for pt in array]
    ref=sha256(canonical(rec)).hexdigest()
    files=[dict(ref=ref,role=role,word=be32(word).hex(),opening=be32(op).hex())
           for role,word,op in [('K',k,rk),('X',x,rx)]]
    return rec,files

def demo():
    require(len(sys.argv)==1,'no external input accepted')
    for _ in range(64):
        k,x=rand(),rand()
        if k and x and 0<(k^x)<n:
            break
    else:
        raise RuntimeError('sampling failed')
    ctx='disposable route 1'
    key=enc(mul(k^x,G)).hex()
    rec,files=prove(k,x,ctx)
    ref=sha256(canonical(rec)).hexdigest()
    for role,file in zip(('K','X'),files):
        holder(rec,role,file,key,ctx,ref)
    print('Both local receipts checked. Only the public record follows on stdout.',file=sys.stderr)
    sys.stdout.buffer.write(canonical(rec)+b'\n')

if __name__=='__main__':
    demo()
