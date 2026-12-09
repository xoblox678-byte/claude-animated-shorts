# Official narrator — Qwen3-TTS

**Status:** The user has approved the Qwen3-TTS VoiceDesign audition as the official narrator. This replaces Kokoro Adam as the narrator for new productions after the reusable voice prompt has been prepared and the pipeline has passed its first real generation test.

## Voice identity

- ID: `qwen3_official_narrator`
- Model family: Qwen3-TTS 12Hz
- Reuse model: `Qwen/Qwen3-TTS-12Hz-1.7B-Base`
- Language: English (American-English delivery target)
- Delivery: highly emotional, energetic, expressive, natural, fast and punchy, with dramatic emphasis and varied pitch.
- Narration format: one continuous take per video.
- Cost target: PHP 0; use a free GPU session only. Do not use a paid API or paid cloud runtime.

## Important distinction

The approved audition was generated with Qwen3-TTS VoiceDesign. To keep the same designed speaker identity across future scripts, create a reusable voice prompt from that approved Qwen-generated audio using the official Qwen3-TTS Base demo. This is **not** cloning the ElevenLabs-generated Vince voice. Do not use Vince.mp3 as the reference.

## One-time setup: save the official voice prompt

1. Keep the approved Qwen VoiceDesign audition WAV on the phone.
2. Open the official Qwen3-TTS Hugging Face Space and select the **Base** model: https://huggingface.co/spaces/Qwen/Qwen3-TTS
3. Open **Save / Load Voice**.
4. Upload the approved Qwen-generated audition WAV as Reference Audio.
5. Enter this exact transcript as Reference Text:

   `Imagine waking up tomorrow... and discovering that your entire country has disappeared. No warning. No explanation. Just GONE! And the craziest part? Someone knew this was coming... but did absolutely NOTHING to stop it.`

6. Leave **Use x-vector only** unchecked so the saved prompt retains reference speech codes and speaker embedding.
7. Tap **Save Voice File** and download the resulting `.pt` file.
8. Store it in private Google Drive or the user's private storage. Never commit it to this public GitHub repository, never upload it as a public artifact, and do not replace it with Vince.mp3.

## Generate narration

The official generator is `tools/generate_voice_qwen.py`. It:
- extracts only the script between the existing SCRIPT markers;
- removes bracketed production-only directions but preserves expressive punctuation;
- loads the private saved Qwen voice prompt;
- uses Qwen3-TTS Base to generate the whole narration in one call;
- writes mono PCM-16 WAV plus a JSON metadata sidecar;
- refuses to overwrite existing output unless `--force` is explicitly supplied.

Example (GPU-backed Python 3.12 environment):

```bash
python -m pip install -U qwen-tts soundfile
python tools/generate_voice_qwen.py \
  --script production/scripts/your_script.md \
  --voice-prompt /content/drive/MyDrive/private/qwen3_official_voice.pt \
  --out production/voice/your_video/voice.wav
```

A CUDA GPU is required by this implementation. Use a free Google Colab GPU session when available; do not run this model in the standard CPU-only GitHub Actions runner. A free GPU is not guaranteed to be available at every moment.

## Word timings and captions

After generation, run the existing Faster-Whisper alignment and validator against the exact WAV and script:

```bash
python tools/align_words.py \
  --audio production/voice/your_video/voice.wav \
  --script production/scripts/your_script.md \
  --out-dir production/voice/your_video/alignment \
  --model medium --language en --threads 4

python tools/validate_words.py \
  --words production/voice/your_video/alignment/words.json \
  --script production/scripts/your_video.md \
  --audio-seconds "$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 production/voice/your_video/voice.wav)"
```

Use the actual script path in both commands. Do not claim the alignment is acoustically perfect merely because validation passes; inspect any interpolated or low-confidence words.

## Preservation and rollout

- Keep the existing Kokoro generator and Kokoro workflows available as legacy tooling until the Qwen path passes a real generation + alignment test.
- Do not overwrite the existing Operation Mincemeat narration, its approved WAV, its metadata, or its `words.json`.
- Do not rewrite existing scripts or shot plans as part of this voice-engine change.
- Do not change the current Video 1/Project 0 narration in place. Use Qwen for the next new narration first; after it passes, update the production default for new videos.
- Do not commit WAVs, MP3s, voice prompt `.pt` files, or other private voice assets to the public repository.
- No paid ElevenLabs, paid Qwen API, or other paid service.
