#!/usr/bin/env python3
"""
Convert video to Slack-optimized GIF.
Extracts a segment and converts to 480x480 GIF.
"""

import sys
import os
import subprocess
import tempfile
from PIL import Image

# Import slack-gif-creator utilities
from pathlib import Path

_GIFS_DIR = Path(__file__).resolve().parent / "gifs"
if str(_GIFS_DIR) not in sys.path:
    sys.path.insert(0, str(_GIFS_DIR))

from gif_env import ensure_skill_core  # noqa: E402

ensure_skill_core()
from core.gif_builder import GIFBuilder
from core.easing import interpolate

# Configuration
VIDEO_PATH = 'gemma4e2b.MP4'
OUTPUT_PATH = 'docs/gifs/gemma_demo.gif'

# GIF parameters
WIDTH, HEIGHT = 480, 480  # Slack message GIF size
FPS = 15
DURATION = 6  # seconds to extract
START_TIME = 0  # start from beginning
NUM_COLORS = 64

def extract_frames(video_path, start_time, duration, fps, output_dir):
    """Extract frames from video using ffmpeg."""
    # Calculate total frames
    total_frames = int(duration * fps)
    
    # ffmpeg command to extract frames
    # Scale to 480x480, cropping to center square (since video is vertical)
    cmd = [
        'ffmpeg',
        '-y',  # Overwrite output
        '-ss', str(start_time),
        '-t', str(duration),
        '-i', video_path,
        '-vf', f'fps={fps},scale=480:480:force_original_aspect_ratio=increase,crop=480:480:(iw-480)/2:(ih-480)/2',
        '-pix_fmt', 'rgb24',
        os.path.join(output_dir, 'frame_%04d.png')
    ]
    
    print(f"Extracting frames: {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"Error: {result.stderr}")
        return []
    
    # Get list of extracted frames
    frames = sorted([
        os.path.join(output_dir, f) 
        for f in os.listdir(output_dir) 
        if f.startswith('frame_') and f.endswith('.png')
    ])
    
    print(f"Extracted {len(frames)} frames")
    return frames

def create_gif(frames, output_path, fps, num_colors):
    """Create GIF from frames using GIFBuilder."""
    builder = GIFBuilder(width=480, height=480, fps=fps)
    
    for frame_path in frames:
        img = Image.open(frame_path)
        # Convert to RGB if necessary
        if img.mode != 'RGB':
            img = img.convert('RGB')
        builder.add_frame(img)
    
    # Save with optimization
    builder.save(
        output_path,
        num_colors=num_colors,
        optimize_for_emoji=False,  # This is a message GIF
        remove_duplicates=True
    )
    
    print(f"GIF saved to: {output_path}")

def main():
    # Create temp directory for frames
    with tempfile.TemporaryDirectory() as temp_dir:
        print(f"Extracting {DURATION}s from {VIDEO_PATH} starting at {START_TIME}s...")
        
        # Extract frames
        frames = extract_frames(
            VIDEO_PATH, 
            START_TIME, 
            DURATION, 
            FPS, 
            temp_dir
        )
        
        if not frames:
            print("Failed to extract frames")
            return 1
        
        # Create GIF
        print(f"Creating GIF with {len(frames)} frames at {FPS}fps...")
        create_gif(frames, OUTPUT_PATH, FPS, NUM_COLORS)
        
        # Check file size
        size_kb = os.path.getsize(OUTPUT_PATH) / 1024
        print(f"Output file size: {size_kb:.1f} KB")
        
        return 0

if __name__ == '__main__':
    sys.exit(main())
