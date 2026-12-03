"""Scan a directory, index media, generate thumbnails."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
from typing import Optional

VIDEO_EXTS = {".mp4", ".mkv", ".webm", ".mov", ".avi", ".m4v", ".3gp", ".ts"}
PHOTO_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".heic", ".bmp"}
AUDIO_EXTS = {".mp3", ".m4a", ".opus", ".ogg", ".wav", ".aac", ".flac"}


def kind_of(path: str) -> str:
    ext = os.path.splitext(path)[1].lower()
    if ext in VIDEO_EXTS:
        return "video"
    if ext in PHOTO_EXTS:
        return "photo"
    if ext in AUDIO_EXTS:
        return "audio"
    return "other"


def file_hash(path: str, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def find_ffmpeg() -> Optional[str]:
    return shutil.which("ffmpeg")


def make_thumbnail(media_path: str, out_path: str, width: int = 320) -> bool:
    ffmpeg = find_ffmpeg()
    if not ffmpeg:
        return False
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    kind = kind_of(media_path)
    if kind == "video":
        cmd = [ffmpeg, "-y", "-i", media_path, "-ss", "1", "-frames:v", "1",
               "-vf", f"scale={width}:-1", out_path]
    elif kind == "photo":
        cmd = [ffmpeg, "-y", "-i", media_path, "-vf", f"scale={width}:-1", out_path]
    else:
        return False
    try:
        subprocess.run(cmd, capture_output=True, timeout=60, check=False)
        return os.path.exists(out_path)
    except Exception:
        return False


def scan(root: str, thumbs_dir: Optional[str] = None) -> list:
    """Return list of media entries."""
    entries = []
    for dirpath, _dirs, files in os.walk(root):
        for name in files:
            path = os.path.join(dirpath, name)
            kind = kind_of(path)
            if kind == "other":
                continue
            rel = os.path.relpath(path, root)
            try:
                size = os.path.getsize(path)
            except OSError:
                size = None
            entry = {
                "path": path,
                "rel": rel,
                "name": name,
                "kind": kind,
                "ext": os.path.splitext(name)[1].lower(),
                "size": size,
                "sha256": file_hash(path),
            }
            if thumbs_dir and kind in ("video", "photo"):
                tpath = os.path.join(thumbs_dir, entry["sha256"] + ".jpg")
                if make_thumbnail(path, tpath):
                    entry["thumbnail"] = tpath
            entries.append(entry)
    entries.sort(key=lambda e: e["rel"].lower())
    return entries


def dedup(entries: list) -> tuple:
    """Return (unique, duplicates) by sha256."""
    seen = {}
    unique = []
    dups = []
    for e in entries:
        h = e.get("sha256")
        if h and h in seen:
            dups.append(e)
        else:
            seen[h] = e
            unique.append(e)
    return unique, dups


def write_index(entries: list, out_path: str) -> None:
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(entries, f, indent=2, ensure_ascii=False)
