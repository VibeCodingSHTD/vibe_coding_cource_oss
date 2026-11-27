#!/usr/bin/env python3
"""Recursively compress images that exceed a size threshold.

Usage:
    python scripts/compress_images.py [--threshold KB] [--directory PATH]

Defaults: --threshold 500 --directory docs/coursewares

Strategy (quality-first):
  1. RGBA → RGB + PNG optimize   (lossless, drops useless alpha)
  2. If still over threshold → WebP lossless
  3. If still over → WebP q99, q95, … down to q80

Format changes (.png → .webp) trigger automatic markdown reference updates.

Originals are backed up to a `.origin/` folder beside the image on first
compression.  Re-running the script won't overwrite backups.
"""

import argparse
import re
import shutil
from pathlib import Path

from PIL import Image

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------

SUPPORTED_EXTS = {".png", ".jpg", ".jpeg", ".webp"}

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def file_size_kb(path: Path) -> int:
    return path.stat().st_size // 1024


def backup_origin(img_path: Path) -> None:
    """Copy image to `.origin/` sibling dir (only if no backup exists)."""
    origin_dir = img_path.parent / ".origin"
    origin_dir.mkdir(exist_ok=True)
    dest = origin_dir / img_path.name
    if dest.exists():
        return
    shutil.copy2(img_path, dest)


def update_md_refs(old_name: str, new_name: str, directory: Path) -> None:
    """Update markdown image references after a format change."""
    for md in directory.rglob("*.md"):
        text = md.read_text(encoding="utf-8")
        updated = text.replace(old_name, new_name)
        if updated != text:
            md.write_text(updated, encoding="utf-8")
            rel = md.relative_to(directory)
            print(f"    updated ref in {rel}")


# ---------------------------------------------------------------------------
# Compression strategies
# ---------------------------------------------------------------------------


def compress_png(img_path: Path, threshold_kb: int, directory: Path) -> bool:
    """Quality-first PNG compression. May convert to WebP if needed."""
    with Image.open(img_path) as im:
        rgb = im.convert("RGB")

        # Step 1: RGB + PNG optimize (lossless if alpha was the bloat)
        rgb.save(img_path, format="PNG", optimize=True, compress_level=9)
        if file_size_kb(img_path) <= threshold_kb:
            return True

        # Step 2: WebP lossless
        webp_path = img_path.with_suffix(".webp")
        rgb.save(webp_path, format="WEBP", lossless=True)
        if file_size_kb(webp_path) <= threshold_kb:
            old_name = img_path.name
            img_path.unlink()
            update_md_refs(old_name, webp_path.name, directory)
            return True

        # Step 3: WebP lossy with descending quality
        for q in range(99, 75, -3):
            rgb.save(webp_path, format="WEBP", quality=q)
            if file_size_kb(webp_path) <= threshold_kb:
                old_name = img_path.name
                img_path.unlink()
                update_md_refs(old_name, webp_path.name, directory)
                return True

    # Clean up temporary WebP if we somehow failed
    if webp_path.exists() and img_path.exists():
        webp_path.unlink()
    return False


def compress_jpeg(img_path: Path, threshold_kb: int) -> bool:
    """Compress JPEG/WEBP by lowering quality step-wise."""
    with Image.open(img_path) as im:
        rgb = im.convert("RGB")
        for quality in range(85, 40, -5):
            rgb.save(img_path, quality=quality, optimize=True)
            if file_size_kb(img_path) <= threshold_kb:
                return True
    return False


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Compress oversized images under a directory."
    )
    parser.add_argument(
        "--threshold",
        type=int,
        default=500,
        help="Max size in KB (default: 500)",
    )
    parser.add_argument(
        "--directory",
        type=str,
        default="docs/coursewares",
        help="Root directory to scan (default: docs/coursewares)",
    )
    args = parser.parse_args()

    root = Path(args.directory).resolve()
    threshold_kb = args.threshold

    if not root.is_dir():
        print(f"Error: {root} is not a directory")
        return

    # Collect candidate images (skip .origin backup dirs)
    candidates: list[Path] = []
    for p in root.rglob("*"):
        if ".origin" in p.parts:
            continue
        if p.suffix.lower() in SUPPORTED_EXTS and file_size_kb(p) > threshold_kb:
            candidates.append(p)

    if not candidates:
        print(f"All images are under {threshold_kb} KB. Nothing to do.")
        return

    print(f"Found {len(candidates)} image(s) over {threshold_kb} KB:\n")

    success = 0
    failed: list[Path] = []

    for img_path in sorted(candidates):
        original_kb = file_size_kb(img_path)
        rel = img_path.relative_to(root)
        print(f"  {rel}  ({original_kb} KB) -> ", end="", flush=True)

        # Backup original
        backup_origin(img_path)

        # Compress
        suffix = img_path.suffix.lower()
        ok = False
        if suffix == ".png":
            ok = compress_png(img_path, threshold_kb, root)
        elif suffix in (".jpg", ".jpeg", ".webp"):
            ok = compress_jpeg(img_path, threshold_kb)

        # Report result (file may have been renamed to .webp)
        result_path = img_path.with_suffix(".webp") if not img_path.exists() else img_path
        new_kb = file_size_kb(result_path)
        new_rel = result_path.relative_to(root)
        if ok:
            print(f"{new_rel}  {new_kb} KB  OK")
            success += 1
        else:
            print(f"{new_kb} KB  STILL OVER (manual tuning needed)")
            failed.append(img_path)

    # Summary
    print(f"\nDone: {success} compressed, {len(failed)} need manual attention.")


if __name__ == "__main__":
    main()
