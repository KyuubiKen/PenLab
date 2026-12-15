# Try It Yourself: Pen Lab Hidden Handwriting Test

**Last checked:** 2026-12-15 (demo run on macOS, Python 3.11, FFmpeg 9.0)

## Overview
Pen Lab tracks the visible end of a pen and finds writing sounds in a video where the page and pen tip are hidden. It measures motion only. A person or an AI still has to interpret the trace, and no handwriting recognizer is included. No API key or account is needed.

## What to expect (read this first)
- In the original trial the first guess was wrong. The final guess came after feedback and was never confirmed.
- The letters in the original replay were hand-drawn illustrations timed to the audio. They are not proof the handwriting was decoded.
- The published research this builds on (HW-Spy, 2025) reports its own accuracy figures. Those do not transfer to your clip.
- Your result is real data only if you save your answer first, save the first guess before any feedback, and score it afterward.

## Prerequisites
- Python 3.11 or 3.12
- FFmpeg with H.264 and AAC support (`ffmpeg -version` must work in a terminal)
- A phone that records 30 fps or higher
- A light-colored pen against a darker background (tape is optional: bright green on the blunt end and royal blue farther down make tracking more reliable)
- A second person for a fair blind test (recommended)

## Step-by-Step

### Step 1: Check your setup
- [ ] Unzip the folder and open a terminal inside it
- [ ] Run `python -m pip install -r requirements.txt` (use `python3` on macOS or Linux, `py` on Windows)
- [ ] Run `python demo.py` and look for "All checks passed"
*Why this matters:* the demo uses a synthetic clip, so a pass proves your tools work before you record anything.
[Screenshot: terminal showing "Both bands detected in ..." and a path to demo-output/replay.html]

### Step 2: Look at the demo replay
- [ ] Open `demo-output/replay.html` in a browser
- [ ] Try the distance slider and frame stepping
- [ ] Play the sound buttons
*Why this matters:* you learn the controls on data where the answer is known.

### Step 3: Set up a fair trial
- [ ] Have the writer pick a harmless invented phrase and a simple doodle, and save it privately
- [ ] Optional: tape the pen, green on the blunt end and blue farther down, at least 10 pixels apart on screen
- [ ] Keep personal information out of frame and audio
*Why this matters:* a hidden answer saved in advance is what separates a test from a story.

### Step 4: Record
- [ ] Prop the phone facing the writer, steady and well lit, 10 to 40 seconds at 30 fps or higher
- [ ] Keep the upper pen and fingers visible, and the page and pen tip out of frame
- [ ] Leave 2 seconds of quiet at each end, in a quiet room with no music
*Why this matters:* the sound is half the evidence, so background noise ruins it.

### Step 5: Run the tracker
- [ ] `python penlab.py "my-video.mov"` (it finds the pen itself and makes a new `penlab-...` folder each run)
- [ ] Open `check.jpg` first: the green ring must sit on the end of the pen in all 12 frames
- [ ] If it is wrong, run `python penlab.py --pick "my-video.mov"`, click the pen end in `pick.html`, and run the command it prints, then open `replay.html`
*Why this matters:* a high detection rate can still hide false matches, so confirm by eye.

### Step 6: Interpret, blind
- [ ] Give the reviewer only a neutrally named clip, with no hint about subject, word count or drawing
- [ ] Use the prompt below, and save the first guess before giving any feedback
- [ ] Score exact wording and drawing identity separately, and keep assisted attempts apart
*Why this matters:* feedback between guesses is how the original trial drifted toward the answer.

### Step 7: Repeat
- [ ] Run several trials, including unrelated words
*Why this matters:* one success or failure tells you nothing about the method.

## Reusable prompt
> Run a blind handwriting experiment on this recording. First list time ranges for likely writing sounds, taps, pauses and uncertain events. Track the visible end and shaft angle, checking for drift. Compare the movement of the grip and several plausible distances along the pen. If supplied, use the measurements and review the candidate intervals. Group likely strokes before guessing any words. Explain which shapes persist, which depend on projection, and which letters come from language context. Give one best phrase and drawing guess, with timestamps and uncertain gaps. Separate the measured trace from any illustrated interpretation. If a tool or audio is unavailable, say so. Do not ask for hints before saving your first guess.

## Common Pitfalls
- Giving feedback ("you're close") between guesses. Save guess 1 untouched.
- Trusting a high detection rate without watching the rings.
- Counting hand-drawn replay letters as results.
- Skipping `check.jpg`. A high tracked percentage can still mean the wrong object.
- Background colors that match the tape.

## Troubleshooting
- **Symptom:** "Install FFmpeg and add it to PATH" → install FFmpeg, reopen the terminal, check `ffmpeg -version`.
- **Symptom:** `pip install` runs for many minutes and shows a compiler (clang) → it is building a package from source. Stop it and run `python -m pip install --only-binary=:all: -r requirements.txt` to force prebuilt wheels. This fixed it on an Intel Mac.
- **Symptom:** "Could not find the pen automatically" → run `--pick` and use the `--start` command it prints.
- **Symptom:** tracking lost or the ring jumps to the wrong object → better lighting, plainer background, tape, or a new `--start` from a moment where the pen is clear. With tape, the hue centers are 60 and 115 in `penlab.py`.
- **Symptom:** "No audio decoded" → the clip has no audio track. Motion still works.
- **Symptom:** output folder error → use a new folder name.

## Glossary
- **Tail / blunt end:** the visible end of the pen that is tracked.
- **Projection distance:** how far past the visible bands you guess the hidden tip is. The tool compares several.
- **Sound intervals:** time spans where audio activity looks like scratching. They are starting points, not answers.
- **Blind test:** the reviewer does not know the answer until the guess is saved.

## Sources
- Pen Lab package and README (this repo). The plain-pen tracker was tested on synthetic clips only.
- HW-Spy: Handwriting Inference by Tracing Pen-Tail Movements (2025), cited in the original ChatGPT thread, not re-verified by me
- "Towards a General Video-based Keystroke Inference Attack," USENIX Security 2023, cited in the same thread, not re-verified by me
- I don't know of any independent test showing this works on a silent, handheld clip.
