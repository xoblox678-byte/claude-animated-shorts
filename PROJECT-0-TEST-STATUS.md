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

**The procedural asset-fallback fix passed the latest real-pipeline rerun. Project 0 production QA remains open.**

The authoritative post-fix run is:

- Workflow run: [47973132538](https://github.com/xoblox678-byte/claude-animated-shorts/actions/runs/47973132538)
- Tested commit: `2b933e6b428fd51c185e01f8cf3ff675173b3048`
- Result: success; all workflow steps completed successfully.
- This is the run that tested the procedural asset-fallback fix. Do not cite run `47971413876` as verification of that fix: it tested commit `be92f9bfa4ce653354b83956c95d9b1656ff6f73`, which predates the fix commits.

The successful run's recorded checks and artifact spot-check are listed in **Latest real-pipeline rerun after the asset fix** above. The run's result is evidence for the automated checks only; it does not approve the full story or voice performance.

### Remaining work before Project 0 can be called complete

- Review the actual story across the full rendered runtime, not just the two spot-checked BridgeShort frames.
- Listen to the generated Kokoro `am_adam` audio and decide whether its delivery has enough energy. File generation alone is not voice approval.
- Complete and validate the actual 30–60 second production story. The 10-second CaptionSyncTest is a technical diagnostic, not a finished story.
- For Video 1 (Operation Mincemeat), confirm the final narration duration, verify the shot plan matches the implemented renderer, build the story visuals, and perform visual/audio QA.
- Record any failures and fixes, then rerun the relevant checks.

**Do not mark Project 0 complete** until the production story, full visual review, audio review, and required QA are actually finished. The earlier substitute video made with Flite, estimated timings, and a canvas renderer is invalid and does not count as a Project 0 test.

## Files to read before continuing

1. PROJECT-0-TEST-STATUS.md (this file)
2. README.md
3. production/CREATIVE_BRIEF.md
4. video.config.json
5. SKILL.md
6. .github/workflows/project0-real-test.yml

Any Claude account continuing this project must first check the latest main commit and the latest real-pipeline workflow result. Do not rely on a stale ZIP or another account's summary when newer repository evidence exists.
