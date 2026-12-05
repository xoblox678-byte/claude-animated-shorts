# Cloud checks (free, manual, controlled from Android)

Rules: see `NOTES.md` (PHP 0, public repo, `ubuntu-latest` only, no secrets).

## Run the Phase 1 check from Android
1. Open the repo in the GitHub mobile app (or github.com in Chrome, "Desktop site" if needed).
2. Actions > "Phase 1 check" > Run workflow > pick the branch > Run.
3. When it finishes, open the run and download the `stills` artifact (kept 1 day), then delete the run.

## Run locally (Node 24, see `.nvmrc`)
    npm ci
    npm run typecheck
    npm run compositions
    npx remotion still src/index.ts BridgeShort out/still-0.png --frame=0 --scale=0.5

All render settings (size, fps, codec, GL, concurrency) come from `video.config.json`.
3D props (`public/bridge/kenney/*.glb`) are not in the repo; the code skips missing models.
