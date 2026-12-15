"""Synthetic equipment check. No personal recording needed."""
import subprocess,sys
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import cv2 as cv
from penlab import analyze
with TemporaryDirectory(dir='.') as tmp:
    path=Path(tmp)/'demo.mp4'
    pipe=subprocess.Popen(['ffmpeg','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','480x360','-r','30','-i','-','-f','lavfi','-i',"aevalsrc=0.1*sin(2*PI*800*t)*between(t\\,1\\,2):d=4",'-c:v','libx264','-pix_fmt','yuv420p','-c:a','aac',str(path)],stdin=subprocess.PIPE)
    for i in range(120):
        frame=np.full((360,480,3),55,np.uint8)
        x,y=int(155+85*np.cos(i/19)),int(110+55*np.sin(i/19))
        cv.line(frame,(x,y),(x+150,y+195),(200,200,200),23)
        cv.circle(frame,(x,y),11,(20,238,20),-1)
        cv.circle(frame,(x+50,y+65),11,(236,65,20),-1)
        pipe.stdin.write(frame.tobytes())
    pipe.stdin.close()
    if pipe.wait(): sys.exit('FFmpeg demo generation failed')
    analyze(path,Path(sys.argv[1] if len(sys.argv)>1 else 'demo-output'))
