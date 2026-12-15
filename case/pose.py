import cv2 as c,numpy as np,json
from scipy.ndimage import gaussian_filter1d
c.setNumThreads(2)
v=c.VideoCapture('clip.mp4');p=json.load(open('motion.json'));res=[];samples=[]
# normalized barrel coordinates along ray 
s,t=np.meshgrid(np.arange(-60,210,4),np.arange(-60,61,3))
ang=np.deg2rad(np.arange(17,57,.75))[:,None,None]
X=(s*np.sin(ang)+t*np.cos(ang)).astype('f');Y=(s*np.cos(ang)-t*np.sin(ang)).astype('f')
for i in range(1046):
 ok,f=v.read()
 if i<60:continue
 x,y=p[i]
 b,g,r=c.split(c.resize(f,(360,300)).astype('float32'))
 z=np.clip(b-0.35*r+np.minimum(0,b-r+12)*2.6,0,170)
 a=c.remap(z,((X+x)/2).reshape(-1,X.shape[2]),((Y+y)/2).reshape(-1,Y.shape[2]),c.INTER_LINEAR).reshape(X.shape)
 # match parallel edges of barrel
 center=a[:,:,17:56]
 scores=[]
 for k in range(11,30):
  inside=center[:,k-6:k+7].mean(1);left=center[:,k-11:k-9].mean(1);right=center[:,k+10:k+12].mean(1)
  scores.append((np.minimum(inside,120)-.43*left-.57*right).mean(1)-.13*(k-20)**2)
 k,j=np.unravel_index(np.argmax(scores),np.shape(scores));theta=ang[j,0,0];u=np.array([np.sin(theta),np.cos(theta)]);w=np.array([u[1],-u[0]])
 origin=np.array([x,y])+w*3*(k-9)
 profile=a[j,k+6:k+17].mean(0)
 offsets=np.arange(-60,210,4)
 corr=np.argmax(np.diff(gaussian_filter1d(profile[:24],1.25))-.017*(offsets[:23]+20)**2)
 origin+=u*(offsets[corr]+22)
 res.append([*origin,theta,scores[k][j]])
 if i%15==0:
  c.line(f,np.int32(origin),np.int32(origin+u*230),(0,255,255),3);c.circle(f,np.int32(origin),8,(0,0,255),-1)
  samples.append(c.resize(f[200:600,:520],(130,100)))
np.save('axes',res)
c.imwrite('axes.jpg',np.vstack([np.hstack(samples[i:i+8]) for i in range(0,64,8)]))
