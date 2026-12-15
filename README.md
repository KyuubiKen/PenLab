# Pen Lab • The hidden handwriting experiment

Can you guess a short phrase and a doodle from moving pen parts and writing sounds? The experiment measures motion. A person or an AI still has to interpret it. No trained handwriting recognizer is included.

## Try it without installing anything

Open **sample.html** in a browser. This synthetic test shows two dots moving together and plays a tone from 1 to 2 seconds. Try the distance slider and frame stepping. For a no-code attempt with a real clip, follow the recording steps below and give the included prompt and your video to an assistant that can inspect video and audio. Results and tools vary.

## Record a fair trial

1. Use your own handwriting or a consenting volunteer, with a harmless invented phrase. Keep personal information out of frame and audio.
2. For the reusable tracker, wrap one bright green tape band around the blunt end and a royal blue band farther down the barrel, above the grip. Leave both bands visible and at least 10 pixels apart in the resized recording. Avoid similar colors behind the pen. The original experiment used an unmarked white pen and custom tracking.
3. Prop up a phone facing the writer. Record a short, steady, well-lit 10–40 second clip at 30 fps or higher. Keep the upper pen and fingers visible. For the blind test, keep the page and tip out of frame. Leave two seconds of quiet at each end. Use a quiet room and no music.
4. Save the real answer privately before analysis. Give the reviewer only a neutrally named clip. Do not hint at a subject, word count or drawing. Save the first prediction before giving feedback. Score exact wording and drawing identity separately. Run several trials, including unrelated words. Keep assisted attempts separate.

## Use the local tracker

Use Python 3.11 or 3.12 and FFmpeg with H.264 and AAC support. Check that `ffmpeg -version` works in a terminal. Unzip the folder, open a terminal there and run the following commands. On Windows you can replace python with py. On macOS and Linux you may need python3.

```
python -m pip install -r requirements.txt
python demo.py
python penlab.py "my-video.mov" trial-01
```

Use a new output folder for each run. Open **trial-01/replay.html** locally. It contains the video and sound. Share it only if you intend to share the recording. The scripts process media locally. The package has no original camera footage or microphone recording.

* Verify both rings stay on their bands at the start, middle and end. A high detection rate alone does not rule out false matches. If they drift, improve lighting or remove competing colors. Blank coordinates indicate missing bands. The two hue centers in penlab.py are 60 and 115 in OpenCV units.
* Use slow playback and the sound buttons. Blue shows frames above an audio threshold. The buttons group nearby peaks and skip isolated frames. Listen for scratching and exclude taps, speech and movement. The automatic intervals are starting points.
* Compare the trace at distances 0, 1 and larger. A rough starting multiplier is the physical green-to-tip distance divided by green-to-blue distance. The estimate is green + multiplier × (blue − green). Perspective, grip changes and tilt can move this estimate away from the tip. The plot auto-fits each setting. Mirror only when appropriate to the camera orientation.
* Review measurements.csv and intervals.json. Coordinates use the resized image in pixels, right and down positive, at 30 fps. Audio is relative frame-to-frame sound activity on a 0–100 scale calculated from differences of adjacent audio samples within each frame. It is not a probability.
* Sketch one candidate per group, then test the same reading at several distances. Record contradictions before using language context. Preserve unresolved gaps. If using an assistant, attach the movie, CSV and intervals with the prompt below. Review any privacy implications first.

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
