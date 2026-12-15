from refined import *
import matplotlib.pyplot as plt
fig,axs=plt.subplots(4,3,figsize=(13,9))
for row,L in enumerate([0,280,450,600]):
 X=-x-L*np.sin(h);Y=y+L*np.cos(h)
 for ax,(start,end) in zip(axs[row],[(5,16),(16,22),(22,35)]):
  for k,(a,b) in enumerate(times):
   if start<a<end:
    i,j=round(a*30)-60,round(b*30)-60
    ax.plot(X[i:j+1],Y[i:j+1],lw=3);ax.text(X[i],Y[i],str(k+1))
  ax.set_aspect('equal')
plt.tight_layout();plt.savefig('gg2.jpg')
