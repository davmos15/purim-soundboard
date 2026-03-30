#!/usr/bin/env python3
"""Download new sounds and process user-provided files."""

import subprocess
import os
import sys
import time

FFMPEG = r"C:\Users\NadavMoskow\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.0.1-full_build\bin\ffmpeg.exe"
FFPROBE = r"C:\Users\NadavMoskow\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.0.1-full_build\bin\ffprobe.exe"
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sounds")


def get_duration(path):
    try:
        r = subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format=duration",
                            "-of", "csv=p=0", path], capture_output=True, text=True, timeout=10)
        return float(r.stdout.strip())
    except:
        return 0.0


def convert_to_mp3(input_path, output_path, start=0, duration=None):
    """Convert any audio file to normalized, silence-stripped MP3."""
    temp = output_path + ".tmp.mp3"
    cmd = [FFMPEG, "-y", "-i", input_path, "-ss", str(start)]
    if duration:
        cmd.extend(["-t", str(duration)])
    cmd.extend(["-ac", "1", "-ar", "44100", "-b:a", "96k",
                "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", temp])
    subprocess.run(cmd, capture_output=True, timeout=30)

    if os.path.exists(temp) and os.path.getsize(temp) > 1000:
        # Strip silence
        subprocess.run([FFMPEG, "-y", "-i", temp, "-af",
            "silenceremove=start_periods=1:start_duration=0.01:start_threshold=-30dB:start_silence=0.01,"
            "areverse,silenceremove=start_periods=1:start_duration=0.01:start_threshold=-30dB:start_silence=0.01,areverse",
            "-ac", "1", "-ar", "44100", "-b:a", "96k", output_path],
            capture_output=True, timeout=30)
        os.remove(temp)

    if os.path.exists(output_path) and os.path.getsize(output_path) > 1000:
        dur = get_duration(output_path)
        print(f"  [OK] {dur:.1f}s, {os.path.getsize(output_path)//1024}KB")
        return True
    print(f"  [ERR] Failed to convert")
    return False


def download_url(url, sound_id, start=0, duration=None):
    """Download from a URL using yt-dlp."""
    out = os.path.join(OUTPUT_DIR, f"{sound_id}.mp3")
    temp = os.path.join(OUTPUT_DIR, f"{sound_id}_raw.%(ext)s")
    if os.path.exists(out):
        os.remove(out)

    print(f"  Downloading from URL...")
    try:
        result = subprocess.run(
            [sys.executable, "-m", "yt_dlp", url,
             "--extract-audio", "--audio-format", "mp3", "--audio-quality", "5",
             "-o", temp, "--no-playlist", "--quiet", "--no-warnings",
             "--ffmpeg-location", os.path.dirname(FFMPEG), "--socket-timeout", "30"],
            capture_output=True, text=True, timeout=120
        )
        if result.returncode != 0:
            print(f"  [ERR] yt-dlp: {result.stderr[:300]}")
            return False
    except Exception as e:
        print(f"  [ERR] {e}")
        return False

    raw = os.path.join(OUTPUT_DIR, f"{sound_id}_raw.mp3")
    if not os.path.exists(raw):
        for ext in ["webm", "m4a", "opus", "ogg", "wav"]:
            alt = os.path.join(OUTPUT_DIR, f"{sound_id}_raw.{ext}")
            if os.path.exists(alt):
                raw = alt
                break
        else:
            print(f"  [ERR] No downloaded file")
            return False

    ok = convert_to_mp3(raw, out, start, duration)
    try:
        os.remove(raw)
    except OSError:
        pass
    return ok


def download_search(query, sound_id, start=0, duration=4):
    """Download from YouTube search."""
    out = os.path.join(OUTPUT_DIR, f"{sound_id}.mp3")
    temp = os.path.join(OUTPUT_DIR, f"{sound_id}_raw.%(ext)s")
    if os.path.exists(out):
        os.remove(out)

    print(f"  Searching: '{query}'...")
    try:
        result = subprocess.run(
            [sys.executable, "-m", "yt_dlp", f"ytsearch1:{query}",
             "--extract-audio", "--audio-format", "mp3", "--audio-quality", "5",
             "-o", temp, "--no-playlist", "--quiet", "--no-warnings",
             "--ffmpeg-location", os.path.dirname(FFMPEG), "--socket-timeout", "30"],
            capture_output=True, text=True, timeout=90
        )
        if result.returncode != 0:
            print(f"  [ERR] yt-dlp: {result.stderr[:200]}")
            return False
    except Exception as e:
        print(f"  [ERR] {e}")
        return False

    raw = os.path.join(OUTPUT_DIR, f"{sound_id}_raw.mp3")
    if not os.path.exists(raw):
        for ext in ["webm", "m4a", "opus", "ogg", "wav"]:
            alt = os.path.join(OUTPUT_DIR, f"{sound_id}_raw.{ext}")
            if os.path.exists(alt):
                raw = alt
                break
        else:
            print(f"  [ERR] No file")
            return False

    ok = convert_to_mp3(raw, out, start, duration)
    try:
        os.remove(raw)
    except OSError:
        pass
    return ok


def main():
    # === 1. Convert user-provided files ===
    print("\n=== Processing user-provided files ===\n")

    # game_over_man - user's new version
    src = os.path.join(OUTPUT_DIR, "game over man.mpeg")
    if os.path.exists(src):
        print("[game_over_man] Converting user file...")
        convert_to_mp3(src, os.path.join(OUTPUT_DIR, "game_over_man.mp3"))
        os.remove(src)

    # body_bag - new sound
    src = os.path.join(OUTPUT_DIR, "body_bag.mpeg")
    if os.path.exists(src):
        print("[body_bag] Converting user file...")
        convert_to_mp3(src, os.path.join(OUTPUT_DIR, "body_bag.mp3"))
        os.remove(src)

    # === 2. Download from specific URLs ===
    print("\n=== Downloading from specific URLs ===\n")

    # Boom Shakalaka from myinstants
    print("[boom_shaka] MyInstants URL")
    download_url("https://www.myinstants.com/en/instant/boom-shakalaka/", "boom_shaka", duration=5)
    time.sleep(2)

    # Essendon from SoundCloud
    print("[essendon] SoundCloud URL")
    download_url("https://soundcloud.com/declan-electro/afl-theme-song-essendon-bombers-football-club", "essendon", start=0, duration=10)
    time.sleep(2)

    # West Coast from YouTube
    print("[westcoast] YouTube URL")
    download_url("https://www.youtube.com/watch?v=yr5vcF66lH8", "westcoast", start=0, duration=10)
    time.sleep(2)

    # Charles Leclerc NO from myinstants
    print("[leclerc_no] MyInstants URL")
    download_url("https://www.myinstants.com/en/instant/charles-leclerc-scream-noooo-90896/", "leclerc_no", duration=5)
    time.sleep(2)

    # === 3. Download from YouTube search ===
    print("\n=== Downloading new sounds via search ===\n")

    # Sydney Swans - correct song (user gave wrong URL)
    print("[sydney] Searching for correct Sydney Swans song...")
    download_search("Sydney Swans club song cheer cheer the red and the white AFL official", "sydney", start=0, duration=10)
    time.sleep(2)

    # Crazy Frog
    print("[crazy_frog] Crazy Frog song...")
    download_search("crazy frog axel f ring ding ding", "crazy_frog", start=0, duration=8)
    time.sleep(2)

    # Booing crowd
    print("[booing] Crowd booing...")
    download_search("crowd booing sound effect", "booing", start=0, duration=4)
    time.sleep(2)

    # Gragger/Ra'ashan (Purim noisemaker)
    print("[gragger] Gragger ra'ashan noisemaker...")
    download_search("gragger purim noisemaker rattle sound", "gragger", start=0, duration=4)
    time.sleep(2)

    print("\n=== All downloads complete ===")


if __name__ == "__main__":
    main()
