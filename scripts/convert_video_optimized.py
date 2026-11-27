#!/usr/bin/env python3
import sys, os, subprocess, tempfile
from PIL import Image

from pathlib import Path

_GIFS_DIR = Path(__file__).resolve().parent / "gifs"
if str(_GIFS_DIR) not in sys.path:
    sys.path.insert(0, str(_GIFS_DIR))

from gif_env import ensure_skill_core  # noqa: E402

ensure_skill_core()
from core.gif_builder import GIFBuilder

VIDEO_PATH = 'gemma4e2b.MP4'
OUTPUT_PATH = 'docs/gifs/gemma_demo_optimized.gif'

# Optimized parameters for smaller file size
WIDTH, HEIGHT = 480, 480
FPS = 10  # Lower FPS
DURATION = 4  # Shorter duration
START_TIME = 0
NUM_COLORS = 48  # Fewer colors

def extract_frames(video_path, start_time, duration, fps, output_dir):
    total_frames = int(duration * fps)
    cmd = [
        'ffmpeg', '-y',
        '-ss', str(start_time),
        '-t', str(duration),
        '-i', video_path,
        '-vf', f'fps={fps},scale=480:480:force_original_aspect_ratio=increase,crop=480:480:(iw-480)/2:(ih-480)/2',
        '-pix_fmt', 'rgb24',
        os.path.join(output_dir, 'frame_%04d.png')
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"Error: {result.stderr}")
        return []
    return sorted([os.path.join(output_dir, f) for f in os.listdir(output_dir) if f.startswith('frame_')])

def create_gif(frames, output_path, fps, num_colors):
    builder = GIFBuilder(width=480, height=480, fps=fps)
    for frame_path in frames:
        img = Image.open(frame_path).convert('RGB')
        builder.add_frame(img)
    builder.save(output_path, num_colors=num_colors, optimize_for_emoji=False, remove_duplicates=True)
    print(f"GIF saved: {output_path}")

with tempfile.TemporaryDirectory() as temp_dir:
    frames = extract_frames(VIDEO_PATH, START_TIME, DURATION, FPS, temp_dir)
    create_gif(frames, OUTPUT_PATH, FPS, NUM_COLORS)
    size_kb = os.path.getsize(OUTPUT_PATH) / 1024
    print(f"File size: {size_kb:.1f} KB")
