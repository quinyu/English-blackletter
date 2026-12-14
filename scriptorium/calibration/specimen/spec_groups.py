import sys, json, numpy as np
from PIL import Image
import os
D=os.environ.get('SPECIMEN_DIR','./')

def ink(n):
    a=np.asarray(Image.open(D+f'{n}.png').convert('L'),float)
    return a<128

def rows(m):
    p=m.sum(1)>0
    out=[];y=0;H=len(p)
    while y<H:
        if p[y]:
            s=y
            while y<H and p[y]: y+=1
            out.append((s,y))
        else: y+=1
    # merge blocks separated by <25 px blank
    mer=[]
    for s,e in out:
        if mer and s-mer[-1][1]<25: mer[-1]=(mer[-1][0],e)
        else: mer.append((s,e))
    return [r for r in mer if r[1]-r[0]>40]

def core(m,s,e):
    # core band = rows whose ink is spread over many short runs (the bodies)
    prof=[]
    for y in range(s,e):
        r=m[y]; d=np.diff(np.r_[0,r.astype(int),0]); prof.append((d==1).sum())
    prof=np.array(prof)
    thr=np.percentile(prof,80)*0.6
    ys=np.where(prof>=thr)[0]
    # largest contiguous run
    best=(0,0);i=0
    while i<len(ys):
        j=i
        while j+1<len(ys) and ys[j+1]==ys[j]+1: j+=1
        if ys[j]-ys[i]>best[1]-best[0]: best=(ys[i],ys[j]+1)
        i=j+1
    return s+best[0], s+best[1]

def bodies(m,a,b):
    band=m[a+3:b-3]
    c=band.sum(0)>0
    xs=[];x=0;W=len(c)
    while x<W:
        if c[x]:
            s=x
            while x<W and c[x]: x+=1
            xs.append([s,x])
        else: x+=1
    mer=[]
    for s,e in xs:
        if mer and s-mer[-1][1]<14: mer[-1][1]=e
        else: mer.append([s,e])
    return mer

res={}
for n in range(4,9):
    m=ink(n); out=[]
    for s,e in rows(m):
        a,b=core(m,s,e)
        bs=bodies(m,a,b)
        out.append(dict(row=[s,e],core=[int(a),int(b)],n=len(bs),
            x=[int(v[0]) for v in bs],w=[int(v[1]-v[0]) for v in bs]))
    res[n]=out
json.dump(res,open(sys.argv[1],'w'))
for n,rs in res.items():
    for r in rs:
        print(n,r['row'],r['core'],r['n'],'pitch',np.diff(r['x']).tolist())
