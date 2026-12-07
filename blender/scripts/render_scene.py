import argparse
import os
import sys
import bpy

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
parser = argparse.ArgumentParser()
parser.add_argument("--output", default="production/out/blender-test.mp4")
parser.add_argument("--frames", nargs=2, type=int, default=[1, 90])
args = parser.parse_args(argv)

root = os.getcwd()
output = os.path.abspath(os.path.join(root, args.output))
os.makedirs(os.path.dirname(output), exist_ok=True)

scene = bpy.context.scene
scene.frame_start, scene.frame_end = args.frames
scene.render.resolution_x = 1080
scene.render.resolution_y = 1920
scene.render.resolution_percentage = 100
scene.render.fps = 30
scene.render.image_settings.file_format = "FFMPEG"
scene.render.ffmpeg.format = "MPEG4"
scene.render.ffmpeg.codec = "H264"
scene.render.ffmpeg.constant_rate_factor = "MEDIUM"
scene.render.filepath = output
bpy.ops.render.render(animation=True)
print("Rendered Blender video:", output)
