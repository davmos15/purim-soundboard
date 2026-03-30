#!/usr/bin/env python3
"""Download real audio clips for the Purim Soundboard app.
Personal non-commercial use only."""

import subprocess
import os
import sys
import json
import base64
import re
import time

FFMPEG = r"C:\Users\NadavMoskow\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.0.1-full_build\bin\ffmpeg.exe"
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "sounds")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Each entry: (sound_id, youtube_search_query, start_seconds, duration_seconds)
# For team songs, we grab the iconic chorus part
SOUNDS = {
    # === TRANSPORT ===
    "car_horn": ("car horn honking sound effect", 0, 3),
    "truck_horn": ("truck air horn sound effect", 0, 3),
    "train_horn": ("train horn sound effect", 0, 4),
    "plane": ("airplane takeoff sound effect", 0, 5),
    "motor_rev": ("car engine revving sound effect", 0, 4),
    "motorbike": ("motorcycle engine sound effect", 0, 4),
    "bike_bell": ("bicycle bell ring sound effect", 0, 3),
    "boat_horn": ("ship foghorn sound effect", 0, 4),
    "siren": ("police siren sound effect", 0, 4),
    "helicopter": ("helicopter sound effect", 0, 4),
    "brakes": ("car tire screech brake sound effect", 0, 3),
    "la_cucaracha": ("la cucaracha car horn sound effect", 0, 5),

    # === AFL TEAM SONGS ===
    "afl_siren": ("AFL final siren sound effect", 0, 4),
    "crowd_roar": ("crowd roar cheer sound effect", 0, 4),
    "whistle": ("referee whistle blow sound effect", 0, 3),
    "carlton": ("Carlton Blues theme song We Are The Navy Blues", 0, 8),
    "collingwood": ("Collingwood theme song Good Old Collingwood Forever", 0, 8),
    "essendon": ("Essendon Bombers theme song See The Bombers Fly Up", 0, 8),
    "hawthorn": ("Hawthorn Hawks theme song We Are The Hawks", 0, 8),
    "melbourne": ("Melbourne Demons theme song Its A Grand Old Flag", 0, 8),
    "richmond": ("Richmond Tigers theme song Oh We're From Tigerland", 0, 8),
    "geelong": ("Geelong Cats theme song We Are Geelong", 0, 8),
    "sydney": ("Sydney Swans theme song Cheer Cheer The Red And The White", 0, 8),
    "brisbane": ("Brisbane Lions theme song We Are The Pride Of Brisbane Town", 0, 8),
    "westcoast": ("West Coast Eagles theme song We're The Eagles", 0, 8),
    "fremantle": ("Fremantle Dockers theme song Freo Way To Go", 0, 8),
    "gws": ("GWS Giants theme song There's A Big Big Sound", 0, 8),
    "stkilda": ("St Kilda Saints theme song Oh When The Saints", 0, 8),
    "port": ("Port Adelaide Power theme song We'll Never Stop", 0, 8),
    "north": ("North Melbourne theme song Join In The Chorus", 0, 8),
    "bulldogs": ("Western Bulldogs theme song Sons Of The West", 0, 8),
    "adelaide": ("Adelaide Crows theme song We're The Pride Of South Australia", 0, 8),
    "goldcoast": ("Gold Coast Suns theme song Stand Up And Fight", 0, 8),

    # === ANIMALS ===
    "dog_bark": ("dog barking sound effect", 0, 3),
    "cat_meow": ("cat meow sound effect", 0, 3),
    "cow_moo": ("cow mooing sound effect", 0, 3),
    "rooster": ("rooster crowing sound effect", 0, 3),
    "duck_quack": ("duck quacking sound effect", 0, 3),
    "elephant": ("elephant trumpeting sound effect", 0, 4),
    "monkey": ("monkey screaming sound effect", 0, 3),
    "lion_roar": ("lion roaring sound effect", 0, 4),
    "horse_gallop": ("horse galloping sound effect", 0, 4),
    "snake_hiss": ("snake hissing sound effect", 0, 3),
    "frog_ribbit": ("frog ribbit croaking sound effect", 0, 3),
    "pig_oink": ("pig oinking sound effect", 0, 3),

    # === ARCADE ===
    "coin": ("mario coin sound effect", 0, 2),
    "powerup": ("mario power up mushroom sound effect", 0, 2),
    "oneup": ("mario 1 up sound effect", 0, 2),
    "jump": ("mario jump sound effect", 0, 2),
    "warp_pipe": ("mario warp pipe sound effect", 0, 2),
    "laser": ("laser gun shoot sound effect retro", 0, 2),
    "explosion": ("explosion boom sound effect", 0, 3),
    "pacman": ("pac man waka waka sound effect", 0, 3),
    "pacman_death": ("pac man death sound effect", 0, 3),
    "fight": ("street fighter round 1 fight sound effect", 0, 3),
    "hadouken": ("street fighter hadouken sound effect", 0, 2),
    "tetris": ("tetris theme music", 0, 6),
    "levelup": ("level up sound effect retro game", 0, 3),
    "gameover": ("game over sound effect retro", 0, 3),
    "ring": ("sonic ring collect sound effect", 0, 2),
    "bonus": ("bonus stage sound effect retro game", 0, 3),
    "select": ("menu select sound effect retro game", 0, 2),
    "error_buzz": ("error buzzer wrong answer sound effect", 0, 2),
}


def download_and_process(sound_id, query, start, duration):
    """Download audio from YouTube search, trim and convert to MP3."""
    output_file = os.path.join(OUTPUT_DIR, f"{sound_id}.mp3")

    if os.path.exists(output_file):
        size = os.path.getsize(output_file)
        if size > 5000:  # Skip if already downloaded and > 5KB
            print(f"  [SKIP] {sound_id} already exists ({size} bytes)")
            return True

    temp_file = os.path.join(OUTPUT_DIR, f"{sound_id}_raw.%(ext)s")

    print(f"  [DL] {sound_id}: searching '{query}'...")

    # Download best audio from first YouTube search result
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
            ],
            capture_output=True, text=True, timeout=60
        )

        if result.returncode != 0:
            print(f"  [ERR] {sound_id}: yt-dlp failed: {result.stderr[:200]}")
            return False

    except subprocess.TimeoutExpired:
        print(f"  [ERR] {sound_id}: download timed out")
        return False
    except Exception as e:
        print(f"  [ERR] {sound_id}: {e}")
        return False

    # Find the downloaded file
    raw_file = os.path.join(OUTPUT_DIR, f"{sound_id}_raw.mp3")
    if not os.path.exists(raw_file):
        # Try other extensions
        for ext in ["webm", "m4a", "opus", "ogg", "wav"]:
            alt = os.path.join(OUTPUT_DIR, f"{sound_id}_raw.{ext}")
            if os.path.exists(alt):
                raw_file = alt
                break
        else:
            print(f"  [ERR] {sound_id}: no downloaded file found")
            return False

    # Trim and convert with ffmpeg
    try:
        subprocess.run(
            [
                FFMPEG,
                "-y",
                "-i", raw_file,
                "-ss", str(start),
                "-t", str(duration),
                "-ac", "1",              # mono
                "-ar", "44100",          # 44.1kHz
                "-b:a", "96k",           # 96kbps
                "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",  # normalize volume
                output_file,
            ],
            capture_output=True, text=True, timeout=30
        )
    except Exception as e:
        print(f"  [ERR] {sound_id}: ffmpeg failed: {e}")
        return False

    # Cleanup raw file
    try:
        os.remove(raw_file)
    except OSError:
        pass

    if os.path.exists(output_file):
        size = os.path.getsize(output_file)
        print(f"  [OK]  {sound_id}: {size // 1024}KB")
        return True
    else:
        print(f"  [ERR] {sound_id}: output file not created")
        return False


def build_base64_json():
    """Build the JS sound data object from downloaded MP3 files."""
    sounds = {}
    for sound_id in SOUNDS:
        mp3_path = os.path.join(OUTPUT_DIR, f"{sound_id}.mp3")
        if os.path.exists(mp3_path):
            with open(mp3_path, "rb") as f:
                b64 = base64.b64encode(f.read()).decode("ascii")
            sounds[sound_id] = f"data:audio/mp3;base64,{b64}"
        else:
            print(f"  [MISS] {sound_id}: no mp3 file")
    return sounds


def patch_html(sounds_dict):
    """Replace the const S = {...} in the HTML file with new sound data."""
    html_path = os.path.join(os.path.dirname(__file__), "purim-soundboard.html")

    with open(html_path, "r", encoding="utf-8") as f:
        content = f.read()

    # Build the new JS object
    js_obj = json.dumps(sounds_dict, separators=(",", ":"))
    new_line = f"const S = {js_obj};"

    # Replace the old const S = {...}; line
    content = re.sub(
        r'const S = \{.*?\};',
        new_line,
        content,
        count=1,
        flags=re.DOTALL
    )

    with open(html_path, "w", encoding="utf-8") as f:
        f.write(content)

    print(f"\n  HTML patched: {len(sounds_dict)} sounds, {len(content) // 1024}KB total")


def main():
    total = len(SOUNDS)
    success = 0
    failed = []

    print(f"\n=== Downloading {total} sound clips ===\n")

    for i, (sound_id, (query, start, dur)) in enumerate(SOUNDS.items(), 1):
        print(f"[{i}/{total}] {sound_id}")
        if download_and_process(sound_id, query, start, dur):
            success += 1
        else:
            failed.append(sound_id)
        # Small delay to be nice to YouTube
        time.sleep(1)

    print(f"\n=== Results: {success}/{total} succeeded ===")
    if failed:
        print(f"Failed: {', '.join(failed)}")

    print("\n=== Building base64 sound data ===")
    sounds = build_base64_json()

    print("\n=== Patching HTML ===")
    patch_html(sounds)

    # Also copy to Android assets
    import shutil
    html_src = os.path.join(os.path.dirname(__file__), "purim-soundboard.html")
    html_dst = os.path.join(os.path.dirname(__file__), "android", "app", "src", "main", "assets", "index.html")
    if os.path.exists(os.path.dirname(html_dst)):
        shutil.copy2(html_src, html_dst)
        print(f"  Copied to Android assets")

    print("\nDone!")


if __name__ == "__main__":
    main()
