# Project 0 Test — shared status and handoff

## Purpose

This is the shared handoff for **all seven Claude accounts**. Any available account must be able to continue from the same repository state without restarting work or inventing a substitute pipeline.

## Important distinction

- **Project 0 Test** is the diagnostic package and repeatable test process.
- **Project 0** is the final production-ready package. It must not be declared complete until the required tests and production checks pass.

The ZIP created by **Package Project 0 Test** is only a source-code package. A successful ZIP build is not proof that the animation pipeline works.

## Authoritative real-pipeline test

Run the manual GitHub Actions workflow:

.github/workflows/project0-real-test.yml

It is named **Project 0 Test — Real Pipeline**. On GitHub:

1. Open the repository's **Actions** tab.
2. Select **Project 0 Test — Real Pipeline**.
3. Tap **Run workflow** on the main branch.
4. Wait for the run to finish. A green run means only the checks listed below passed.
5. Download the **Project-0-Real-Pipeline-Test** artifact before its one-day expiry.

The workflow uses the standard ubuntu-latest GitHub-hosted runner and installs dependencies from the repository's lockfiles/requirements. It is manually triggered only. It does not require a paid service, payment card, API key, or private voice recording.

## What the real-pipeline workflow checks

- Node.js 24 from .nvmrc and locked npm installation with npm ci.
- TypeScript compilation and registered Remotion compositions.
- Python syntax and regression tests for voice generation, alignment, and word validation.
- Actual Kokoro synthesis using am_adam at speed 1.15 (not Flite or another fallback voice).
- Actual Faster-Whisper small word alignment from the generated WAV.
- Script-to-word matching and timing validation.
- A real Remotion + Three.js diagnostic render, including a check that a rendered frame is not blank/uniform.
- A real Remotion caption test using the generated Kokoro WAV and Faster-Whisper timings, with H.264, 1080x1920, 30 fps, and an audio-stream check.

## What it does NOT prove

Even a green run does not approve every story scene, prove the full BridgeShort story is visually correct, judge whether Adam's delivery sounds energetic enough, or certify a finished 30–60 second story. A person must still inspect the rendered preview and listen to the audio. The diagnostic composition is not a substitute for the actual story renderer.

## Non-negotiable production rules

- Use the repository's real Remotion + Three.js pipeline.
- Use Kokoro am_adam at 1.15 and Faster-Whisper. Never substitute Flite, browser speech, estimated word timing, or a separate canvas renderer and call it a Project 0 test.
- Keep the narration as one continuous take.
- Preserve the approved script unless the user authorizes a change.
- Keep all services free (₱0). Do not add paid APIs, hosted services, or payment requirements.
- Keep GitHub Actions manually triggered only and use standard ubuntu-latest runners.
- Do not commit private user voice recordings or secrets.
- Do not claim a check passed unless its actual log and output artifact show that it passed.
- If any step fails, report the exact failing step and error, fix the cause, and rerun the real-pipeline workflow. Do not work around a failure by creating a substitute video.

## Evidence already available

A previous manual Phase 4 workflow run (run 47953787232, commit 0b039cb) completed successfully. Its logs confirm that the real Kokoro generation, Faster-Whisper alignment, Remotion caption render, and MP4 metadata check all completed; the render was 10.01 seconds at 1080x1920 and 30 fps. This is valid evidence for that earlier caption/audio path, but it did not check the Three.js diagnostic or representative BridgeShort story frames.

A previous Phase 1 visual-check run (run 47952836586, commit 8c058db) also completed successfully. Its logs show a non-uniform Three.js diagnostic frame and non-blank BridgeShort stills at frames 0 and 1000 (129,805 and 47,387 distinct colours respectively). That run also completed npm installation, TypeScript checking, and Remotion composition listing. The current Phase 1 workflow has since been expanded to inspect 16 BridgeShort frames, but that expanded version has not yet been run.

## Latest real-pipeline rerun after the asset fix

- Workflow run: 47973132538
- URL: https://github.com/xoblox678-byte/claude-animated-shorts/actions/runs/47973132538
- Tested commit: `2b933e6b428fd51c185e01f8cf3ff675173b3048`
- Result: success; all workflow steps completed successfully.
- Kokoro `am_adam` at 1.15 produced a 7.70-second WAV.
- Faster-Whisper timing validation: 0 errors, 0 warnings.
- Three.js diagnostic frame: 4,808 distinct colours.
- BridgeShort frames 0 and 1000: 130,146 and 48,277 distinct colours.
- CaptionSyncTest: 10.01-second H.264, 1080x1920, 30 fps, with audio.
- No Kenney GLB 404 warnings appeared in the BridgeShort render section.
- Artifact `Project-0-Real-Pipeline-Test`: 1,651,458 bytes; expires 2026-12-09T02:48:24Z.

Visual spot-check performed on the downloaded artifact after this run: BridgeShort frame 0 shows the bridge, crowd, and town rendered with the intended stylized 3D scene; frame 1000 shows a close-up bridge-chain/anchor shot. The caption-sync sample frame shows large white text with a black outline, but the test composition is a black background and is only a caption/audio synchronization diagnostic, not a story scene. These two story stills are only spot checks, not a full review of all 67.5 seconds. The Kokoro WAV has been generated and validated as a file, but its perceived energy/voice quality has not been listened to and approved in this review.

## Current status

**PROCEDURAL ASSET-FALLBACK FIX PASSED THE REAL-PIPELINE RERUN; production visual QA still open.** The new Project 0 Test — Real Pipeline workflow completed successfully on 2026-12-08.

- Workflow run: 47971413876
- Tested commit: be92f9bfa4ce653354b83956c95d9b1656ff6f73
- All 16 workflow steps completed successfully.
- Node.js 24 and Python 3.12 setup, npm ci, pinned Python dependencies, TypeScript, Remotion composition listing, and Python self-tests passed.
- Actual Kokoro generated a 7.70-second mono 24 kHz WAV using voice am_adam at speed 1.15.
- Faster-Whisper generated 20 word timings; validation reported 0 errors and 0 warnings. Last word ended at 6.84 seconds in 7.70 seconds of audio.
- Remotion rendered the ThreeCanvasSmoke composition; the extracted frame had 4,808 distinct colours.
- BridgeShort rendered frames 0 and 1000 at 540x960; they had 129,805 and 47,387 distinct colours.
- CaptionSyncTest rendered a 10.01-second H.264 video at 1080x1920, 30 fps, with an audio stream.
- Artifact Project-0-Real-Pipeline-Test was uploaded successfully (1,650,317 bytes; expires 2026-12-09T02:36:20Z).

**Asset-gap fix verified by rerun:** the BridgeShort scene previously attempted to fetch Kenney GLB files that are not included in this public fork. It now uses deterministic local procedural stand-ins for market props (cart, stalls, bench, lantern, windmill, canoe), while vegetation and banners remain procedural. `loadKit()` no longer makes missing GLB requests. This removes the missing-file dependency without adding third-party binaries or paid services. The fix is in commits `3263b044b415666b2cc06e68941f680d6f3506fd` and `ebaa0fece42e412105615d2264c5af62f0206a0a`. The new real-pipeline run passed and the BridgeShort frames rendered without the earlier Kenney 404 warnings.

This automated test checks that representative renders are non-blank; it does not judge composition, character acting, shot continuity, captions visually, or voice energy. A person must inspect the actual artifact frames/video and listen to the WAV. The prior substitute video outside the repository pipeline remains invalid as a Project 0 test.

## Files to read before continuing

1. PROJECT-0-TEST-STATUS.md (this file)
2. README.md
3. production/CREATIVE_BRIEF.md
4. video.config.json
5. SKILL.md
6. .github/workflows/project0-real-test.yml

Any Claude account continuing this project must first check the latest main commit and the latest real-pipeline workflow result. Do not rely on a stale ZIP or another account's summary when newer repository evidence exists.
