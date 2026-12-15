"""Pen Lab: follow a pen and find writing sounds in a video. Works with or without tape.

  python penlab.py my-video.mov                 (auto: tape if present, otherwise plain pen)
  python penlab.py my-video.mov --start 312,208,2.5   (you give the pen end: x,y,seconds)
  python penlab.py --pick my-video.mov          (make pick.html: click the pen end to get --start)
  python penlab.py --check                      (is Python / FFmpeg / OpenCV ready?)
"""
import argparse, base64, csv, json, shutil, subprocess, sys, tempfile
from pathlib import Path
import cv2 as cv
import numpy as np
from scipy.ndimage import gaussian_filter1d, binary_closing, label, find_objects

FPS = 30
HERE = Path(__file__).parent


def need_ffmpeg():
    if not shutil.which("ffmpeg"):
        raise SystemExit("FFmpeg was not found. Install it (https://ffmpeg.org/download.html), "
                         "reopen the terminal and check that `ffmpeg -version` works.")


def normalize(src, out):
    """Fixed 30 fps, max 720 px, H.264/AAC, no metadata. Every later step uses this copy."""
    need_ffmpeg()
    r = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', str(src.resolve()),
        '-map', '0:v:0', '-map', '0:a:0?', '-map_metadata', '-1',
        '-vf', f'fps={FPS},scale=720:720:force_original_aspect_ratio=decrease:force_divisible_by=2,setsar=1',
        '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '19', '-c:a', 'aac',
        '-af', 'aresample=async=1:first_pts=0', str(out)], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit("FFmpeg could not read that video:\n" + r.stderr.strip()[-400:])


# ---------- tape tracker (green + blue bands) ----------
def band(hsv, hue, previous):
    # OpenCV hue is measured in half degrees.
    mask = cv.inRange(hsv, (hue - 14, 90, 65), (hue + 14, 255, 255))
    n, _, stats, centers = cv.connectedComponentsWithStats(mask)
    candidates = []
    for j in range(1, n):
        x, y, w, h, area = stats[j]
        if area < 12 or area > 5000 or max(w, h) > 7 * min(w, h): continue
        dist = np.linalg.norm(previous - centers[j]) if previous is not None else 0
        candidates.append((area / (1 + (dist / 50) ** 2), j))
    return centers[max(candidates)[1]] if candidates else None


def track_tape(video):
    cap = cv.VideoCapture(str(video))
    rows = []; tail = shaft = None
    while True:
        ok, frame = cap.read()
        if not ok: break
        hsv = cv.cvtColor(frame, cv.COLOR_BGR2HSV)
        tail = band(hsv, 60, tail)
        shaft = band(hsv, 115, shaft)
        good = tail is not None and shaft is not None and np.linalg.norm(shaft - tail) > 10
        rows.append(np.r_[tail, shaft] if good else np.full(4, np.nan))
    cap.release()
    return np.array(rows)


# ---------- plain-pen tracker (no tape): follow the pen end by template matching ----------
def pen_direction(gray, x, y, prev):
    """Rough pen axis near the tracked end: major axis of the bright shape touching it."""
    r = 90
    x0, y0 = int(max(0, x - r)), int(max(0, y - r))
    patch = gray[y0:int(y + r), x0:int(x + r)]
    if patch.size == 0: return prev
    t, _ = cv.threshold(patch, 0, 255, cv.THRESH_BINARY + cv.THRESH_OTSU)
    n, lab, stats, cent = cv.connectedComponentsWithStats((patch > t).astype(np.uint8))
    best = None
    for j in range(1, n):
        if stats[j][4] < 40: continue
        pts = np.argwhere(lab == j)[:, ::-1].astype(float)
        d = np.min(np.linalg.norm(pts - (x - x0, y - y0), axis=1))
        if best is None or d < best[0]: best = (d, j, pts)
    if best is None or best[0] > 25: return prev
    pts = best[2]; c = pts.mean(0)
    w, v = np.linalg.eigh(np.cov((pts - c).T))
    axis = v[:, 1]
    if np.dot(axis, c - (x - x0, y - y0)) < 0: axis = -axis
    return axis


def endpoint(pts, end):
    c = pts.mean(0)
    w, v = np.linalg.eigh(np.cov((pts - c).T))
    proj = (pts - c) @ v[:, 1]
    a, b = pts[proj.argmin()], pts[proj.argmax()]
    top, bottom = (a, b) if a[1] < b[1] else (b, a)
    tip, other = (top, bottom) if end == 'top' else (bottom, top)
    return tip + 12 * (other - tip) / max(np.linalg.norm(other - tip), 1e-6)  # step inside the end


def find_seed(video, end):
    """Guess where the pen end is: a long, bright, low-colour shape that moves."""
    cap = cv.VideoCapture(str(video)); prev = None; found = []
    for i in range(FPS * 8):
        ok, f = cap.read()
        if not ok: break
        g = cv.cvtColor(f, cv.COLOR_BGR2GRAY)
        if prev is not None and i % 3 == 0:
            hsv = cv.cvtColor(f, cv.COLOR_BGR2HSV)
            white = ((hsv[..., 2] > 170) & (hsv[..., 1] < 70)).astype(np.uint8)
            moving = cv.dilate((cv.absdiff(g, prev) > 20).astype(np.uint8), np.ones((9, 9), np.uint8))
            n, lab, stats, _ = cv.connectedComponentsWithStats(white)
            for j in range(1, n):
                area = stats[j][4]
                if not 300 <= area <= 40000: continue
                pts = np.argwhere(lab == j)[:, ::-1].astype(float)
                w, v = np.linalg.eigh(np.cov((pts - pts.mean(0)).T))
                if np.sqrt(w[1] / max(w[0], 1e-6)) < 3: continue
                move = float(moving[lab == j].mean())
                score = np.sqrt(area) * move
                if move > 0.05:
                    found.append((score, endpoint(pts, end), i / FPS))
        prev = g
    cap.release()
    if not found: return None
    top = max(f[0] for f in found)
    first = next(f for f in found if f[0] >= 0.5 * top)  # earliest clear sighting, so most of the clip is covered
    return (*first[1], first[2])


def pen_feature(frame):
    """Emphasize a light, neutral barrel against darker and warmer surroundings."""
    blue, _, red = cv.split(frame)
    warm = cv.subtract(cv.subtract(red, blue), 8)
    feature = cv.subtract(cv.subtract(blue, 70), cv.multiply(warm, 3))
    return cv.GaussianBlur(feature, (3, 3), 0)


def match_end(padded, template, center, missed):
    """Score only real image centers. Padding supplies context near an edge."""
    half = template.shape[0] // 2
    height, width = np.array(padded.shape) - 2 * half
    x, y = center
    radius = 45 if missed < 10 else 120
    left, right = max(0, x - radius), min(width - 1, x + radius)
    top, bottom = max(0, y - radius), min(height - 1, y + radius)
    window = padded[top:bottom + 2*half + 1, left:right + 2*half + 1]
    scores = 1.0 - cv.matchTemplate(window, template, cv.TM_SQDIFF_NORMED)
    # Prefer shorter moves, relaxing the penalty after a tracking gap.
    dy, dx = np.ogrid[top-y:bottom-y+1, left-x:right-x+1]
    ranked = scores - 0.00004 * (dx*dx + dy*dy) / (missed + 1)
    _, _, _, (u, v) = cv.minMaxLoc(ranked)
    return (left + u, top + v), float(scores[v, u])


def track_pen(video, seed, end='top'):
    half = 23
    x0, y0, t0 = seed
    cap = cv.VideoCapture(str(video))
    width = int(cap.get(cv.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv.CAP_PROP_FRAME_HEIGHT))
    if not (0 <= x0 < width and 0 <= y0 < height and np.isfinite(t0) and t0 >= 0):
        cap.release()
        raise SystemExit("Invalid pen start. Pick a point inside the video at a nonnegative time.")
    pos = (min(round(x0), width - 1), min(round(y0), height - 1))
    template = None
    missed = 0
    axis = np.array([0.0, 1.0])
    rows, scores = [], []
    first = round(t0 * FPS)
    try:
        while True:
            ok, frame = cap.read()
            if not ok: break
            if len(rows) < first:
                rows.append(np.full(4, np.nan))
                continue
            padded = cv.copyMakeBorder(pen_feature(frame), half, half, half, half, cv.BORDER_REPLICATE)
            if template is None:
                # Keep the initial appearance fixed so a bad match cannot train the
                # tracker to follow a hand, shadow or background object.
                x, y = pos
                template = padded[y:y+2*half+1, x:x+2*half+1].copy()
                if template.std() < 4:
                    raise SystemExit("Too little pen contrast at the start. Use --pick on a clearer frame.")
            else:
                candidate, score = match_end(padded, template, pos, missed)
                if not np.isfinite(score) or score < 0.50:
                    missed += 1
                    rows.append(np.full(4, np.nan))
                    continue
                pos = candidate
                missed = 0
                scores.append(score)
            gray = cv.GaussianBlur(cv.cvtColor(frame, cv.COLOR_BGR2GRAY), (3, 3), 0)
            new = pen_direction(gray, *pos, axis)
            axis = 0.7 * axis + 0.3 * new
            axis /= max(np.linalg.norm(axis), 1e-6)
            # The second point is a direction guide, which can extend off screen.
            rows.append(np.r_[pos, pos + 60 * axis])
    finally:
        cap.release()
    if template is None:
        raise SystemExit("No frame at the requested start time. Choose an earlier frame.")
    return np.array(rows), (float(np.mean(scores)) if scores else None)


def intervals(scores, threshold):
    runs = find_objects(label(binary_closing(scores > threshold, iterations=1))[0])
    return [[round(s.start / FPS, 3), round(s.stop / FPS, 3)] for s, in runs if s.stop - s.start >= 2]


def check_sheet(video, pts, path):
    """Contact sheet: the tracked pen end drawn on 12 frames, so you can confirm it by eye."""
    cap = cv.VideoCapture(str(video)); n = int(cap.get(cv.CAP_PROP_FRAME_COUNT))
    ok_idx = [k for k in range(len(pts)) if np.isfinite(pts[k, 0])]
    if not ok_idx: cap.release(); return False
    picks = [ok_idx[int(q)] for q in np.linspace(0, len(ok_idx) - 1, 12)]
    tiles = []
    for k in picks:
        cap.set(cv.CAP_PROP_POS_FRAMES, k); ok, f = cap.read()
        if not ok: continue
        cv.circle(f, tuple(int(v) for v in pts[k, :2]), 16, (88, 255, 144), 3)
        cv.circle(f, tuple(int(v) for v in pts[k, 2:]), 10, (255, 202, 94), 3)
        cv.putText(f, f'{k / FPS:.1f}s', (8, 28), cv.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)
        tiles.append(cv.resize(f, (320, int(320 * f.shape[0] / f.shape[1]))))
    cap.release()
    while len(tiles) % 4: tiles.append(np.zeros_like(tiles[0]))
    cv.imwrite(str(path), np.vstack([np.hstack(tiles[r:r + 4]) for r in range(0, len(tiles), 4)]))
    return True


def make_pick(src, out='pick.html'):
    with tempfile.TemporaryDirectory() as tmp:
        video = Path(tmp) / 'n.mp4'; normalize(src, video)
        cap = cv.VideoCapture(str(video)); frames = []
        for t in range(0, 14, 2):
            cap.set(cv.CAP_PROP_POS_FRAMES, t * FPS); ok, f = cap.read()
            if ok:
                frames.append([t, base64.b64encode(cv.imencode('.jpg', f, [cv.IMWRITE_JPEG_QUALITY, 82])[1]).decode()])
        cap.release()
    if not frames: raise SystemExit("Could not read frames from that video.")
    html = (HERE / 'pick.html.tmpl').read_text(encoding='utf8').replace('/*FRAMES*/', json.dumps(frames)) \
        .replace('MOVIE_NAME', json.dumps(str(src)))
    Path(out).write_text(html, encoding='utf8')
    print(f"Open {out} in a browser, click the END of the pen, and copy the command it shows.")


def doctor():
    print("Python", sys.version.split()[0], "OK" if (3, 11) <= sys.version_info[:2] <= (3, 13) else "(3.11 or 3.12 recommended)")
    print("FFmpeg", "OK" if shutil.which("ffmpeg") else "MISSING: install it and reopen the terminal")
    print("OpenCV", cv.__version__, "OK")


def analyze(src, dest=None, mode='auto', start=None, end='top', quiet=False):
    if not src.is_file(): raise SystemExit(f"Video not found: {src}")
    if dest is None:
        dest = Path('penlab-' + src.stem.replace(' ', '_'))
        k = 2
        while dest.exists(): dest = Path(f'penlab-{src.stem.replace(" ", "_")}-{k}'); k += 1
    dest.mkdir(parents=True, exist_ok=False)
    ff = ['ffmpeg', '-nostdin', '-v', 'error']
    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        video = Path(tmp) / 'normalized.mp4'
        normalize(src, video)
        used = mode; quality = None
        pts = track_tape(video) if mode in ('auto', 'tape') else None
        if pts is not None and not (np.isfinite(pts[:, 0]).mean() >= 0.25 or mode == 'tape'):
            pts = None
        if pts is not None:
            used = 'tape'
        else:
            used = 'pen'
            seed = start
            if seed is None:
                seed = find_seed(video, end)
                if seed is None:
                    shutil.rmtree(dest, ignore_errors=True)
                    raise SystemExit("Could not find the pen automatically.\nRun:  python penlab.py --pick "
                                     f'"{src}"\nclick the end of the pen in the page it makes, and use the command it prints.')
                if not quiet: print(f"Auto-found the pen end at x={seed[0]:.0f}, y={seed[1]:.0f}, {seed[2]:.1f}s. "
                                    "Check check.jpg. If it is wrong, use --pick.")
            pts, quality = track_pen(video, seed, end)
        if not len(pts): raise SystemExit("No frames decoded.")
        valid = np.isfinite(pts[:, 0])
        for sl, in find_objects(label(valid)[0]):
            pts[sl] = gaussian_filter1d(pts[sl], 1.25, axis=0)
        check_sheet(video, pts, dest / 'check.jpg')
        raw = subprocess.run(ff + ['-i', str(video), '-vn', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'],
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        audio = np.frombuffer(raw.stdout, dtype='<f4')
        scores = np.zeros(len(pts))
        for i in range(len(pts)):
            z = audio[i * 16000 // FPS:(i + 1) * 16000 // FPS]
            if len(z) > 1: scores[i] = np.std(np.diff(z))
        scores = 100 * np.clip(scores / max(np.percentile(scores, 98), 1e-8), 0, 1)
        threshold = min(95, max(12, float(np.median(scores) * 3)))
        spans = intervals(scores, threshold)
        points = [p.round(2).tolist() if good else None for p, good in zip(pts, valid)]
        with (dest / 'measurements.csv').open('w', newline='') as f:
            w = csv.writer(f); w.writerow(['seconds', 'tail_x', 'tail_y', 'shaft_x', 'shaft_y', 'audio_0_100'])
            for i, p in enumerate(points): w.writerow([round(i / FPS, 4), *(p or [''] * 4), round(scores[i], 2)])
        (dest / 'intervals.json').write_text(json.dumps(spans, indent=2))
        template = (HERE / 'viewer.html').read_text(encoding='utf8')
        data = dict(points=points, levels=scores.round(2).tolist(), gate=round(threshold, 2), spans=spans, mode=used)
        html = template.replace('/*DATA*/', json.dumps(data, allow_nan=False)) \
            .replace('MOVIE_DATA', base64.b64encode(video.read_bytes()).decode())
        (dest / 'replay.html').write_text(html, encoding='utf8')
        rate = valid.mean()
        if not quiet:
            what = "both tape bands" if used == 'tape' else "the pen end"
            print(f"Mode: {used}. Candidate positions for {what} in {rate:.0%} of frames. {len(spans)} sound candidates.")
            if used == 'pen':
                if quality is not None:
                    print(f"Mean template similarity on accepted matches: {quality:.2f}.")
                print("Coverage and similarity cannot verify accuracy. Inspect the green ring in check.jpg.")
                print("In pen mode the second ring is only a rough guess of the pen's direction.")
            if rate < 0.6: print("WARNING: tracking was lost for a lot of the clip. Open check.jpg before trusting anything.")
            if not audio.size: print("No audio decoded. Motion is still available.")
            print("Open this in a browser:", dest / 'replay.html')
            print("Confirm the tracking in:", dest / 'check.jpg')
    return dest, used, rate


def parse_start(text):
    try:
        x, y, t = [float(v) for v in text.split(',')]
        return x, y, t
    except ValueError:
        raise SystemExit('--start needs three numbers, like --start 312,208,2.5 (x, y, seconds). '
                         'Use --pick to get them by clicking.')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('movie', type=Path, nargs='?')
    p.add_argument('output', type=Path, nargs='?', help='Optional new folder for results')
    p.add_argument('--start', help='x,y,seconds of the pen end (get it with --pick)')
    p.add_argument('--end', choices=['top', 'bottom'], default='top', help='Which end of the pen shows (auto-find only)')
    p.add_argument('--tape', action='store_true', help='Force the two-band tape tracker')
    p.add_argument('--pen', action='store_true', help='Force the plain-pen tracker')
    p.add_argument('--pick', action='store_true', help='Make pick.html to click the pen end')
    p.add_argument('--check', action='store_true', help='Check Python, FFmpeg and OpenCV')
    a = p.parse_args()
    if a.check: doctor(); sys.exit()
    if not a.movie: p.error('give a video, for example: python penlab.py my-video.mov')
    if a.pick: make_pick(a.movie); sys.exit()
    analyze(a.movie, a.output, 'tape' if a.tape else 'pen' if (a.pen or a.start) else 'auto',
            parse_start(a.start) if a.start else None, a.end)
