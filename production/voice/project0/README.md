# Voice generation — Qwen3-TTS for all new videos

**Global default:** Qwen3-TTS VoiceDesign, model `Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign`.

Every new video should use the same approved designed voice: young adult male American storyteller; rich, slightly gritty; expressive, charismatic, emotionally dynamic; energetic excitement, suspense, comedic timing, strong emphasis; rapid but crystal-clear; natural phrasing and varied pitch. Avoid flat, sleepy, synthetic, or monotonous delivery.

## Free narration workflow

1. Open [Qwen3_TTS_All_Videos.ipynb](../../notebooks/Qwen3_TTS_All_Videos.ipynb) in Google Colab.
2. Select a free GPU (T4 if offered) under Runtime settings. Do not pay or add a payment method.
3. Set `VIDEO_ID` and paste that video's exact approved script into `SCRIPT`.
4. Run all cells. The notebook submits the entire script in one generation call and downloads a WAV plus metadata JSON.
5. Listen to the WAV. Generate Faster-Whisper word timings from that exact WAV only after checking it.
6. Keep generated WAVs and metadata out of the public repository. Store them in the private/local production workspace.

If Colab does not offer a compatible free GPU, stop and retry later. Do not switch to paid compute. The model is relatively large; this notebook has not yet been runtime-tested on the user's free Colab allocation.

## Voice boundaries

- Qwen VoiceDesign creates a synthetic voice from a text description; it does not clone `Vince.mp3` or another speaker.
- Use the approved voice description consistently for all new videos.
- One continuous narration take per video; no sentence-by-sentence files.
- Existing completed audio is preserved. Do not overwrite or regenerate it automatically.
- Kokoro Adam is no longer the default for new narration. Old Kokoro workflow files remain for historical reference; do not run them for new videos.
- Do not commit audio, reference recordings, model weights, private scripts, or Colab credentials.

## Model references

- https://github.com/QwenLM/Qwen3-TTS
- https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign
