import sys, json, numpy as np
from PIL import Image
from scipy import ndimage
import os
D=os.environ.get('SPECIMEN_DIR','./')
G=json.load(open(sys.argv[1]))
tot_multi=0; tot_rows=0; wide=0; nm=0
for n in '45678':
  a=np.asarray(Image.open(D+f'{n}.png').convert('L'))<128
  lab,k=ndimage.label(a,structure=np.ones((3,3)))
  sl=ndimage.find_objects(lab)
  for ri,r in enumerate(G[n]):
    if r['n']<7: continue
    tot_rows+=1
    c0,c1=r['core']; s,e=r['row']
    pitch=np.median(np.diff(r['x']))
    ids=set(np.unique(lab[s:e]))-{0}
    multi=0; upper_wide=0
    for i in ids:
      sli=sl[i-1]
      if sli[0].start<s or sli[0].stop>e+1: pass
      t=[j for j,(x0,w) in enumerate(zip(r['x'],r['w'])) if (lab[c0+3:c1-3,x0:x0+w]==i).any()]
      if len(t)>=2: multi+=1
      if not t and sli[0].stop<=c0+2:
        nm+=1
        span=(sli[1].stop-sli[1].start)/pitch
        if span>3: upper_wide+=1
    tot_multi+=multi; wide+=upper_wide
    print(f'{n}.{ri}: components touching >=2 letters: {multi}; mark pieces above wider than 3 advances: {upper_wide}')
print('total',tot_multi,'over',tot_rows,'rows; wide upper pieces',wide,'of',nm)
# digits
a=np.asarray(Image.open(D+'4.png').convert('L'))<128
band=a[405:480]
dt=ndimage.distance_transform_edt(band)
c=band.sum(0)>0; xs=[];x=0
while x<len(c):
  if c[x]:
    s0=x
    while x<len(c) and c[x]: x+=1
    xs.append((s0,x))
  else: x+=1
print('digit glyphs',len(xs))
for s0,e0 in xs:
  d=dt[:,s0:e0]; print(f'x {s0}-{e0}: max stroke width {2*d.max():.1f}px, ink {int(band[:,s0:e0].sum())}')
