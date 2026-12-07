# Optional Blender scene renderer

This folder adds Blender scene-generation and rendering tools to the main project.

## Important architecture

- Remotion remains the verified final Shorts renderer and composition/timeline system.
- Blender is an optional 3D scene renderer. It can generate a 3D shot as a transparent/solid-background image sequence or MP4, which can later be used as footage inside Remotion.
- This does **not** silently replace the Remotion renderer, and it does not make every existing Remotion scene a Blender scene automatically.

## Requirements

- Blender 4.x or newer (tested target: Blender 5.3.0; this repository change has not yet been executed in Blender).
- A desktop/laptop capable of running Blender. Blender desktop rendering is not supported on a typical Android phone.
- Enough disk space for image sequences and renders.

## Generate the sample ship scene

From the repository root:

```bash
blender -b --python blender/scenes/create_ship_scene.py
```

This writes `production/blender/ship_scene.blend`.

## Render the sample scene

```bash
blender -b production/blender/ship_scene.blend --python blender/scripts/render_scene.py -- --output production/out/blender-ship-test.mp4 --frames 1 90
```

Or use `blender/render_ship.sh` after making it executable.

The sample is a technical starter scene, not a finished story shot. Inspect the result before using it in a Short.

## Phone workflow

You can store and download this project ZIP on Android, edit scripts, and upload assets from the phone. Rendering Blender scenes normally requires a Windows, macOS, or Linux computer. Do not expect Blender to render locally on a standard Android phone.

## Status

The GitHub Actions pipeline currently verifies the Remotion smoke render. It does not install or execute Blender. Blender integration is optional and must pass a real local render/visual review before being treated as production-verified.
