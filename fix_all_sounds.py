#!/usr/bin/env python3
"""
Fix all sounds:
1. Re-download broken clips (mario_voice, boom_shaka, etc.)
2. Strip leading silence from ALL clips
3. Rebuild the app
"""

import subprocess
import os
import sys
import json
import base64
import re
import time
import shutil

FFMPEG = r"C:\Users\NadavMoskow\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.0.1-full_build\bin\ffmpeg.exe"
FFPROBE = r"C:\Users\NadavMoskow\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.0.1-full_build\bin\ffprobe.exe"
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sounds")
FIXED_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sounds_fixed")
os.makedirs(FIXED_DIR, exist_ok=True)


def detect_leading_silence(mp3_path):
    """Detect seconds of leading silence in an MP3 file."""
    try:
        result = subprocess.run(
            [FFMPEG, "-i", mp3_path, "-af", "silencedetect=noise=-30dB:d=0.05",
             "-f", "null", "NUL"],
            capture_output=True, text=True, timeout=15
        )
        # Parse silence_end from first silence block
        for line in result.stderr.split("\n"):
            if "silence_end:" in line:
                # Extract the silence_end value
                parts = line.split("silence_end:")[1].strip().split("|")
                end_time = float(parts[0].strip())
                duration = float(parts[1].split(":")[1].strip()) if len(parts) > 1 else end_time
                # Only count it as leading silence if it starts from the beginning
                if abs(end_time - duration) < 0.1:  # silence starts near 0
                    return end_time
        return 0.0
    except Exception as e:
        print(f"    Error detecting silence: {e}")
        return 0.0


def get_duration(mp3_path):
    """Get duration of an MP3 file."""
    try:
        result = subprocess.run(
            [FFPROBE, "-v", "error", "-show_entries", "format=duration",
             "-of", "csv=p=0", mp3_path],
            capture_output=True, text=True, timeout=10
        )
        return float(result.stdout.strip())
    except:
        return 0.0


def strip_silence(input_path, output_path):
    """Remove leading silence and trailing silence from audio."""
    try:
        # Use silenceremove to strip leading silence, and areverse trick for trailing
        subprocess.run(
            [FFMPEG, "-y", "-i", input_path,
             "-af", "silenceremove=start_periods=1:start_duration=0.02:start_threshold=-30dB:start_silence=0.02,areverse,silenceremove=start_periods=1:start_duration=0.02:start_threshold=-30dB:start_silence=0.02,areverse",
             "-ac", "1", "-ar", "44100", "-b:a", "96k",
             output_path],
            capture_output=True, text=True, timeout=30
        )
        return os.path.exists(output_path) and os.path.getsize(output_path) > 1000
    except Exception as e:
        print(f"    Error stripping silence: {e}")
        return False


def download_sound(sound_id, query, start, duration):
    """Download a sound from YouTube."""
    output_file = os.path.join(OUTPUT_DIR, f"{sound_id}.mp3")
    temp_file = os.path.join(OUTPUT_DIR, f"{sound_id}_raw.%(ext)s")

    # Remove old file
    if os.path.exists(output_file):
        os.remove(output_file)

    print(f"  [DL] Downloading '{query}'...")

    try:
        result = subprocess.run(
            [sys.executable, "-m", "yt_dlp",
             f"ytsearch1:{query}",
             "--extract-audio", "--audio-format", "mp3", "--audio-quality", "5",
             "-o", temp_file, "--no-playlist", "--quiet", "--no-warnings",
             "--ffmpeg-location", os.path.dirname(FFMPEG),
             "--socket-timeout", "30"],
            capture_output=True, text=True, timeout=90
        )
        if result.returncode != 0:
            print(f"  [ERR] yt-dlp failed: {result.stderr[:200]}")
            return False
    except Exception as e:
        print(f"  [ERR] {e}")
        return False

    raw_file = os.path.join(OUTPUT_DIR, f"{sound_id}_raw.mp3")
    if not os.path.exists(raw_file):
        for ext in ["webm", "m4a", "opus", "ogg", "wav"]:
            alt = os.path.join(OUTPUT_DIR, f"{sound_id}_raw.{ext}")
            if os.path.exists(alt):
                raw_file = alt
                break
        else:
            print(f"  [ERR] No downloaded file found")
            return False

    # Trim to desired segment
    try:
        subprocess.run(
            [FFMPEG, "-y", "-i", raw_file, "-ss", str(start), "-t", str(duration),
             "-ac", "1", "-ar", "44100", "-b:a", "96k",
             "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
             output_file],
            capture_output=True, timeout=30
        )
    except Exception as e:
        print(f"  [ERR] ffmpeg trim failed: {e}")

    try:
        os.remove(raw_file)
    except OSError:
        pass

    if os.path.exists(output_file) and os.path.getsize(output_file) > 1000:
        print(f"  [OK] {os.path.getsize(output_file) // 1024}KB")
        return True
    return False


def main():
    # === STEP 1: Re-download broken/bad clips ===
    print("\n=== STEP 1: Re-downloading broken clips ===\n")

    redownloads = {
        "mario_voice": ("its me mario voice clip Nintendo sound effect", 0, 4),
        "boom_shaka": ("boom shakalaka NBA jam announcer voice", 0, 4),
    }

    for sid, (query, start, dur) in redownloads.items():
        print(f"[{sid}]")
        download_sound(sid, query, start, dur)
        time.sleep(2)

    # === STEP 2: Strip leading silence from ALL clips ===
    print("\n=== STEP 2: Stripping leading silence from all clips ===\n")

    mp3_files = sorted([f for f in os.listdir(OUTPUT_DIR) if f.endswith(".mp3") and not f.endswith("_raw.mp3")])
    fixed_count = 0

    for fname in mp3_files:
        sid = fname[:-4]
        input_path = os.path.join(OUTPUT_DIR, fname)
        output_path = os.path.join(FIXED_DIR, fname)

        # Detect leading silence
        silence = detect_leading_silence(input_path)
        duration = get_duration(input_path)

        if silence > 0.1:
            print(f"  {sid}: {silence:.2f}s leading silence (total {duration:.1f}s) -> stripping...")
            if strip_silence(input_path, output_path):
                new_dur = get_duration(output_path)
                print(f"    Fixed: {new_dur:.1f}s (removed {silence:.2f}s)")
                # Replace original with fixed version
                shutil.copy2(output_path, input_path)
                fixed_count += 1
            else:
                print(f"    WARNING: Failed to strip silence")
        else:
            print(f"  {sid}: OK (silence={silence:.2f}s)")
            # Still strip trailing silence if any
            if strip_silence(input_path, output_path):
                new_dur = get_duration(output_path)
                if new_dur < duration - 0.1:
                    print(f"    Trimmed trailing silence: {duration:.1f}s -> {new_dur:.1f}s")
                    shutil.copy2(output_path, input_path)
                    fixed_count += 1

    print(f"\n  Fixed {fixed_count} clips")

    # === STEP 3: Verify mario_voice and boom_shaka are good now ===
    print("\n=== STEP 3: Verify critical clips ===\n")
    for sid in ["mario_voice", "boom_shaka"]:
        path = os.path.join(OUTPUT_DIR, f"{sid}.mp3")
        if os.path.exists(path):
            dur = get_duration(path)
            silence = detect_leading_silence(path)
            size = os.path.getsize(path) // 1024
            print(f"  {sid}: {dur:.1f}s, {size}KB, leading silence={silence:.2f}s")
        else:
            print(f"  {sid}: MISSING!")

    # Cleanup fixed dir
    shutil.rmtree(FIXED_DIR, ignore_errors=True)

    print("\nDone! Run build_app.py next to rebuild the HTML.")


if __name__ == "__main__":
    main()
