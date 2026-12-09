# gsmDos third-party notices: Winlator runtime

gsmDos runtime build is based on the public Android source repository:

- Project: https://github.com/brunodev85/winlator-app
- Upstream source commit: f8a211ce7fd776de9a2642b45d166016876eaa86
- Upstream app project license: GNU Lesser General Public License v2.1 (LGPL-2.1)
- Main Winlator project: https://github.com/brunodev85/winlator

The build workflow checks out that exact upstream commit, changes the Android application ID to `com.gsmdos`, changes the visible app label to `gsmDos`, and replaces the launcher foreground drawable with the gsmDos icon. The upstream runtime assets are packaged by the upstream Android Gradle project.

Upstream README credits the following third-party projects/components:
- GLIBC patches: https://github.com/termux-pacman/glibc-packages
- Wine: https://www.winehq.org/
- Box86/Box64: https://github.com/ptitSeb
- Mesa (Turnip/Zink/VirGL): https://www.mesa3d.org/
- DXVK: https://github.com/doitsujin/dxvk
- VKD3D: https://gitlab.winehq.org/wine/vkd3d
- CNC DDraw: https://github.com/FunkyFr3sh/cnc-ddraw

These components may have separate licenses and notices. Review the upstream source tree and each component's license before redistribution, especially if publishing a modified APK or distributing it commercially. The upstream Winlator source and license must remain available to recipients as required by applicable licenses. This file is an attribution summary, not legal advice.

## Important runtime limits

This is a Winlator-based ARM64 Android build. It targets compatible x86/x86-64 Windows user applications through Wine and CPU translation. It does not guarantee every Windows program works. Windows kernel-mode drivers and arbitrary Windows USB drivers do not become usable on Android merely by installing Wine.
