#!/usr/bin/env python3
"""Fix problematic sounds and add new arcade voice clips."""

import subprocess
import os
import sys
import json
import base64
import re
import time

FFMPEG = r"C:\Users\NadavMoskow\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.0.1-full_build\bin\ffmpeg.exe"
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "sounds")

# Sounds to re-download (fixing bad ones) and new ones
# (sound_id, youtube_search_query, start_seconds, duration_seconds, force_redownload)
SOUNDS_TO_FIX = {
    # Fix Adelaide - need the real official club song "The Pride of South Australia"
    "adelaide": ("Adelaide Crows official club song pride of south australia AFL", 0, 8, True),

    # Fix St Kilda - need to start from "Oh when the saints" part
    "stkilda": ("St Kilda Saints club song oh when the saints go marching in AFL", 0, 8, True),

    # === NEW ARCADE VOICE SOUNDS ===
    "mario_voice": ("its a me mario sound effect", 0, 3, False),
    "boom_shaka": ("boom shakalaka NBA jam sound effect", 0, 3, False),
    "game_over_man": ("game over man aliens sound effect", 0, 3, False),
    "finish_him": ("finish him mortal kombat sound effect", 0, 3, False),
    "fatality": ("fatality mortal kombat sound effect", 0, 3, False),
    "get_over_here": ("get over here scorpion mortal kombat sound effect", 0, 3, False),
    "perfect": ("perfect street fighter sound effect", 0, 3, False),
    "you_win": ("you win flawless victory sound effect retro game", 0, 3, False),
}


def download_and_process(sound_id, query, start, duration, force=False):
    output_file = os.path.join(OUTPUT_DIR, f"{sound_id}.mp3")

    if os.path.exists(output_file) and not force:
        print(f"  [SKIP] {sound_id} already exists")
        return True

    # Remove old file if forcing
    if force and os.path.exists(output_file):
        os.remove(output_file)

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
    except subprocess.TimeoutExpired:
        print(f"  [ERR] {sound_id}: timeout")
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
            print(f"  [ERR] {sound_id}: no downloaded file found")
            return False

    try:
        subprocess.run(
            [FFMPEG, "-y", "-i", raw_file, "-ss", str(start), "-t", str(duration),
             "-ac", "1", "-ar", "44100", "-b:a", "96k",
             "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", output_file],
            capture_output=True, timeout=30
        )
    except Exception as e:
        print(f"  [ERR] {sound_id}: ffmpeg failed: {e}")
        return False

    try:
        os.remove(raw_file)
    except OSError:
        pass

    if os.path.exists(output_file) and os.path.getsize(output_file) > 1000:
        print(f"  [OK]  {sound_id}: {os.path.getsize(output_file) // 1024}KB")
        return True
    else:
        print(f"  [ERR] {sound_id}: output file not created or too small")
        return False


if __name__ == "__main__":
    success = 0
    failed = []
    for sid, (q, s, d, force) in SOUNDS_TO_FIX.items():
        if download_and_process(sid, q, s, d, force):
            success += 1
        else:
            failed.append(sid)
        time.sleep(2)

    print(f"\n=== {success}/{len(SOUNDS_TO_FIX)} succeeded ===")
    if failed:
        print(f"Failed: {', '.join(failed)}")
