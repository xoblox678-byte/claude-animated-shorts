# Creative brief and production handoff

This file is the shared source of truth for every new short. Read it before writing, planning, animating, or rendering a video.

## Team responsibilities

- **ChatGPT — writer:** researches the chosen topic, checks factual claims, writes the original narration, builds the scene-by-scene creative brief, and supplies dialogue, visual beats, and timing targets. ChatGPT does not own video rendering.
- **Claude 1 — video maker:** turns the approved script and shot brief into the finished animated short. Owns scene implementation, animation, editing, captions, sound integration, rendering, and technical QA.
- **Claude 2 — video maker:** also turns the approved script and shot brief into a finished animated short. It has the same production requirements as Claude 1; it is not limited to reviewing Claude 1.
- Both Claudes work from this same brief and the same approved script. They may make independent production passes, but must not silently change the story, factual claims, narration, or target style.

## Creative target

Make original animated commentary shorts inspired by the pacing, visual energy, and storytelling feel the user likes in RicksClips. Use the reference for broad creative direction only. Do not copy its scripts, exact scenes, characters, branding, or distinctive assets.

- Vertical 9:16, 1080x1920, 30 fps.
- Target runtime: 30–40 seconds, as configured in `video.config.json`.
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
5. **Length:** write to the configured 30–40 second target. Aim around 115–145 spoken words, then validate against the generated audio; do not pad with filler.
6. **Visual direction:** for each beat, specify character action/expression, environment/props, camera framing/movement, and any sound cue. Visuals should act out the story rather than merely repeat the narration.
7. **Voice notes:** mark only meaningful delivery changes (e.g. [shocked], [whisper], [deadpan]); these are performance notes and must not be read aloud by the TTS.

Do not invent facts, quotations, dialogue presented as historical fact, or visual events. If dialogue is reconstructed for comedy, make it clear it is dramatized and do not attribute it as a real quote.

## Production requirements (Claude 1 and Claude 2)

- Read the approved script and all visual beats before starting.
- Preserve the narration text exactly unless ChatGPT approves a revision.
- Use the existing Remotion + Three.js project and its established visual pipeline where appropriate; do not replace working systems without a reason.
- Use the configured Kokoro voice and speed. Generate word-level timings with Faster-Whisper and synchronize captions to those timings.
- Build original character performances and environments that serve each beat. Reuse the bridge template's rendering technology and look values where suitable, but do not force bridge-specific soldiers, props, or story assets into unrelated topics.
- Render a short preview first. Inspect actual frames and listen to the audio; a successful workflow status alone is not visual or audio approval.
- Run type-checks, render validation, caption/audio sync checks, and frame QA. Report failures honestly.
- Deliver the MP4 plus the script, shot plan, voice metadata, word timings, and QA report. State what was actually rendered and checked.

## Handoff format

Each approved video package should live under `production/`:

- `production/scripts/<video-id>.md` — exact narration, performance notes, verified facts, and sources.
- `production/shotplans/<video-id>.json` — timed visual beats and source-frame/scene instructions.
- `production/voice/<video-id>/` — generated audio, metadata, and word timings (do not commit private user recordings).
- `production/out/<video-id>/` — preview/final render and QA outputs.

Claude 1 and Claude 2 must both follow this contract. The user decides which finished render to keep.
