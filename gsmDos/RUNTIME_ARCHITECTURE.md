# gsmDos runtime architecture

## Status: integration foundation, not a bundled runtime

The current Android APK is the gsmDos launcher and file library. It does not contain Wine, Box86/Box64, a Linux root filesystem, Mesa drivers or audio daemons. Those components are substantial native runtime distributions and cannot be created by adding Kotlin code or by downloading desktop Wine binaries.

## Reference implementation

Use Winlator as the architectural reference and evaluate its source and component versions:
- https://github.com/brunodev85/winlator
- https://github.com/ptitSeb/box64
- https://github.com/ptitSeb/box86
- https://www.winehq.org/

Winlator documents its use of Wine, Box86/Box64, Ubuntu rootfs, PRoot, Mesa (Turnip/Zink/VirGL), DXVK, VKD3D, D8VK and audio/input integration. Its source and each bundled dependency have separate license obligations. Review the exact upstream revision, submodules, notices and redistribution terms before copying or packaging anything. The upstream Winlator project is LGPL-2.1; bundled components may have different licenses.

## Target architecture

- Android host: ARM64 (arm64-v8a), no root required.
- Linux userspace: glibc rootfs isolated in app-private storage.
- Process/container layer: PRoot with controlled bind mounts for app storage, /dev, /proc and /sys where supported.
- CPU translation: Box64 for x86-64 Windows processes; Box86 for 32-bit x86 processes. A 32-bit Wine/WoW64 configuration must be validated against the selected Wine build.
- Windows compatibility: Wine, Wine prefix initialization, wineboot, wine, wine64, msiexec and cmd.
- Graphics: renderer selected by device and tested capability. Turnip is Adreno-specific and not universal. VirGL/Vortek are fallback paths with device and feature limitations. Never assume Mali support from Adreno testing.
- Audio: ALSA/PulseAudio-compatible bridge with Android audio output and latency controls.
- Input/desktop: virtual mouse, keyboard, touch mapping, external keyboard/mouse/gamepad, window manager/compositor and display scaling.
- Launch mapping: EXE -> wine; MSI -> msiexec /i; BAT/CMD -> cmd /c. These commands run only inside a validated runtime container.

## Required bundle contract for gsmDos

A future signed runtime package must provide, at minimum:
- ARM64 PRoot executable and its dependencies
- ARM64 Box64 and Box86 executables and their dependencies
- A compatible glibc rootfs
- Wine x86/x64 runtime, loader and required libraries
- Wine prefix bootstrap scripts
- A graphics stack with separately licensed driver packages
- Audio bridge, input bridge and desktop/window components
- A machine-readable manifest containing component versions, ABI, hashes and license notices

The app must verify the manifest and file hashes before enabling the Run action. Do not unpack an arbitrary ZIP and execute its contents.

## GPU policy

- Qualcomm Adreno: use a compatible Turnip build only for supported GPU/driver combinations; retain VirGL/Vortek fallback.
- MediaTek Mali: do not select Turnip. Test Vortek or VirGL on the exact device; software rendering is a slow fallback for simple applications.
- GPU detection is advisory. Runtime capability probing and a safe fallback are required.

## Execution policy

- EXE: launch with Wine inside the rootfs.
- MSI: launch with Wine's msiexec using /i.
- BAT/CMD: launch with Wine cmd /c, not Android's shell.
- COM: launch through Wine if the selected runtime supports it.
- USB/serial hardware: Windows kernel drivers cannot simply be loaded into Android. Device access requires a separate Android USB-host bridge and application-specific protocol support.

## Milestones

1. Launcher, file picker and persistent library (present).
2. Runtime status and architecture checks (present as foundation; no binaries bundled).
3. Signed runtime package format and license manifest.
4. Import/install runtime with hash verification and rollback.
5. Container creation, Wine prefix initialization and process supervisor.
6. EXE/MSI/BAT launch and log capture.
7. Audio/input/desktop integration.
8. Device matrix testing on Snapdragon/Adreno and MediaTek/Mali.

Do not mark a runtime ready until all mandatory components are present and a real Windows test application has launched successfully on-device.
