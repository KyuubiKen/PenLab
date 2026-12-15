"""Equipment check on synthetic clips (no personal recording needed).

Draws a moving pen where the true pen-end position is known, runs Pen Lab on it
with tape and without tape, and reports how far the tracker was from the truth.
This checks the mechanics only. It says nothing about real handwriting.
"""
import csv, subprocess, sys
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import cv2 as cv
from penlab import analyze

SCALE = 1.5  # penlab resizes the 480x360 clip to 720x540


def truth(i):
    return 155 + 85 * np.cos(i / 19), 110 + 55 * np.sin(i / 19)


def make_clip(path, tape):
    pipe = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '480x360', '-r', '30',
        '-i', '-', '-f', 'lavfi', '-i', "aevalsrc=0.1*sin(2*PI*800*t)*between(t\\,1\\,2):d=4",
        '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-c:a', 'aac', str(path)], stdin=subprocess.PIPE)
    for i in range(120):
        frame = np.full((360, 480, 3), 55, np.uint8)
        cv.rectangle(frame, (380, 250), (440, 330), (210, 210, 210), -1)  # a bright distraction that never moves
        x, y = (int(round(v)) for v in truth(i))
        cv.line(frame, (x, y), (x + 150, y + 195), (200, 200, 200), 23)
        cv.circle(frame, (x, y), 11, (200, 200, 200), -1)
        if tape:
            cv.circle(frame, (x, y), 11, (20, 238, 20), -1)
            cv.circle(frame, (x + 50, y + 65), 11, (236, 65, 20), -1)
        pipe.stdin.write(frame.tobytes())
    pipe.stdin.close()
    if pipe.wait(): sys.exit('FFmpeg demo generation failed. Run: python penlab.py --check')


def error(dest):
    errs = []
    with (dest / 'measurements.csv').open() as f:
        for i, row in enumerate(csv.DictReader(f)):
            if row['tail_x'] == '': continue
            tx, ty = truth(i)
            errs.append(np.hypot(float(row['tail_x']) - tx * SCALE, float(row['tail_y']) - ty * SCALE))
    return (float(np.mean(errs)), len(errs)) if errs else (float('inf'), 0)



if __name__ == '__main__':
    ok = True
    with TemporaryDirectory(dir='.') as tmp:
        for name, tape, kwargs in [('taped pen', True, {}), ('plain pen, auto-find', False, {}),
                                   ('plain pen, you give the start', False, {'start': (155 * SCALE + 85 * SCALE, 110 * SCALE, 0.0)})]:
            clip = Path(tmp) / 'clip.mp4'
            make_clip(clip, tape)
            out = Path(sys.argv[1] if len(sys.argv) > 1 else 'demo-output') / name.split(',')[0].replace(' ', '-')
            if kwargs.get('start'):
                out = out.parent / (out.name + '-start')
            if out.exists(): out = out.parent / (out.name + '-new')
            print(f"\n== {name}")
            dest, used, rate = analyze(clip, out, 'auto', kwargs.get('start'), quiet=True)
            err, n = error(dest)
            good = rate > 0.9 and err < 8
            ok &= good
            print(f"mode={used}  frames tracked={rate:.0%}  mean error={err:.1f} px  {'PASS' if good else 'FAIL'}")
    print("\nAll checks passed. Your setup works." if ok else "\nSome checks failed. See the messages above.")
    sys.exit(0 if ok else 1)

