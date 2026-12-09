# Project 0 — Qwen3-TTS VoiceDesign

This is a **Project 0-only audition path** for the Qwen3-TTS VoiceDesign model.

## Important boundaries

- This uses Qwen **VoiceDesign** from a text description. It does not clone the voice in `Vince.mp3` or any other real speaker.
- The approved voice direction is a young adult male American storyteller: rich, slightly gritty, expressive, charismatic, emotionally dynamic, energetic, clear, with dramatic suspense and comedic timing.
- The global `video.config.json` default remains Kokoro `am_adam`. Do not change it.
- Do not add generated audio, reference recordings, model weights, private scripts, or Colab credentials to this public repository.
- Do not use paid APIs, paid Colab, or paid runners.
- This is an audition/test only. Do not replace production audio, update Project 0's production workflow, render the final video, merge, or push to main until the user listens to and approves the generated WAV.

## Run the free Colab audition

1. Open [Project0_Qwen_VoiceDesign_Audition.ipynb](../../notebooks/Project0_Qwen_VoiceDesign_Audition.ipynb) in GitHub.
2. In Colab, choose **Runtime → Change runtime type → T4 GPU** only if a free GPU is offered. Do not upgrade or add a payment method.
3. Run the cells in order.
4. Paste the approved Project 0 script into the `SCRIPT` variable. Do not use the transcript from `Vince.mp3`; that file was a voice audition, not the Project 0 script.
5. Download and listen to `project0_qwen_voicedesign.wav`.
6. Check the duration and narration delivery. Generate word timings from this exact WAV only after the voice is approved.

The notebook sends the complete script in one VoiceDesign generation call to preserve a continuous narration take. If the free Colab runtime has no compatible GPU or cannot load the model, stop; do not pay for compute.

## Model and license

Model: `Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign`

The Qwen3-TTS source repository identifies Apache-2.0 licensing. Review the exact model card and license before redistributing model files or building a production deployment:
- https://github.com/QwenLM/Qwen3-TTS
- https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign

## Current status

- Project 0-only config: added on this branch.
- Free Colab audition notebook: added on this branch.
- Actual Colab run: not yet tested from this repository.
- Generated WAV: not yet created or approved.
- Production workflow/configuration: unchanged.
- Global Kokoro Adam default: unchanged.
- No audio files or model weights committed.
