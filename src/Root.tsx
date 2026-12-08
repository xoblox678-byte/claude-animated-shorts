import React from "react";
import { Composition } from "remotion";
import cfg from "../video.config.json";
import { BridgeShort, BRIDGE_FRAMES } from "./videos/bridge/Bridge";
import { CaptionSyncTest } from "./videos/caption-test/CaptionSyncTest";
import { PipelineSmoke } from "./videos/smoke/PipelineSmoke";
import { ThreeCanvasSmoke } from "./videos/smoke/ThreeCanvasSmoke";

// Resolution and FPS come from video.config.json (single source of truth).
export const RemotionRoot: React.FC = () => (
  <>
    <Composition
      id="PipelineSmoke"
      component={PipelineSmoke}
      durationInFrames={cfg.video.fps * 2}
      fps={cfg.video.fps}
      width={cfg.video.width}
      height={cfg.video.height}
    />
    <Composition
      id="ThreeCanvasSmoke"
      component={ThreeCanvasSmoke}
      durationInFrames={cfg.video.fps * 2}
      fps={cfg.video.fps}
      width={cfg.video.width}
      height={cfg.video.height}
    />
    <Composition
      id="BridgeShort"
      component={BridgeShort}
      durationInFrames={BRIDGE_FRAMES}
      fps={cfg.video.fps}
      width={cfg.video.width}
      height={cfg.video.height}
    />
    <Composition
      id="CaptionSyncTest"
      component={CaptionSyncTest}
      durationInFrames={cfg.video.fps * cfg.video.testSeconds}
      fps={cfg.video.fps}
      width={cfg.video.width}
      height={cfg.video.height}
    />
  </>
);
