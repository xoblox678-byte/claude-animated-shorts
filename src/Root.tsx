import React from "react";
import { Composition } from "remotion";
import cfg from "../video.config.json";
import { BridgeShort, BRIDGE_FRAMES } from "./videos/bridge/Bridge";

// Resolution and FPS come from video.config.json (single source of truth).
export const RemotionRoot: React.FC = () => (
  <>
    <Composition
      id="BridgeShort"
      component={BridgeShort}
      durationInFrames={BRIDGE_FRAMES}
      fps={cfg.video.fps}
      width={cfg.video.width}
      height={cfg.video.height}
    />
  </>
);
