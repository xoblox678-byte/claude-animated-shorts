# Voice generation (Kokoro only)

The project uses local Kokoro TTS. There is no external voice API, paid plan, API key,
voice cloning, or user-recorded narration in this workflow.

- Engine: `kokoro`
- Voice: `af_heart` (American English)
- Speed: `1.0`
- Output: mono WAV, 24,000 Hz, PCM-16
- Script source: the text between `<!-- SCRIPT:START -->` and `<!-- SCRIPT:END -->`

## Generate narration

From the repository root, install the system phonemizer and Python dependencies:

```bash
sudo apt-get update
sudo apt-get install -y espeak-ng
python -m pip install -r tools/requirements-kokoro.txt
python tools/generate_voice.py \
  --script production/scripts/test10.md \
  --out production/voice/test10/voice.wav
```

The first run downloads the open Kokoro model and voice data into the local Hugging Face
cache. Keep that cache outside the repository. Generated WAVs and their JSON metadata
stay in the ignored/local production output area; do not commit generated audio.

Use `--force` only when intentionally replacing a previous take. Use `--speed 1.0`
unless a script has been reviewed and needs a different pace.

## Validate the generator without downloading the model

```bash
python tools/generate_voice.py --self-test
```

Word timestamps are a separate next step: run `tools/align_words.py` on the generated WAV
after generation. Do not use the hand-written `words.sample.json` as final timings.
