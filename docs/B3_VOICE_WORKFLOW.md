# Voice workflow (Batch B3) - beginner guide

Budget: PHP 0. Everything here is free and open source.

## What this gives you

You record the script on your Android phone. A free tool listens to the recording and writes
`words.json`: every word with the exact second it starts and ends. The video captions are built
from that file, and the animation cuts are placed from it, so the video follows your voice.

## What works today (Phase 1) and what does not yet

| Piece | Status |
|---|---|
| Script, shot plan, sample timings | Done (files in this repo) |
| `tools/validate_words.py` (checks a words.json) | Done and tested |
| `tools/align_words.py` (recording to words.json) | Written and tested with simulated data; the Whisper model itself is NOT tested yet |
| Private repo + cloud workflow that runs the tools for you | NOT built yet (Phase 2) |
| Rendering the video | NOT built yet (later batches) |

You cannot run the Python tools on the phone. In Phase 2 a free cloud job will run them for you.

## Step 1: record (you can do this now)

1. Open `production/scripts/test10.md` and read the recording tips in it.
2. Use any recorder app. Record the whole script in ONE take, about 10 seconds.
3. Keep the file on your phone. Do not upload it anywhere yet.

## Privacy rules (important)

- This repository is PUBLIC. Anything committed to it is public, and deleting a file later does not
  remove it from the history.
- **Never upload a voice recording to this public repository.**
- GitHub's web upload does not apply `.gitignore`, as far as I know. `.gitignore` is only a safety net.
- Recordings go to a separate PRIVATE repository (Phase 2). Only the tools in this repo are used there.
- `words.json` contains your script text. If a script itself must stay private, keep `words.json` private too.

## What the tools do

**`tools/align_words.py`**

1. Converts the recording to a plain WAV (ffmpeg).
2. Runs faster-whisper (model `small`, CPU) to get word times.
3. Matches the heard words onto your script's own words, so your spelling is kept.
4. Writes `words.json` and `align_report.md`. If too few words match, or the validator finds
   errors, the words are saved as `words.rejected.json` instead, and the tool stops with an error.

**`tools/validate_words.py`** checks a `words.json` for:

- times in seconds (not milliseconds), in order, no overlapping words;
- the same words as the script;
- the last word ending before the audio ends;
- and, with `--shotplan`, that every scene cut and source frame range works out.

Self-test (no setup needed, Python 3 only): `python tools/validate_words.py --self-test`

## The words.json format (times in SECONDS)

```json
{
  "version": 1,
  "language": "en",
  "words": [
    { "text": "This", "start": 0.35, "end": 0.55 },
    { "text": "bridge", "start": 0.55, "end": 0.88 }
  ]
}
```

`production/voice/test10/words.sample.json` is a hand-written SAMPLE for testing. It is not measured
from any recording.

## Files in this batch

- `production/scripts/test10.md` - the 10-second test script and recording tips
- `production/shotplans/test10.json` - scene cuts anchored to words
- `production/voice/test10/words.sample.json` - sample timings
- `tools/requirements.txt` - exact package versions (Python 3.12)
- `tools/align_words.py` - recording to words.json
- `tools/validate_words.py` - checks
- `docs/B3_VOICE_WORKFLOW.md` - this guide

## Known limits

- The shot plan reuses frames of the original bridge animation. Cuts follow your voice; the
  expressions and camera moves inside each scene are the original's.
- Visuals have not been checked yet. That needs a rendered still frame in a later batch.
- The free speech model can mishear words. `align_report.md` lists words to check by ear.
