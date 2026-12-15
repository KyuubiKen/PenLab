from strokes import *
import cv2 as c
c.setNumThreads(1)
v=c.VideoCapture('clip.mp4')
x,y,h=[k.astype('f') for k in (x,y,h)]
u=np.arange(10,215,4,dtype='f')[:,None];w=np.arange(-100,101,dtype='f')[None,:]
off,sl=np.meshgrid(np.arange(-16,17,2),np.arange(-.24,.241,.01))
mid=off.ravel()[:,None]+sl.ravel()[:,None]*u.T+100
res=[];sm=[]
for i in range(1046):
 ok,f=v.read()
 if i<60:continue
 j=i-60
 a,b=np.sin(h[j]),np.cos(h[j])
 strip=c.remap(f,x[j]+u*a+w*b,y[j]+u*b-w*a,c.INTER_LINEAR).astype('f')
 blue,g,r=strip.transpose(2,0,1)
 score=blue+np.clip((blue-r+10)*1.7,-90,0)
 score=c.GaussianBlur(score,(9,3),2)
 grad=score[:,6:]-score[:,:-6]
 el=np.round(mid-29+u.T*.024-3).astype(int);er=np.round(mid+29-u.T*.024-3).astype(int)
 rr=np.arange(len(u))
 val=np.clip(grad[rr,el],-5,55)+np.clip(-grad[rr,er],-5,55)+.22*np.clip(score[rr,el+12]+score[rr,er-6]-320,-150,75)
 best=np.argmax(val.mean(1)-.025*off.ravel()**2-45*sl.ravel()**2)
 theta=h[j]+np.arctan(sl.ravel()[best]);q=np.array([x[j],y[j]])+off.ravel()[best]*np.array([b,-a])
 res.append([*q,theta])
 if i%24==0:
  c.line(f,np.int32(q),np.int32(q+240*np.array([np.sin(theta),np.cos(theta)])),(40,255,120),2)
  sm.append(c.resize(f[220:,0:540],(162,114)))
np.save('newaxis',res)
c.imwrite('newverify.jpg',np.vstack([np.hstack(sm[k:k+8]) for k in range(0,40,8)]))
