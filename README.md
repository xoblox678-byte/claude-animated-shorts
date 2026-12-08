# Claude Animated Shorts

A free, automated vertical animated-commentary production project built with Remotion and three.js. The current customized target is **30–60 seconds**, 1080x1920 at 30 fps, using original stories, expressive 2D cartoon characters, and cinematic 3D environments.

The bridge short is the existing visual/technical template; its 67-second runtime is not the target for new videos.

## Team workflow

- **ChatGPT writes and coordinates:** researches topics, checks facts, writes narration and scene briefs, and handles repository coding/debugging where possible.
- **Any available one of the user's seven Claude accounts is the active video maker:** animation, editing, captions, sound integration, rendering, and QA. The account currently doing the work is not fixed; continue from the repository handoff, not from a particular chat.
- Previous work from any Claude account remains in the repository. Do not assume an account is unavailable or assigned based on an old conversation.

Read `PROJECT-0-TEST-STATUS.md`, `production/CREATIVE_BRIEF.md`, and the applicable video handoff before continuing. They are the shared source of truth for roles, style, approved narration, handoff files, and production checks.

## Creative target

Original animated commentary inspired by the pacing and visual energy the user likes in RicksClips: fast hooks, expressive reactions, funny/dramatic escalation, simple outlined 2D characters acting inside colourful detailed 3D worlds, cinematic camera movement, bold synchronized captions, and a deep energetic male narration voice.

The reference is for broad creative direction only. Do not copy its scripts, exact scenes, characters, branding, or distinctive assets.

## What's inside

| Path | What it is |
|---|---|
| `production/CREATIVE_BRIEF.md` | Shared creative direction, roles, and production contract |
| `production/CLAUDE4_HANDOFF.md` | Focused Video 1 production assignment; usable by whichever Claude account is active |
| `video.config.json` | Current runtime, resolution, caption, voice, and render settings |
| `SKILL.md` | Original cartoon 3D short workflow and technical look guide |
| `src/videos/bridge/` | Existing bridge short: world, characters, ink, lens blur, grade, story/camera |
| `templates/bridge/` | Reusable source template for new 3D cartoon environments |
| `templates/audio/` | Synthesized sound effects and music tools |
| `production/scripts/` | Narration scripts and voice audition text |
| `production/shotplans/` | Timed visual edit plans |
| `src/captions/` | Word-synchronized caption components |
| `references/STYLE_BIBLE.md` | Measured storytelling and visual reference notes |
| `.github/workflows/` | Automated voice, alignment, caption, and render checks |

## Voice and captions

- Kokoro voice: `am_adam`
- Speed: `1.15`
- Word timings: Faster-Whisper
- Captions: bold white text with dark outline, synchronized to word timings

Kokoro's emotion range is limited; scripts and punctuation should create expressive delivery without promising unsupported emotion controls.

## Production principles

1. ChatGPT supplies a fact-checked, production-ready script and scene brief.
2. The currently available Claude account uses that approved package to produce the video.
3. Render a short preview and inspect the actual frames and audio before full production.
4. Run type checks, render validation, caption/audio synchronization, and frame QA.
5. Report only what was actually rendered and checked.

## License

The code and docs are MIT (see `LICENSE`). Reference materials are for style study only.
