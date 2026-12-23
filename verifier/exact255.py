"""Experimental 255-bit scalar receipts. Research code for synthetic inputs only.

Same proof system and transcript layout as vxs-bp-exact-1 (verifier/exact.py), with
one change to the relation: both shares are 255-bit words, so their XOR is below
2^255 < n and the canonical-range block is replaced by three nonzero gates.
Not wired into verifier/check.py or the app.
"""
from functools import lru_cache
from hashlib import sha256
from .check import (G, H, n, enc, dec, I, tagged, hash_to_curve, be32, msm,
                    is_inf, require, jeq, jneg, mul, jadd, sized)
from .exact import canonical, inv, powers, dot, point, scalar

PROFILE = "vxs-bp-exact255-1"
W = 255                       # share width in bits
N, LOG = 1024, 10
ACTIVE = 3*W + 3              # bit/XOR gates plus three nonzero gates
ROWS = 2*2*W + 2*W + 3 + 3*2  # bit rows, product-wiring rows, weighted sums, nonzero rows
POINTS = ('CK', 'CX', 'Q', 'Aq', 'AI', 'AO', 'S')
SCALARS = ('taux', 'mu', 'that', 'a', 'b', 'zq')
POWERS = (1, 3, 4, 5, 6)
TAGS = ('y','z','x','w') + tuple('ipa'+str(i) for i in range(LOG)) + ('q',)
LIMIT = 1 << W

def rows():
    """Each row is [constant, three commitment weights, ordered L/R/O terms].
    The terms sum to constant + dot(weights, committed values).
    Wires: 0..254 bits of K, 255..509 bits of X, 510..764 products k_i*x_i,
    765..767 nonzero gates for K, X and K^X."""
    m = []
    def add(terms, c=0, v=(0,0,0)):
        m.append([c, list(v), terms])
    def bit(i):
        add([['L',i,1],['R',i,-1]],1)
        add([['O',i,1]])
    def expr(j, weighted=True):
        out = []
        for i in range(W):
            w = (1 << i) if weighted else 1
            if j < 2:
                out.append(['L',W*j+i,w])
            else:
                out.extend([['L',i,w],['L',W+i,w],['O',2*W+i,-2*w]])
        return out
    for i in range(2*W):
        bit(i)
    for i in range(W):
        add([['L',2*W+i,1],['L',i,-1]])
        add([['R',2*W+i,1],['L',W+i,-1]])
    for j in range(3):
        add(expr(j), v=[int(i==j) for i in range(3)])
    for j in range(3):
        nz = 3*W + j
        add(expr(j,False)+[['L',nz,-1]])
        add([['O',nz,1]],1)
    require(len(m)==ROWS,'row count')
    return m

def manifest():
    return dict(profile=PROFILE, curve='secp256k1', order=n, width=W,
                bitOrder='lsb0', inputs=['K','X','K^X'], shareRange=[1, LIMIT],
                generators=['SEC2-G','XORShareMap/H/secp256k1','XORShareMap/BP/g/',
                            'XORShareMap/BP/h/','XORShareMap/BP/u'],
                derive='ASCII,decimal0,no-leading-zeros,uint8-counter,SHA256-mod-p,even-y',
                gates='L*R=O', active=ACTIVE, padded=N, padding='unused-products',
                constraints=rows(), convention='terms=c+V.weights')

@lru_cache(maxsize=1)
def digest():
    return sha256(canonical(manifest())).digest()

@lru_cache(maxsize=1)
def bases():
    def points(role):
        return tuple(hash_to_curve('XORShareMap/BP/'+role+'/'+str(i)) for i in range(N))
    return points('g'), points('h'), hash_to_curve('XORShareMap/BP/u')

@lru_cache(maxsize=1)
def _rows():
    return rows()

def weights(y,z):
    M = {k:[0]*N for k in 'LRO'}
    V = [0]*3
    c, power = 0,z
    for const,vals,terms in _rows():
        c += const*power
        for j,val in enumerate(vals):
            V[j] += val*power
        for k,i,v in terms:
            M[k][i] += v*power
        power = power*z % n
    l,r,o = ([x%n for x in M[k]] for k in 'LRO')
    yi = powers(inv(y),N)
    delta = sum(a*b*d for a,b,d in zip(l,r,yi)) % n
    return l,r,o,[v%n for v in V],c%n,yi,delta

class Transcript:
    """Every query includes the entire ordered prefix, including prior answers."""
    def __init__(self,ctx,points):
        require(isinstance(ctx,str),'context type')
        try:
            raw = ctx.encode('utf-8')
        except UnicodeEncodeError:
            require(False,'invalid Unicode context')
        require(0 < len(raw) <= 255,'context length')
        self.buf = digest()+bytes([len(raw)])+raw+b''.join(enc(p) for p in points)
        self.index = 0

    def take(self,label,*data):
        require(label==TAGS[self.index],'transcript order')
        self.index += 1
        self.buf += b''.join(data)
        x = int.from_bytes(tagged(PROFILE+'/'+label,self.buf),'big') % n
        require(x!=0,'zero challenge')
        self.buf += be32(x)
        return x

def verify(d, key=None, context=None):
    require(isinstance(d,dict) and set(d)==set(POINTS+SCALARS+(
        'system','curve','circuit','ctx','T','L','R')), 'record fields')
    require(d['system']==PROFILE and d['curve']=='secp256k1','profile')
    require(d['circuit']==digest().hex(),'circuit digest')
    require(context is None or context==d['ctx'],'unexpected context')
    require(key is None or enc(dec(key)).hex()==d['Q'],'unexpected public key')
    pts = [point(d[k]) for k in POINTS]
    ck,cx,q,aq,ai,ao,s = pts
    taux,mu,that,a,b,zq = (scalar(d[k]) for k in SCALARS)
    T,L,R = ([point(x) for x in sized(d[k],length,k)] for k,length in
             [('T',5),('L',LOG),('R',LOG)])
    tr = Transcript(d['ctx'],pts)
    y,z = tr.take('y'),tr.take('z')
    x = tr.take('x',*map(enc,T))
    w = tr.take('w',be32(taux),be32(mu),be32(that))
    folds = [tr.take('ipa'+str(i),enc(L[i]),enc(R[i])) for i in range(LOG)]
    e = tr.take('q',be32(a),be32(b))
    require(jeq(mul(zq,G),jadd(aq,mul(e,q))),'key knowledge')
    wl,wr,wo,wv,c,yi,delta = weights(y,z)
    xs = powers(x,7)
    require(is_inf(msm([G,H,ck,cx,q]+T,
        [that-xs[2]*(delta+c),taux]+[-xs[2]*v for v in wv]+[-xs[i] for i in POWERS])),
        'polynomial check')
    g,h,u = bases()
    factors = [1]
    for t in folds:
        ti = inv(t)
        factors = [f*v%n for f in factors for v in (ti,t)]
    p = list(g)+list(h)+[u,H,ai,ao,s]+L+R
    coeff = [a*f-x*yi[i]*wr[i] for i,f in enumerate(factors)]
    coeff += [b*f*yi[i]+1-yi[i]*(x*wl[i]+wo[i]) for i,f in enumerate(reversed(factors))]
    coeff += [w*(a*b-that),mu,-x,-xs[2],-xs[3]]
    coeff += [-t*t for t in folds]+[-inv(t)**2 for t in folds]
    require(len(p)==len(coeff) and is_inf(msm(p,coeff)),'inner product check')

def oriented(record_key, key, allow_negated):
    """True if the record's key is the reference key, or its negation when allowed."""
    ref = dec(key)
    return jeq(record_key, ref) or (allow_negated and jeq(record_key, jneg(ref)))

def holder(d,role,file,key,context,reference,allow_negated=False):
    """Use only in a private environment. The caller supplies trusted references.
    allow_negated=True is for an existing key normalised to min(P, n-P): the record
    then proves the key -Q, and recovery restores the orientation from Q."""
    require(key and context and reference,'independent references required')
    require(isinstance(file,dict) and set(file)=={'ref','role','word','opening'},'receipt fields')
    require(role in ('K','X') and file['role']==role,'receipt role')
    require(file['ref']==reference==sha256(canonical(d)).hexdigest(),'record reference')
    verify(d,None,context)
    require(oriented(point(d['Q']),key,allow_negated),'unexpected public key')
    word,opening = scalar(file['word']),scalar(file['opening'])
    require(0<word<LIMIT,'word outside [1, 2^255)')
    require(jeq(msm([G,H],[word,opening]),point(d['C'+role])),'receipt mismatch')

def normalise(P):
    """Existing key P in [1,n) -> (P', negated) with P' = min(P, n-P) < 2^255."""
    require(type(P) is int and 0<P<n,'key outside [1,n)')
    return (P, False) if P <= (n-1)//2 else (n-P, True)

def recover(k, x, key):
    """Recombine two 255-bit words and restore the orientation from the public key."""
    q = k ^ x
    require(0<q<LIMIT,'recombined word outside [1, 2^255)')
    Q = dec(key)
    if jeq(mul(q,G),Q):
        return q
    require(jeq(mul(n-q,G),Q),'shares do not recover the key')
    return n-q
