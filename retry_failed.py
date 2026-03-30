#!/usr/bin/env python3
"""Retry failed sound downloads with alternative search queries."""

import subprocess
import os
import sys
import json
import base64
import re
import time

FFMPEG = r"C:\Users\NadavMoskow\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.0.1-full_build\bin\ffmpeg.exe"
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "sounds")

RETRY_SOUNDS = {
    "crowd_roar": ("stadium crowd cheering roar sfx short", 0, 4),
    "bonus": ("retro video game bonus point sound effect short", 0, 3),
    "error_buzz": ("wrong answer buzzer game show sfx", 0, 2),
}


def download_and_process(sound_id, query, start, duration):
    output_file = os.path.join(OUTPUT_DIR, f"{sound_id}.mp3")
    temp_file = os.path.join(OUTPUT_DIR, f"{sound_id}_raw.%(ext)s")

    print(f"  [DL] {sound_id}: searching '{query}'...")

    try:
        result = subprocess.run(
            [
                sys.executable, "-m", "yt_dlp",
                f"ytsearch1:{query}",
                "--extract-audio",
                "--audio-format", "mp3",
                "--audio-quality", "5",
                "-o", temp_file,
                "--no-playlist",
                "--quiet",
                "--no-warnings",
                "--ffmpeg-location", os.path.dirname(FFMPEG),
                "--socket-timeout", "30",
            ],
            capture_output=True, text=True, timeout=90
        )
        if result.returncode != 0:
            print(f"  [ERR] {sound_id}: {result.stderr[:200]}")
            return False
    except Exception as e:
        print(f"  [ERR] {sound_id}: {e}")
        return False

    raw_file = os.path.join(OUTPUT_DIR, f"{sound_id}_raw.mp3")
    if not os.path.exists(raw_file):
        for ext in ["webm", "m4a", "opus", "ogg", "wav"]:
            alt = os.path.join(OUTPUT_DIR, f"{sound_id}_raw.{ext}")
            if os.path.exists(alt):
                raw_file = alt
                break
        else:
            print(f"  [ERR] {sound_id}: no file")
            return False

    subprocess.run(
        [FFMPEG, "-y", "-i", raw_file, "-ss", str(start), "-t", str(duration),
         "-ac", "1", "-ar", "44100", "-b:a", "96k",
         "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", output_file],
        capture_output=True, timeout=30
    )

    try:
        os.remove(raw_file)
    except OSError:
        pass

    if os.path.exists(output_file):
        print(f"  [OK]  {sound_id}: {os.path.getsize(output_file) // 1024}KB")
        return True
    return False


def rebuild_html():
    """Rebuild the HTML with ALL sounds including retried ones."""
    html_path = os.path.join(os.path.dirname(__file__), "purim-soundboard.html")

    # Collect all sounds
    sounds = {}
    for f in sorted(os.listdir(OUTPUT_DIR)):
        if f.endswith(".mp3") and not f.endswith("_raw.mp3"):
            sid = f[:-4]
            with open(os.path.join(OUTPUT_DIR, f), "rb") as fh:
                b64 = base64.b64encode(fh.read()).decode("ascii")
            sounds[sid] = f"data:audio/mp3;base64,{b64}"

    with open(html_path, "r", encoding="utf-8") as f:
        content = f.read()

    js_obj = json.dumps(sounds, separators=(",", ":"))
    new_line = f"const S = {js_obj};"
    content = re.sub(r'const S = \{.*?\};', new_line, content, count=1, flags=re.DOTALL)

    with open(html_path, "w", encoding="utf-8") as f:
        f.write(content)

    print(f"\n  HTML patched: {len(sounds)} sounds, {len(content) // 1024}KB total")

    # Copy to Android assets
    import shutil
    dst = os.path.join(os.path.dirname(__file__), "android", "app", "src", "main", "assets", "index.html")
    if os.path.exists(os.path.dirname(dst)):
        shutil.copy2(html_path, dst)
        print("  Copied to Android assets")


if __name__ == "__main__":
    for sid, (q, s, d) in RETRY_SOUNDS.items():
        download_and_process(sid, q, s, d)
        time.sleep(2)

    rebuild_html()
