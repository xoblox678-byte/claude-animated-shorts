# Official narrator — Qwen3-TTS VoiceDesign

**Status:** The approved narrator direction is now implemented as a direct VoiceDesign workflow. First Colab generation and alignment test are still pending.

## Voice direction

- ID: qwen3_official_narrator
- Model: Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign
- Language: English, American-English delivery target
- Voice: young adult male American storyteller; naturally rich, slightly gritty voice; extremely expressive, charismatic and emotionally dynamic; explosive excitement, dramatic suspense, sharp comedic timing, strong vocal emphasis; rapid but crystal-clear speech; natural conversational texture; never flat or monotonous.
- Narration: one continuous take per video.
- Budget: PHP 0. Free GPU only; no paid API or paid cloud runtime.

## No cloning / no reference audio

The user cannot use the Qwen Base voice-cloning workflow and does not want to clone the audition. This route calls generate_voice_design directly with a fixed natural-language description. It does not upload reference audio, create a speaker embedding, or require a .pt voice prompt. Do not use ElevenLabs-generated Vince.mp3 as reference audio.

VoiceDesign is prompted afresh for each generation. The fixed description aims to keep the delivery consistent, but exact speaker identity is not guaranteed to be perfectly identical between runs. Do not describe this as a persistent cloned voice. The approved audition remains the target sound.

## Android-friendly free Colab

Open notebooks/Qwen3_VoiceDesign_Free_Colab.ipynb in Google Colab.

1. Sign in to Google Colab.
2. Select Runtime → Change runtime type → T4 GPU if one is offered. Free GPU availability is not guaranteed.
3. Run the install cell, then mount Google Drive.
4. Paste the full spoken narration into the script cell as one continuous take.
5. Run generation. The WAV is saved in Google Drive under AnimatedShorts/voice.
6. Listen to it before production. If Colab has no GPU, stop and retry later; do not pay for an upgrade.

The model and API follow the official Qwen3-TTS implementation: https://github.com/QwenLM/Qwen3-TTS

## Project generator

tools/generate_voice_design.py extracts text between the existing SCRIPT:START and SCRIPT:END markers, removes bracketed production-only directions, preserves punctuation, generates one continuous take, and writes mono PCM-16 WAV plus a JSON sidecar.

Install and run in a CUDA GPU environment:

    python -m pip install -U qwen-tts soundfile
    python tools/generate_voice_design.py --script production/scripts/your_script.md --out production/voice/your_video/voice.wav

Do not run this model on the standard CPU-only GitHub Actions runner.

## Alignment and captions

After generation, run the existing Faster-Whisper alignment and validator against the exact WAV and script:

    python tools/align_words.py --audio production/voice/your_video/voice.wav --script production/scripts/your_script.md --out-dir production/voice/your_video/alignment --model medium --language en --threads 4

    python tools/validate_words.py --words production/voice/your_video/alignment/words.json --script production/scripts/your_script.md --audio-seconds "$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 production/voice/your_video/voice.wav)"

Validation is not proof of perfect acoustic alignment; inspect low-confidence or interpolated words.

## Preservation

- Keep Kokoro available as legacy tooling until Qwen VoiceDesign passes a real generation and alignment test.
- Do not overwrite Operation Mincemeat narration, its approved WAV, metadata, or words.json.
- Do not rewrite existing scripts or shot plans as part of this change.
- Use Qwen for a new test narration first; switch the production default only after listening and alignment checks pass.
- Never commit WAVs, MP3s, private voice samples, or model caches to the public repository.
- No paid ElevenLabs, Qwen API, or cloud GPU.
