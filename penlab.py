"""Track two colored tape bands and make a private, offline replay."""
import argparse, base64, csv, json, shutil, subprocess, tempfile
from pathlib import Path
import cv2 as cv
import numpy as np
from scipy.ndimage import gaussian_filter1d, binary_closing, label, find_objects

def band(hsv, hue, previous):
    # OpenCV hue is measured in half degrees.
    mask = cv.inRange(hsv, (hue-14,90,65), (hue+14,255,255))
    n, _, stats, centers = cv.connectedComponentsWithStats(mask)
    candidates = []
    for j in range(1,n):
        x,y,w,h,area = stats[j]
        if area < 12 or area > 5000 or max(w,h)>7*min(w,h): continue
        dist = np.linalg.norm(previous-centers[j]) if previous is not None else 0
        candidates.append((area/(1+(dist/50)**2),j))
    return centers[max(candidates)[1]] if candidates else None

def intervals(scores, threshold):
    runs = find_objects(label(binary_closing(scores>threshold,iterations=1))[0])
    return [[round(s.start/30,3),round(s.stop/30,3)] for s, in runs if s.stop-s.start>=2]

def analyze(src, dest):
    if not shutil.which("ffmpeg"): raise SystemExit("Install FFmpeg and add it to PATH.")
    if not src.is_file(): raise SystemExit("Input video not found.")
    dest.mkdir(parents=True,exist_ok=False)
    ff=['ffmpeg','-nostdin','-v','error']
    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        video=Path(tmp)/'normalized.mp4'
        subprocess.run(ff+['-i',str(src.resolve()),'-map','0:v:0','-map','0:a:0?',
            '-map_metadata','-1','-vf','fps=30,scale=720:720:force_original_aspect_ratio=decrease:force_divisible_by=2,setsar=1',
            '-c:v','libx264','-pix_fmt','yuv420p','-crf','19','-c:a','aac','-af','aresample=async=1:first_pts=0',str(video)],check=True)
        cap=cv.VideoCapture(str(video))
        rows=[]; tail=shaft=None
        while True:
            ok,frame=cap.read()
            if not ok: break
            hsv=cv.cvtColor(frame,cv.COLOR_BGR2HSV)
            tail=band(hsv,60,tail)
            shaft=band(hsv,115,shaft)
            valid=tail is not None and shaft is not None and np.linalg.norm(shaft-tail)>10
            rows.append(np.r_[tail,shaft] if valid else np.full(4,np.nan))
        cap.release()
        if not rows: raise SystemExit("No frames decoded.")
        pts=np.array(rows); valid=np.isfinite(pts[:,0])
        for sl, in find_objects(label(valid)[0]):
            pts[sl]=gaussian_filter1d(pts[sl],1.25,axis=0)
        # High frequency changes emphasize scratches but may include unrelated noise.
        raw=subprocess.run(ff+['-i',str(video),'-vn','-ac','1','-ar','16000','-f','f32le','-'],
                           stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        audio=np.frombuffer(raw.stdout,dtype='<f4')
        scores=np.zeros(len(rows))
        for i in range(len(rows)):
            z=audio[i*16000//30:(i+1)*16000//30]
            if len(z)>1: scores[i]=np.std(np.diff(z))
        scores=100*np.clip(scores/max(np.percentile(scores,98),1e-8),0,1)
        threshold=min(95,max(12,float(np.median(scores)*3)))
        spans=intervals(scores,threshold)
        points=[p.round(2).tolist() if good else None for p,good in zip(pts,valid)]
        with (dest/'measurements.csv').open('w',newline='') as f:
            w=csv.writer(f); w.writerow(['seconds','tail_x','tail_y','shaft_x','shaft_y','audio_0_100'])
            for i,p in enumerate(points): w.writerow([round(i/30,4),*(p or ['']*4),round(scores[i],2)])
        (dest/'intervals.json').write_text(json.dumps(spans,indent=2))
        template=Path(__file__).with_name('viewer.html').read_text(encoding='utf8')
        data=dict(points=points,levels=scores.round(2).tolist(),gate=round(threshold,2),spans=spans)
        html=template.replace('/*DATA*/',json.dumps(data,allow_nan=False)).replace('MOVIE_DATA',base64.b64encode(video.read_bytes()).decode())
        (dest/'replay.html').write_text(html,encoding='utf8')
        print(f"Both bands detected in {valid.mean():.1%} of frames. Check alignment visually. {len(spans)} sound candidates.")
        if not audio.size: print("No audio decoded. Motion is still available.")
        print(dest/'replay.html')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('movie',type=Path)
    parser.add_argument('output',type=Path,help='A new folder for the results')
    args=parser.parse_args()
    analyze(args.movie,args.output)
