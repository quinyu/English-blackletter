import sys, json, numpy as np, hashlib
from PIL import Image
from scipy import ndimage
import os
D=os.environ.get('SPECIMEN_DIR','./')
G=json.load(open(sys.argv[1]))
allbars={}; gaps=[]; nobar=0; nbod=0; cross=[]
for n in '45678':
  a=np.asarray(Image.open(D+f'{n}.png').convert('L'))<128
  lab,k=ndimage.label(a,structure=np.ones((3,3)))
  sl=ndimage.find_objects(lab)
  for ri,r in enumerate(G[n]):
    if r['n']<7: continue
    c0,c1=r['core']
    for x0,w in zip(r['x'],r['w']):
      nbod+=1
      ids=set(np.unique(lab[c0+3:c1-3,x0:x0+w]))-{0}
      bars=[]; bodies=[]
      for i in ids:
        s=sl[i-1]; hh=s[0].stop-s[0].start; ww=s[1].stop-s[1].start
        if ww<=10 and hh>=0.8*(c1-c0) and hh<=1.2*(c1-c0): bars.append(i)
        else: bodies.append(i)
      if not bars: nobar+=1; continue
      for b in bars:
        s=sl[b-1]; bm=(lab[s]==b)
        h=hashlib.md5(np.packbits(bm).tobytes()+bytes(str(bm.shape),'ascii')).hexdigest()[:8]
        allbars[h]=allbars.get(h,0)+1
        # gap: per bar row, distance to nearest other ink to the left
        g=[]
        for y in range(s[0].start,s[0].stop):
          xl=np.where(bm[y-s[0].start])[0].min()+s[1].start
          left=np.where(a[y,max(0,xl-12):xl])[0]
          g.append(12-left.max()-1 if len(left) else 99)
        g=np.array(g)
        gaps.append(int(g[g<99].min()) if (g<99).any() else 99)
        touching=[i for i in bodies if (lab[s[0],s[1].start-3:s[1].stop+3]==i).any()]
print('bodies',nbod,'without separate bar',nobar)
print('distinct bar bitmaps',len(allbars),'counts',sorted(allbars.values(),reverse=True)[:10])
gaps=np.array(gaps); print('min white gap bar<-body (px): ',{int(v):int((gaps==v).sum()) for v in np.unique(gaps)})
