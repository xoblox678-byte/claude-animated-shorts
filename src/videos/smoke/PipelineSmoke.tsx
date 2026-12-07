import React from "react";
import { AbsoluteFill, useCurrentFrame, interpolate } from "remotion";

/** Lightweight renderer/encoder smoke test. Deliberately avoids WebGL and external assets. */
export const PipelineSmoke: React.FC = () => {
  const frame = useCurrentFrame();
  const x = interpolate(frame, [0, 60], [-180, 180], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const pulse = 1 + 0.08 * Math.sin(frame / 5);
  return (
    <AbsoluteFill style={{ background: "linear-gradient(145deg, #10243b, #315b72)", alignItems: "center", justifyContent: "center" }}>
      <div style={{ width: 260, height: 260, borderRadius: 52, background: "#f0b45b", border: "12px solid #101820", transform: `translateX(${x}px) scale(${pulse})`, display: "flex", alignItems: "center", justifyContent: "center", fontSize: 112, fontWeight: 900, color: "#101820" }}>
        OK
      </div>
      <div style={{ position: "absolute", bottom: 260, color: "white", fontFamily: "Arial, sans-serif", fontWeight: 900, fontSize: 64, textShadow: "0 5px 0 #101820" }}>RENDER TEST</div>
    </AbsoluteFill>
  );
};
