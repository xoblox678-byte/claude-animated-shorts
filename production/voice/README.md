# Voice production — Qwen3-TTS (all new videos)

**Global narrator:** the approved Qwen3-TTS VoiceDesign voice. Every new video uses this voice and one continuous narration take. Existing finished audio is preserved.

## Free-only production path

1. Open the shared [Qwen3-TTS All Videos notebook](https://colab.research.google.com/github/xoblox678-byte/claude-animated-shorts/blob/project0/qwen-voicedesign/notebooks/Qwen3_TTS_All_Videos.ipynb).
2. Use a free Colab GPU only if one is offered. Never upgrade, add a payment method, or use paid compute. If no free GPU is available, stop and retry later.
3. Set `VIDEO_ID` and paste the exact final approved script into `SCRIPT`.
4. Run the notebook from top to bottom. It generates one WAV, metadata JSON, then runs Faster-Whisper against that exact WAV.
5. Download the WAV, metadata JSON, `words.json`, and `align_report.md`. Use `words.json` only when the notebook reports trusted alignment. If it creates `words.rejected.json`, stop and inspect the report; never use rejected timings.
6. Listen to the WAV before animation production. Keep generated audio out of the public repository; upload only the required production files to the private/local project storage.

## Outputs

- `<VIDEO_ID>_qwen_narration.wav` — mono PCM-16 narration at the model's returned sample rate.
- `<VIDEO_ID>_qwen_narration.json` — model, voice description, duration, and script hash.
- `words.json` — validated script word timings in seconds.
- `align_report.md` — matching statistics and words that need listening review.

## Important

- The notebook is the supported Qwen generation and alignment route. Standard GitHub Actions runners do not provide a guaranteed GPU, so Qwen inference is not run in Actions.
- `tools/generate_voice.py` is retained for legacy Kokoro compatibility and deliberately refuses to generate when the global config selects Qwen.
- The old `phase2-kokoro-voice` and `phase3-kokoro-alignment` Actions are legacy Kokoro workflows. Do not run them for new videos.
- Do not use old Kokoro Adam files, voice audition transcripts, or sample timings as narration for new videos.
