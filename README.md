# Purim Soundboard

An Android soundboard app for Purim celebrations. Features 76 sound effects and a Megillah reading mode with timed sound cues.

## Features

- 76 sound effects including crowd sounds, animal noises, instruments, and more
- Megillah reading mode with pre-timed sound triggers
- Standalone Android APK

## Building

### Generate the HTML soundboard

```bash
python build_app.py
```

### Build the Android APK

The Android project is in the `android/` directory. Open in Android Studio or build via Gradle:

```bash
cd android
./gradlew assembleDebug
```

The APK will be at `android/app/build/outputs/apk/debug/Purim Soundboard.apk`.

## Download

Pre-built APK is available in [Releases](../../releases).
