# Video 1 — active production handoff

**Current assignment:** Produce Video 1, “The Man Who Never Was” (Operation Mincemeat).

## Read these files first

1. `production/CREATIVE_BRIEF.md` — roles, style, technical targets, production rules.
2. `production/scripts/video01_operation_mincemeat.md` — approved narration, scene directions, facts, and sources.
3. `video.config.json` — exact voice, caption, render, and runtime settings.
4. `SKILL.md` — existing rendering workflow and project-specific constraints.
5. `src/videos/bridge/` — inspect the existing visual/rendering architecture. Also read `production/shotplans/video01_operation_mincemeat.json`, the existing Video 1 shot brief; `production/shotplans/test10.json` is only a separate 10-second bridge-template test.

## Current production state — be precise

- The approved Video 1 script is `production/scripts/video01_operation_mincemeat.md`; its narration is unchanged.
- The shot brief at `production/shotplans/video01_operation_mincemeat.json` has been reconciled to seven beats matching the script's seven scene directions. It is a creative brief, not a renderer-ready timing schema.
- Kokoro `am_adam` at speed `1.15` has generated the approved narration. The measured WAV duration is **42.375 seconds**, within the 30–60 second target. The user has approved the voice.
- Latest voice/alignment workflow: [run 47993487184](https://github.com/xoblox678-byte/claude-animated-shorts/actions/runs/47993487184), commit `d95baef4bf205336f30bb38bb3fd5dc11e7f0759`, completed successfully.
- The run used Faster-Whisper `medium`: 134 script words, 131 recognized words, 128 exact matches, 5 interpolated words, 2 extra recognized words dropped; match ratio 95.5%. Validator reported zero errors and zero warnings.
- **Do not treat zero validator errors as proof that every word boundary is acoustically correct.** The report flags five interpolated words: opening “The” (0.00–0.02s), “nineteen” (2.90–3.457s), “forty” (3.457–3.829s), “three” (3.829–4.20s), and the later “The” (22.60–23.56s). “Nazis” is boundary-adjusted (0.02–0.66s, confidence 0.25); “an” is low-confidence (0.39). The WAV and `words.json` are in the one-day artifact named `Video1-Kokoro-Narration-and-Timings`; download from the run before expiry.
- The alignment's interpolated times are estimates, not confirmed acoustic boundaries. Before final captions, use a genuine forced-alignment method or inspect the audio waveform/audio directly to refine these specific words. Do not invent or manually guess timestamps and do not silently label interpolation as exact.
- The repository has a working Remotion + Three.js bridge short and a 10-second caption-sync test composition. It does **not** yet contain a dedicated Operation Mincemeat story composition. The existing bridge scene is a technical/visual template, not Video 1.
- No Operation Mincemeat MP4 has been rendered. The next production work is to implement a dedicated story composition with seven visual beats, actual narration, word-synchronized captions, and original scene assets, then render and inspect a preview before final output.

## Your task

1. Inspect the repo and identify the simplest reliable production path that preserves the approved style and narration.
2. Generate the actual Kokoro narration using `am_adam` at speed `1.15`; measure its real duration. If it falls outside 30–60 seconds, report the measured duration and ask ChatGPT to revise the script rather than silently rewriting it.
3. Use the existing approved 42.375-second Kokoro WAV and its Faster-Whisper medium timings. Refine the five interpolated timestamps and low-confidence boundaries with a genuine audio-based alignment/inspection method; do not regenerate or change the approved narration without permission.
4. Inspect the existing `production/shotplans/video01_operation_mincemeat.json` and the actual renderer. Adapt or extend the existing shot brief only as needed, using a schema the renderer genuinely supports; do not overwrite it blindly or copy the bridge-only `test10.json` schema.
5. Build the seven visual beats in the approved script, reconciling them with the six higher-level groupings in the existing JSON shot brief, using expressive outlined 2D characters inside detailed cinematic 3D environments. Prioritize a compelling opening frame, readable props, dynamic camera movement, synchronized captions, and the final identity reveal.
6. Render a short preview first. Inspect representative frames across all seven beats and listen to the audio/caption sync. Fix defects before the final render.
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
