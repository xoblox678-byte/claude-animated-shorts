# Claude 4 — active production handoff

**Current assignment:** Produce Video 1, “The Man Who Never Was” (Operation Mincemeat).

## Read these files first

1. `production/CREATIVE_BRIEF.md` — roles, style, technical targets, production rules.
2. `production/scripts/video01_operation_mincemeat.md` — approved narration, scene directions, facts, and sources.
3. `video.config.json` — exact voice, caption, render, and runtime settings.
4. `SKILL.md` — existing rendering workflow and project-specific constraints.
5. `src/videos/bridge/` — inspect the existing visual/rendering architecture. Also read `production/shotplans/video01_operation_mincemeat.json`, the existing Video 1 shot brief; `production/shotplans/test10.json` is only a separate 10-second bridge-template test.

## Current production state — be precise

- The repository has a working Remotion + Three.js bridge short and a 10-second caption-sync test composition.
- The selected Video 1 script is prepared, with seven scene beats and a fact-check/source list.
- Voice helper scripts were updated to strip bracketed performance notes and normalize dashes/ellipses before synthesis/alignment.
- The Phase 4 10-second caption-sync GitHub Actions workflow previously completed successfully. This does **not** prove the Operation Mincemeat narration has been synthesized, aligned, rendered, or visually approved.
- The actual Kokoro duration for Video 1 has **not** yet been measured.
- A Video 1 shot-plan JSON already exists at `production/shotplans/video01_operation_mincemeat.json`. It contains six high-level timing-provisional beats; the approved script's scene-direction table has seven beats. Reconcile these during implementation so every script beat is covered. The JSON is a creative brief, not proof that the renderer already consumes its schema. `production/shotplans/test10.json` remains a separate 10-second bridge-template test.
- The bridge environment is not the Operation Mincemeat environment. The story needs purpose-built sea/coast, wartime office, map room, personal-effects inserts, identity reveal, and cemetery visuals. Reuse the rendering pipeline, not unrelated bridge story assets.
- Do not claim a complete video exists until a real MP4 has been rendered and checked.

## Your task

1. Inspect the repo and identify the simplest reliable production path that preserves the approved style and narration.
2. Generate the actual Kokoro narration using `am_adam` at speed `1.15`; measure its real duration. If it falls outside 30–60 seconds, report the measured duration and ask ChatGPT to revise the script rather than silently rewriting it.
3. Generate word-level timings with Faster-Whisper and validate every spoken token against the normalized script.
4. Inspect the existing `production/shotplans/video01_operation_mincemeat.json` and the actual renderer. Adapt or extend the existing shot brief only as needed, using a schema the renderer genuinely supports; do not overwrite it blindly or copy the bridge-only `test10.json` schema.
5. Build the seven visual beats in the approved script, reconciling them with the six higher-level groupings in the existing JSON shot brief, using expressive outlined 2D characters inside detailed cinematic 3D environments. Prioritize a compelling opening frame, readable props, dynamic camera movement, synchronized captions, and the final identity reveal.
6. Render a short preview first. Inspect actual frames and listen to the audio. Fix defects before the final render.
7. Run type-checks, render validation, caption/audio sync checks, and frame QA.
8. Deliver the final vertical MP4 and the shot plan, voice metadata, word timings, and QA report. Clearly state what was actually tested.

## Non-negotiable constraints

- Preserve the approved narration and historical claims. Ask ChatGPT before changing them.
- No paid services; project budget is zero.
- Output target: 1080x1920, 30 fps, 9:16, 30–60 seconds.
- Voice: Kokoro `am_adam`, speed `1.15`.
- Captions: bold white with a dark outline, word-synchronized, generally one or two words at a time.
- Keep corpse imagery non-graphic. Do not invent historical quotations or present dramatized dialogue as fact.
- Do not spend time on a general review or ask the user to manually paste files. Focus on production work and report concrete blockers only.
