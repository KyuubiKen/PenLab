# Pen Lab: the hidden handwriting experiment

Can you guess a short phrase and a doodle from a moving pen and the sound of writing, with the page out of view? Pen Lab measures the motion and finds the writing sounds. A person or an AI still has to interpret them. No handwriting recognizer is included, and the original guesses were not confirmed (see the end).

## Quick start (about 5 minutes, no tape needed)

You need Python 3.11 or 3.12 and FFmpeg. Check with `python penlab.py --check` after step 1.

```
git clone https://github.com/KyuubiKen/PenLab && cd PenLab
python -m pip install --only-binary=:all: -r requirements.txt
python demo.py
python penlab.py "my-video.mov"
```

(`python3` on macOS or Linux, `py` on Windows.)

1. `demo.py` builds three synthetic clips (taped pen, plain pen, plain pen with a given start), tracks them, and prints PASS or FAIL with the error in pixels. If it passes, your setup works.
2. `penlab.py "my-video.mov"` finds the pen by itself. It uses tape if it sees two colored bands, otherwise it follows a plain pen. Open the `replay.html` it prints, and look at `check.jpg` to confirm the green ring sits on the end of the pen.
3. If it grabs the wrong thing, run `python penlab.py --pick "my-video.mov"`, open `pick.html`, click the end of the pen, and run the command it shows.

Want to see it before installing anything? Open `sample.html` in a browser.

## Record a fair trial

1. Use a harmless invented phrase and a simple doodle. Save the answer privately before analysis.
2. Prop up a phone facing the writer, steady and well lit, 10 to 40 seconds at 30 fps or higher. Keep the upper pen and fingers visible and the page and pen tip out of frame. Leave 2 seconds of quiet at each end, in a quiet room with no music. A marker or pen that scratches audibly helps.
3. A light pen against a darker background works best for the plain-pen mode. Tape is optional: a bright green band on the blunt end and a royal blue band farther down the barrel make tracking more reliable. Keep them at least 10 pixels apart in frame.
4. Give the reviewer only a neutrally named clip. Do not hint at a subject, word count or drawing. Save the first prediction before giving any feedback. Score exact wording and drawing identity separately. Run several trials, including unrelated words. Keep assisted attempts separate.

## Reading the results

- `check.jpg` shows the tracked pen end on 12 frames. Always look at it first. A high percentage can still mean the tracker is following the wrong object.
- The terminal reports the share of frames with candidate positions. For plain pens it also shows mean template similarity for accepted matches, excluding the starting frame and gaps. Both figures can be high while the tracker follows the wrong object. Check the green ring visually.
- Plain-pen mode keeps a fixed image of the starting point. It emphasizes light, neutral colors, favors nearby matches and widens the search after repeated misses. If the pen rotates, changes brightness or disappears, gaps can occur. Pick a representative frame if needed. The green center stays inside the frame. The blue direction guide can extend beyond it.
- To test gap recovery, boundary handling and invalid starts, run `python -m unittest test_tracking`. Run `python demo.py` separately for the synthetic accuracy checks.
- In `replay.html`, play with slow motion and the sound buttons. Blue marks frames above an audio threshold, and the buttons group nearby peaks. Listen for scratching and exclude taps, speech and movement. The automatic intervals are starting points.
- In plain-pen mode the second ring is only a rough guess of pen direction. Compare the trace at distances 0, 1 and larger, and treat shapes that change with distance as unreliable. With tape, a starting multiplier is the physical green-to-tip distance divided by green-to-blue distance. The estimate is green + multiplier x (blue - green). Perspective, grip changes and tilt can move it away from the real tip.
- `measurements.csv` and `intervals.json` hold the numbers. Coordinates are in pixels on the resized video (720 px max side), right and down positive, at 30 fps. Audio is relative frame-to-frame sound activity on a 0 to 100 scale. It is not a probability.
- Sketch one candidate per group, test the same reading at several distances, record contradictions before using language context, and keep unresolved gaps.

## Troubleshooting

- `FFmpeg was not found`: install it, reopen the terminal, and check `ffmpeg -version`.
- `pip install` runs for minutes and shows a compiler: stop it and use `--only-binary=:all:` as above.
- "Could not find the pen automatically": run `--pick`.
- Tracking lost partway: better lighting, a plainer background, or tape. Re-run with `--start x,y,seconds` from a moment where the pen is clear.
- Everything is under `penlab-<video name>/`. Each run makes a new folder, and nothing is uploaded anywhere.

See `TRY_IT_YOURSELF.md` for the step-by-step version.

## Reusable prompt

> Run a blind handwriting experiment on this recording. First list time ranges for likely writing sounds, taps, pauses and uncertain events. Track the visible end and shaft angle, checking for drift. Compare the movement of the grip and several plausible distances along the pen. If supplied, use the measurements and review the candidate intervals. Group likely strokes before guessing any words. Explain which shapes persist, which depend on projection, and which letters come from language context. Give one best phrase and drawing guess, with timestamps and uncertain gaps. Separate the measured trace from any illustrated interpretation. If a tool or audio is unavailable, say so. Do not ask for hints before saving your first guess.

## What happened in the original trial

The phone clip lasted about 36.7 seconds. I cropped to the lower 720 × 600 pixels, sampled at 30 fps and used OpenCV template matching with several manually selected white-pen examples. A continuity penalty discouraged jumps. I restricted the search in a segment where the tracker drifted, smoothed positions and fitted both barrel edges. I also compared optical flow near the hand. The original recording did not have colored tape.

I checked the sound and spectrogram, manually selected 27 possible sound spans and compared projections at several lengths. The original projected point was (x + L sin θ, y + L cos θ), with θ measured from downward vertical toward the right. Mirroring x helped view motion from the opposite side. The tip depth and contact state were not observed. Multiple sounds can come from one stroke and vice versa.

The first guess was wrong. Subsequent guesses incorporated feedback, including that “AI” plus a face was close. I proposed “AI IS CRAZY” and a face after interpreting a right–left–right movement around 23.4–24.3 seconds as a possible Z and using context to fill gaps. That final answer was unconfirmed when this guide was made. The green letters in the original replay were hand-authored SVG paths timed to the audio. They illustrate the interpretation. They do not establish the hidden handwriting or an accuracy rate.

### Original case files

* case/session.csv contains 986 smoothed position and angle samples from 2.0 through about 34.83 seconds, with the hand-selected sound interval IDs. No media is needed to inspect it.
* case/refined.py lists the original 27 intervals. case/replay.py contains the manually chosen letters and SVG paths. The source files use fixed coordinates and times for one particular recording only.
* To examine the original processing with the original MOV, work in a fresh copy of case and run `python rebuild.py "/path/to/original.mov"`. This optional reconstruction driver requires the original source, which is excluded. For the projection comparison, install matplotlib and run `python compare.py` there after rebuilding. Use penlab.py instead for new recordings.

The reusable version changes the visual tracker and automates a first pass at audio segmentation. It does not reproduce the original trial conditions exactly. The synthetic demonstration checks the mechanics only.

### What has and has not been tested

The reusable plain-pen tracker is a simpler method than the original clip-specific pipeline. It was tested on synthetic clips only (see `demo.py`), where it follows a known pen to within a few pixels. It has not been validated on real handwriting footage, and nothing here shows that hidden handwriting can be decoded. Please publish unsuccessful attempts along with successful ones.
