# gsmDos for Android

This directory is a separate Android application project. It does not modify the existing CutKut Video Editor project at the repository root.

## Current build

The first milestone is a native Android launcher with:
- A dark gsmDos desktop-style home screen
- Android document picker for importing Windows .exe and .msi files
- A list of imported installer files
- A clearly marked runtime status

**Important:** this starter does not yet execute Windows programs. Wine, an ARM64 x86/x64 translation layer, a Linux userspace, graphics drivers and audio integration must be integrated and tested as separate runtime components. Compatibility is not universal.

## Build locally

Requires JDK 17, Android SDK and Gradle 8.9.

```bash
cd gsmDos
gradle assembleDebug
```

APK: `app/build/outputs/apk/debug/app-debug.apk`

## Build with GitHub Actions

Open the repository's Actions tab and run **gsmDos Android APK** using **Run workflow**, or push a change under `gsmDos/**`. Download the `gsmDos-debug-apk` artifact from the completed run.

## Device targets

The UI project targets Android API 26+ and is intended for ARM64 Android devices, including Snapdragon and MediaTek. Windows app execution support is not implied by the launcher build.
