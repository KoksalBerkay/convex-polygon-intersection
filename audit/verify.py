#!/usr/bin/env python3
"""Independent exact hull, warm tangent, and polarity tests."""
from fractions import Fraction as Q
import math
import random
if not __debug__:
    raise SystemExit("Run with assertions enabled.")


def cross(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def hull(P):
    S=sorted(set(P))
    if len(S)<=1:return S
    def chain(S):
        H=[]
        for x in S:
            while len(H)>1 and cross(H[-2],H[-1],x)<=0: H.pop()
            H.append(x)
        return H
    return chain(S)[:-1]+chain(list(reversed(S)))[:-1]
def upper(P):
    d={}
    for x,y in P:
        d[x]=max(y,d.get(x,y))
    H=[]
    for a in sorted(d.items()):
        while len(H)>1 and cross(H[-2],H[-1],a)>=0:H.pop()
        H.append(a)
    return H
def gt(P,a,b):
    # compare the slope of b with that of a, both strictly to P's right
    return (b[1]-P[1])*(a[0]-P[0])-(a[1]-P[1])*(b[0]-P[0])
def warm(sources):
    X=[upper(P) for P in sources]
    idx=[0]*len(X)
    p=min((x,-y) for P in X for x,y in P);p=(p[0],-p[1])
    out=[p];cnt=0
    while True:
        candidates=[]
        for j,L in enumerate(X):
            i=idx[j]
            while i<len(L) and L[i][0]<=p[0]:i+=1
            if i==len(L):idx[j]=i;continue
            while i+1<len(L) and gt(p,L[i],L[i+1])>=0:i+=1
            idx[j]=i
            for q in L:
                if q[0]>p[0]:
                    d=gt(p,L[i],q)
                    assert d<=0 and not(d==0 and q[0]>L[i][0])
            cnt+=1
            candidates.append(L[i])
        if not candidates:return out,cnt
        w=candidates[0]
        for x in candidates[1:]:
            d=gt(p,w,x)
            if d>0 or d==0 and x[0]>w[0]:w=x
        p=w;out.append(p)

rng=random.Random(3842);checks=0
for k in range(3000):
    Ps=[hull([(rng.randrange(-35,36),rng.randrange(-35,36))
        for _ in range(rng.randrange(1,32))]) for i in range(rng.randrange(1,12))]
    pts=[p for P in Ps for p in P]
    U,c=warm(Ps); checks+=c
    ref=hull(pts)
    assert U==upper(ref)
    D,c=warm([[(x,-y) for x,y in P] for P in Ps]);checks+=c
    assert set(U+[(x,-y) for x,y in D])==set(ref)
def polar(P):
    out=[]
    for a,b in zip(P,P[1:]+P[:1]):
        det=a[0]*b[1]-a[1]*b[0]
        assert det>0,(P,det)
        out.append((Q(b[1]-a[1],det),Q(a[0]-b[0],det)))
    return out
def chord(a,b,t):
    e=Q(1,10**6)*t*(1-t)
    return ((1-t)*a[0]+t*b[0]+e*(b[1]-a[1]),(1-t)*a[1]+t*b[1]-e*(b[0]-a[0]))
def interior(P,p):
    return all(cross(a,b,p)>0 for a,b in zip(P,P[1:]+P[:1]))
def scale(p,s):return tuple(x*s for x in p)
tm=nm=0
for h in range(6,16):
    Gamma=[(Q(round(10000*math.cos(2*math.pi*i/h)),10000),
            Q(round(10000*math.sin(2*math.pi*i/h)),10000)) for i in range(h)]
    assert len(hull(Gamma))==h and interior(Gamma,(0,0))
    assert set(polar(polar(Gamma)))==set(Gamma)
    G=[Gamma[2*i] for i in range(h//2)]
    q=len(G)
    assert interior(G,(0,0))
    for b in range(2,8):
        def probe(hidden):
            P=[]
            for i,k in enumerate(hidden):
                for j in range(b):
                    if j<k:
                        P.append(chord(G[i-1],G[i],Q(3,5)+Q(j+1,5*(b+1))))
                    elif j==k: P.append(G[i])
                    else:
                        P.append(chord(G[i],G[(i+1)%q],Q(1,5)+Q(j+1,5*(b+1))))
            return P
        tm+=1
        for sector in range(q):
            for k in range(b):
                ks=[(i+h)%b for i in range(q)];ks[sector]=k
                P=probe(ks); i=sector*b+k; corner=P[i]
                assert len(P)==len(hull(P)) and interior(P,(0,0))
                assert set(hull(Gamma+P))==set(Gamma)
                M=P[:i]+[scale(corner,1+Q(1,10**10))]+P[i+1:]
                assert len(M)==len(hull(M)) and interior(M,(0,0))
                want=set(Gamma)-{corner}|{M[i]}
                assert set(hull(Gamma+M))==want
                A,B=polar(P),polar(M)
                assert [l for l,(a,b) in enumerate(zip(A,B)) if a!=b]==sorted({i,(i-1)%len(P)})
                nm+=1
print(f"3000 exact hull collections, {checks} source-tangent queries.")
print(f"{tm} exact hidden-sector templates and {nm} equal-output-size polar mutations.")


def circle(t):
    return ((1-t*t)/(1+t*t),2*t/(1+t*t))
islands=gaps=merges=0
for h in range(3,47):
    tt=[Q(2*j+1-(h-2),10*h) for j in range(h-2)]
    G=hull([circle(t) for t in tt]+[(Q(-3,5),Q(-4,5)),(Q(-3,5),Q(4,5))])
    rho=1-Q(1,10**6*h**4)
    for t in tt:
        assert interior(G,scale(circle(t),rho))
        islands+=1
    for a,b in zip(tt,tt[1:]):
        assert not interior(G,scale(circle((a+b)/2),rho))
        gaps+=1

for n in range(3,10):
    for m in range(2,8):
        for h in range(n,m*n+1):
            r,t=divmod(h,n)
            sets=[]
            for j in range(r):
                right=[circle(Q((j+1)+v*r,20*m*n)) for v in range(n-2)]
                left=[circle(Q(2)+Q(j,100*m)),circle(-Q(2)-Q(j,100*m))]
                sets.append(hull(right+left))
            if t:
                if n-t>=2:
                    extra=[circle(Q(1,4)+Q(j,100*n)) for j in range(t)]
                    extra+= [v for v in sets[0] if v[0]<0]
                    extra+= [v for v in sets[0] if v[0]>0][:n-t-2]
                else:
                    extra=[circle(Q(1,4)+Q(j,100*n)) for j in range(t-1)]
                    extra+= [circle(-Q(5,2)),circle(Q(2))]
                sets.append(hull(extra))
            assert all(len(P)==n and interior(P,(0,0)) for P in sets)
            assert len(hull([v for P in sets for v in P]))==h
            merges+=1
print(f"{islands} allowed-island centers, {gaps} gap points, {merges} exact merge-output sizes.")
