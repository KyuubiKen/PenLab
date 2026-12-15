import numpy as np,cv2 as c
c.setNumThreads(2)
v=c.VideoCapture('clip.mp4')
a=np.load('axes.npy')
res=[];thumb=[]
for i in range(1046):
 ok,f=v.read()
 if i<60:continue
 x,y,h,_=a[i-60];cx=x+200*np.sin(h);cy=y+200*np.cos(h)
 b,g,r=f.astype(float).transpose(2,0,1)
 mask=((r-b>45)&(r>110)&(np.indices(b.shape)[0]>max(370,cy-85))).astype('uint8')*255
 gray=c.cvtColor(f,c.COLOR_BGR2GRAY)
 if i>60:
  pts=c.goodFeaturesToTrack(prev,250,.001,6,mask=pm,blockSize=7)
  if pts is not None:
   end,st,err=c.calcOpticalFlowPyrLK(prev,gray,pts,None,winSize=(31,31),maxLevel=3)
   z=pts[:,0];d=end[:,0]-z
   keep=(st[:,0]==1)&(err[:,0]<15)&(z[:,1]<588)
   def calc(dx):
    target=np.array([cx+dx,cy+30])
    ids=keep.nonzero()[0];w=ids[np.argsort(np.linalg.norm(z[ids]-target,axis=1))[:18]]
    return np.median(d[w],axis=0) if len(w) else [0,0]
   res.append([*calc(-100),*calc(45)])
  else:res.append([0]*4)
 if i%30==0:
  f[mask>0,1]+=25
  thumb.append(c.resize(f[300:],(180,75)))
 pm=mask;prev=gray
np.save('hands',res);c.imwrite('hands.jpg',np.vstack([np.hstack(thumb[i:i+6]) for i in range(0,30,6)]))
