import React from "react";
import * as THREE from "three";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";

/**
 * Minimal WebGL/R3F diagnostic. Deliberately avoids the Bridge world, GLTF assets,
 * custom shaders, shadows and post-processing so a blank frame isolates the
 * Remotion + ThreeCanvas renderer rather than story-scene code.
 */
const DiagnosticScene: React.FC = () => {
  const frame = useCurrentFrame();
  const rotation = frame * 0.025;

  return (
    <>
      <mesh position={[0, 0, 0]} rotation={[rotation * 0.7, rotation, 0]}>
        <boxGeometry args={[2, 2, 2]} />
        <meshBasicMaterial color="#ff4d6d" />
      </mesh>
      <mesh position={[0, -2, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <planeGeometry args={[8, 8]} />
        <meshBasicMaterial color="#42a5f5" side={THREE.DoubleSide} />
      </mesh>
    </>
  );
};

export const ThreeCanvasSmoke: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "#101827" }}>
    <ThreeCanvas
      width={1080}
      height={1920}
      camera={{ position: [4, 3, 7], fov: 45, near: 0.1, far: 100 }}
      gl={{ antialias: false, alpha: false, powerPreference: "high-performance" }}
    >
      <DiagnosticScene />
    </ThreeCanvas>
  </AbsoluteFill>
);
