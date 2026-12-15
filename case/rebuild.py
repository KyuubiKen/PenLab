"""Clip-specific research scripts. Run here with the original portrait MOV."""
import subprocess,sys,json
from pathlib import Path
from scipy.ndimage import gaussian_filter1d
import numpy as np
src=Path(sys.argv[1]).resolve()
def run(*args):subprocess.run(args,check=True)
def script(name):run(sys.executable,name+'.py')
run('ffmpeg','-n','-v','error','-i',str(src),'-an','-map_metadata','-1','-vf','fps=30,crop=720:600:0:680','-crf','22','-preset','veryfast','-threads','5','clip.mp4')
run('ffmpeg','-n','-v','error','-i',str(src),'-vn','-ar','16000','-ac','1','audio.wav')
run('ffmpeg','-n','-v','error','-i','clip.mp4','-i','audio.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','64k','-af','volume=15dB,alimiter=limit=0.9','-map_metadata','-1','soundclip.mp4')
script('dp');script('fix')
p=json.loads(Path('raw.json').read_text())
p[664:733]=json.loads(Path('partial.json').read_text())[664:733]
p[60:1046]=gaussian_filter1d(np.array(p[60:1046],float),1.25,axis=0).round(1).tolist()
Path('motion.json').write_text(json.dumps(p))
for name in ('pose','hand','better','replay'):script(name)
