# Creative brief and production handoff

This file is the shared source of truth for every new short. Read it before writing, planning, animating, or rendering a video.

## Team responsibilities

- **ChatGPT — writer and technical coordinator:** researches the topic, checks facts, writes the approved narration and scene-by-scene creative brief, and handles repository coding, debugging, and technical preparation where possible.
- **Any available one of the user's seven Claude accounts — active video-production lead:** owns scene implementation, animation, editing, captions, sound integration, rendering, and production QA while assigned.
- The repository and `PROJECT-0-TEST-STATUS.md` are the shared source of truth. Account number, chat history, or a stale ZIP must never define project state.
- The active Claude account must use the approved script and this same creative brief. Do not silently change the story, factual claims, narration, or target style. Ask ChatGPT only when a real creative or technical blocker requires a decision.

## Creative target

Make original animated commentary shorts inspired by the pacing, visual energy, and storytelling feel the user likes in RicksClips. Use the reference for broad creative direction only. Do not copy its scripts, exact scenes, characters, branding, or distinctive assets.

- Vertical 9:16, 1080x1920, 30 fps.
- Target runtime: 30–60 seconds, as configured in `video.config.json`.
- Fast, immediately engaging narration: start on the hook; no logo, intro, or slow setup.
- A deep, energetic male Kokoro narration voice: `am_adam`, speed `1.15`. Delivery should feel expressive and surprised on shock/reveal beats, not monotone. The synthesis voice may have limits; use punctuation and carefully written phrasing rather than claiming an emotion control that the engine does not provide.
- Expressive, simple 2D doodle/cartoon characters with clear readable faces and physical acting, placed inside detailed, colourful, cinematic 3D environments.
- Dramatic character reactions, strong visual jokes, purposeful props, dynamic camera framing, zooms, pans, and cinematic transitions.
- Word-synchronized bold white captions with a dark outline, usually one or two words at a time. Emphasize key words without covering faces or important action.
- Original music and sound effects support the narration; narration remains clear and dominant.
- Every spoken beat should have a meaningful visual action or reaction. Avoid static slideshow scenes.

## Writing requirements (ChatGPT)

For each video, produce a production-ready package:

1. **Topic and fact check:** one compelling, visual story. Verify important names, dates, numbers, and causal claims. Keep a short source list with the script; distinguish verified facts from dramatic framing.
2. **Hook:** open with the strangest or most surprising true fact. No greetings or introductory filler.
3. **Narration:** conversational, punchy English, with contractions and short sentences. Build curiosity and escalate stakes. Use shocked reactions where the moment earns them, not in every sentence.
4. **Structure:** hook → quick context → escalating events → reveal/explanation → consequence or ironic payoff. End on a strong final line.
5. **Length:** write to the configured 30–60 second target. Aim around 115–220 spoken words, then validate against the generated audio; do not pad with filler. The final rendered narration must run 30–60 seconds.
6. **Visual direction:** for each beat, specify character action/expression, environment/props, camera framing/movement, and any sound cue. Visuals should act out the story rather than merely repeat the narration.
7. **Voice notes:** mark only meaningful delivery changes (e.g. [shocked], [whisper], [deadpan]); these are performance notes and must not be read aloud by the TTS.

Do not invent facts, quotations, dialogue presented as historical fact, or visual events. If dialogue is reconstructed for comedy, make it clear it is dramatized and do not attribute it as a real quote.

## Production requirements (active Claude account)

- Read the approved script and all visual beats before starting.
- Preserve the narration text exactly unless ChatGPT approves a revision.
- Use the existing Remotion + Three.js project and its established visual pipeline where appropriate; do not replace working systems without a reason.
- Use the configured Kokoro voice and speed. Generate word-level timings with Faster-Whisper and synchronize captions to those timings.
- Build original character performances and environments that serve each beat. Reuse the bridge template's rendering technology and look values where suitable, but do not force bridge-specific soldiers, props, or story assets into unrelated topics.
- Render a short preview first. Inspect actual frames and listen to the audio; a successful workflow status alone is not visual or audio approval.
- Run type-checks, render validation, caption/audio sync checks, and frame QA. Report failures honestly.
- Deliver the MP4 plus the script, shot plan, voice metadata, word timings, and QA report. State what was actually rendered and checked.
- Conserve usage: do not spend turns on repeated summaries, cosmetic reviews, or asking the user to paste repository files. ChatGPT can handle repository text/code changes directly. Use the active Claude account's time for actual video-production work.

## Handoff format

Each approved video package should live under `production/`:

- `production/scripts/<video-id>.md` — exact narration, performance notes, verified facts, and sources.
- `production/shotplans/<video-id>.json` — timed visual beats and source-frame/scene instructions.
- `production/voice/<video-id>/` — generated audio, metadata, and word timings (do not commit private user recordings).
- `production/out/<video-id>/` — preview/final render and QA outputs.

The user decides which finished render to keep.
