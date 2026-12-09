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


## Runtime integration foundation

See [RUNTIME_ARCHITECTURE.md](RUNTIME_ARCHITECTURE.md) for the Winlator-based architecture, component contract, GPU strategy, licensing notes and implementation milestones.

The current APK includes:
- gsmDos launcher icon
- Runtime Manager component detection screen
- ARM64 host and GPU-family guidance
- Existing EXE/MSI/BAT/CMD file library

**The Windows runtime is not yet bundled or executable.** The status screen reports missing runtime components. A compatible, license-compliant Wine/Box/rootfs package and native Android integration are still required before launching Windows applications.


## Full runtime build (Winlator-based)

The full-runtime workflow now builds from the upstream Winlator Android source at the pinned commit documented in [WINLATOR_UPSTREAM.md](WINLATOR_UPSTREAM.md). The upstream project already contains its runtime assets, including the root filesystem, Box64 package, Wine components, graphics-driver packages, audio assets and DirectX wrappers. These are packaged by the upstream Android app build rather than copied as loose files into this repository.

Run **gsmDos Full Winlator Runtime APK** in GitHub Actions. Download the `gsmDos-full-runtime-apk` artifact. The APK is named `gsmDos-runtime-debug.apk`.

The workflow applies gsmDos app-name, application-ID and launcher-icon branding. The full Winlator environment is the runtime engine; this is not yet a merge of every Winlator screen into the original lightweight gsmDos launcher. See the upstream and third-party license notes before redistributing.

The runtime APK is substantially larger than the earlier launcher prototype. First launch performs Winlator's own system-file installation, so allow time and sufficient free storage. Compatibility depends on the device GPU and the Windows application.
