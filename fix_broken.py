#!/usr/bin/env python3
"""Re-download clips that were broken (all silence, too short, or wrong content)."""

import subprocess
import os
import sys
import time

FFMPEG = r"C:\Users\NadavMoskow\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.0.1-full_build\bin\ffmpeg.exe"
FFPROBE = r"C:\Users\NadavMoskow\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.0.1-full_build\bin\ffprobe.exe"
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sounds")

# Re-download with better queries and longer durations to capture the actual content
REDOWNLOADS = {
    # Completely broken (all silence)
    "boom_shaka": ("boomshakalaka NBA jam commentary", 0, 5),
    "brakes": ("car brake screech tyre skid sound effect", 0, 4),
    "jump": ("super mario bros jump boing sound effect short", 0, 3),
    "levelup": ("RPG level up fanfare sound effect ding", 0, 4),
    "bonus": ("bonus points collected sound effect game ding", 0, 4),

    # Too short after trim - the YouTube clip had the content later
    "north": ("North Melbourne Kangaroos club song join in the chorus", 0, 10),
    "essendon": ("Essendon Bombers club song see the bombers fly up", 0, 10),
    "stkilda": ("St Kilda Saints oh when the saints go marching in AFL club song", 0, 10),
    "sydney": ("Sydney Swans cheer cheer the red and the white club song", 0, 10),

    # Re-download mario with a clearer full phrase
    "mario_voice": ("its a me mario N64 voice clip", 0, 5),

    # Perfect was only 0.4s
    "perfect": ("street fighter perfect announcer voice", 0, 4),
}


def download_and_process(sound_id, query, start, duration):
    output_file = os.path.join(OUTPUT_DIR, f"{sound_id}.mp3")
    temp_file = os.path.join(OUTPUT_DIR, f"{sound_id}_raw.%(ext)s")

    if os.path.exists(output_file):
        os.remove(output_file)

    print(f"  Searching: '{query}'...")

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
            print(f"  [ERR] yt-dlp: {result.stderr[:200]}")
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
            print(f"  [ERR] No file found")
            return False

    # Step 1: Trim to desired segment with normalization
    trimmed = os.path.join(OUTPUT_DIR, f"{sound_id}_trimmed.mp3")
    subprocess.run(
        [FFMPEG, "-y", "-i", raw_file, "-ss", str(start), "-t", str(duration),
         "-ac", "1", "-ar", "44100", "-b:a", "96k",
         "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
         trimmed],
        capture_output=True, timeout=30
    )

    # Step 2: Strip leading and trailing silence
    if os.path.exists(trimmed):
        subprocess.run(
            [FFMPEG, "-y", "-i", trimmed,
             "-af", "silenceremove=start_periods=1:start_duration=0.02:start_threshold=-30dB:start_silence=0.02,areverse,silenceremove=start_periods=1:start_duration=0.02:start_threshold=-30dB:start_silence=0.02,areverse",
             "-ac", "1", "-ar", "44100", "-b:a", "96k",
             output_file],
            capture_output=True, timeout=30
        )
        os.remove(trimmed)

    # Cleanup
    try:
        os.remove(raw_file)
    except OSError:
        pass

    if os.path.exists(output_file) and os.path.getsize(output_file) > 2000:
        # Verify duration
        try:
            r = subprocess.run(
                [FFPROBE, "-v", "error", "-show_entries", "format=duration",
                 "-of", "csv=p=0", output_file],
                capture_output=True, text=True, timeout=10
            )
            dur = float(r.stdout.strip())
            print(f"  [OK] {sound_id}: {dur:.1f}s, {os.path.getsize(output_file) // 1024}KB")
            return dur > 0.3  # At least 0.3s of actual content
        except:
            pass
        return True
    else:
        print(f"  [ERR] {sound_id}: output missing or too small")
        return False


if __name__ == "__main__":
    failed = []
    for sid, (query, start, dur) in REDOWNLOADS.items():
        print(f"\n[{sid}]")
        if not download_and_process(sid, query, start, dur):
            failed.append(sid)
        time.sleep(2)

    print(f"\n=== Results ===")
    if failed:
        print(f"Still failed: {', '.join(failed)}")
    else:
        print("All fixed!")
