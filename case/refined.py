import numpy as np
from scipy.ndimage import gaussian_filter1d
times=[(5.67,6.10),(6.2,6.7),(7.27,7.5),(8.83,9.08),(9.4,9.63),(10,10.21),(12.17,12.41),(14.63,14.95),(15.06,15.6),(16.9,17.52),(18.4,18.6),(19,19.31),(19.35,19.68),(20.62,20.8),(20.87,21.08),(21.37,21.52),(21.6,21.92),(23.4,23.61),(23.67,23.85),(24.08,24.32),(25.21,25.6),(26.1,26.23),(28.56,28.71),(29.98,30.12),(31.21,31.68),(32.8,33.03),(34.14,34.4)]
x,y,h=gaussian_filter1d(np.load("newaxis.npy"),1.25,axis=0).T
m=np.cumsum(np.vstack([[0]*4,np.load('hands.npy')]),axis=0)
data=np.c_[x,y,x+520*np.sin(h),y+520*np.cos(h),m]
if __name__=='__main__':
 for a,b in times:
  i,j=round(a*30)-60,round(b*30)-60
  print('%5.2f'%a,' '.join('%4d'%n for n in (data[j]-data[i])))
