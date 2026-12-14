import sys, json, numpy as np
from PIL import Image
import os
D=os.environ.get('SPECIMEN_DIR','./')
G=json.load(open(sys.argv[1]))
def iou(p,q):
    best=0
    for dy in (-1,0,1):
      for dx in (-2,-1,0,1,2):
        qq=np.roll(np.roll(q,dy,0),dx,1)
        u=(p|qq).sum(); best=max(best,(p&qq).sum()/u if u else 0)
    return best
res={'i-e':[], 'i-o':[], 'e-o':[], 'i-u':[], 'u-e':[]}
exact=0; tot=0
for n in '45678':
  a=np.asarray(Image.open(D+f'{n}.png').convert('L'))<128
  for r in G[n]:
    if r['n']<7: continue
    c0,c1=r['core']
    xs=r['x']
    for g in range(0,len(xs)-3,4):
      crops=[a[c0+2:c1-2, xs[g+j]-2: xs[g+j]+max(r['w'][g:g+4])+2] for j in range(4)]
      w=min(c.shape[1] for c in crops); crops=[c[:,:w] for c in crops]
      for key,(i,j) in {'i-e':(0,2),'i-o':(0,3),'e-o':(2,3),'i-u':(0,1),'u-e':(1,2)}.items():
        v=iou(crops[i],crops[j]); res[key].append(v)
      tot+=1; exact+= (crops[2]==crops[3]).all()
for k,v in res.items():
    v=np.array(v); print(k, 'n',len(v),'median %.3f'%np.median(v),'>=0.97: %d'%(v>=0.97).sum(), 'min %.3f'%v.min())
print('e and o bodies bit-identical (no shift):',exact,'of',tot)
