import sys, json, numpy as np
from PIL import Image
import os
D=os.environ.get('SPECIMEN_DIR','./')
G=json.load(open(sys.argv[1]))
n=sys.argv[2]; ri=int(sys.argv[3])
a=np.asarray(Image.open(D+f'{n}.png').convert('L'))<128
r=G[n][ri]; s,e=r['row']; c0,c1=r['core']
m=a[s:e]
H,W=m.shape
lab=np.zeros((H,W),int); k=0
from collections import deque
for y in range(H):
  for x in range(W):
    if m[y,x] and not lab[y,x]:
      k+=1; q=deque([(y,x)]); lab[y,x]=k
      while q:
        yy,xx=q.popleft()
        for dy in (-1,0,1):
          for dx in (-1,0,1):
            Y,X=yy+dy,xx+dx
            if 0<=Y<H and 0<=X<W and m[Y,X] and not lab[Y,X]:
              lab[Y,X]=k; q.append((Y,X))
xs=r['x']; ws=r['w']
for i in range(1,k+1):
  ys,xx=np.where(lab==i)
  if len(ys)<15: continue
  touch=[j for j,(x0,w) in enumerate(zip(xs,ws)) if ((xx>=x0)&(xx<x0+w)&(ys+s>=c0+3)&(ys+s<c1-3)).any()]
  print(f'cc{i:3d} px={len(ys):5d} x={xx.min():4d}-{xx.max():4d} y={ys.min()+s:4d}-{ys.max()+s:4d} bodies={touch}')
