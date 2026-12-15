import cv2 as c,numpy as np,json
c.setNumThreads(2)
v=c.VideoCapture('clip.mp4')
a=[]
while 1:
 ok,f=v.read()
 if not ok:break
 b,g,r=c.split(c.resize(f,(360,300),interpolation=c.INTER_AREA).astype('float32'))
 a.append(np.clip((b-75)*1.6+np.minimum(0,b-r+8)*4,0,230).astype("uint8"))
templates=[]
for sec,x,y in [(2,100,94),(3,90,87),(4,100,75),(6,84,87),(8,66,100),(10,37,76),(11,41,89),(12,40,89),(13,15,94),(15,36,81),(16,58,89),(18,48,96),(20,41,91),(22,47,78),(24,54,75),(26,23,78),(28,49,87),(30,41,80),(32,47,92),(34,43,82)]:
 templates.append(a[sec*30+14][2*y-22:2*y+62,2*x-22:2*x+52])
out=[]
back=[]; prior=0
for i,f in enumerate(a):
 if not 662<=i<=734:out.append(None);continue
 crop=f[80:,:min(360,340)]
 scores=np.maximum.reduce([-c.matchTemplate(crop,t,c.TM_SQDIFF) for t in templates])
 scores=scores[::2,::2]/1000000
 scores[37:,:]=-100; scores[:,47:]=-100
 if i>662:
  from scipy.ndimage import maximum_filter
  opts=np.stack([maximum_filter(prior,2*j+1)-pen for j,pen in [(1,0),(3,.23),(6,.62),(10,1.6),(18,4),(38,8)]])
  prior=opts.max(axis=0)
 prior=prior+scores;prior-=prior.max();back.append(prior.copy())
 x=y=s=0
 out.append([2*x+44,2*y+204,round(1+s/140000000,3)])
y,x=np.unravel_index(prior.argmax(),prior.shape)
for j in reversed(range(len(back))):
 yy,xx=np.indices(prior.shape);d=np.maximum(abs(yy-y),abs(xx-x));y,x=np.unravel_index((back[j]-np.select([d<=1,d<=3,d<=6,d<=10,d<=18,d<=38],[0,.23,.62,1.6,4,8],1000)).argmax(),prior.shape);out[j+662]=[int(4*x+44),int(4*y+204)]
json.dump(out,open('partial.json','w'))
