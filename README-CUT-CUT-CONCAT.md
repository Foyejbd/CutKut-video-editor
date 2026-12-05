# CutCut Android: Concat engine migration starter

This is a migration starter for the selected direction: use the upstream Concat native editing engine and prioritize Android ARM64.

## What this package does

- Adds a GitHub Actions workflow that checks out `jub0t/Concat` as the native engine source.
- Uses Concat's documented Android ARM64 build path: pinned Rust toolchain, Android NDK environment, FFmpeg mobile build, Android native libraries, `cargo-apk`, and `concat-android`.
- Uploads the resulting APK as the artifact `CutCut-Android-Engine-Preview`.

## Important status and branding note

This is an **engine integration proof of build**, not yet a fully rebranded CutCut application. The generated APK will still carry Concat's current application identity and UI until we complete the branding and app-shell integration work. The APK artifact is renamed for easy identification only; its internal app name is not changed by this workflow.

This workflow builds the current upstream `main` branch. For a reproducible production build, pin `ref:` to a reviewed Concat commit or release tag before distributing.

## Licensing

Concat is licensed under AGPL-3.0-or-later, with a separate commercial licensing option described by its maintainers. A distributed modified build or a service offering modified Concat over a network has source-disclosure obligations under AGPL. The Concat name and logo are not granted for use by the source licence. Review the upstream `LICENSE`, `LICENSING.md`, `TRADEMARK.md`, and third-party notices before publishing or renaming a distributed build. Do not represent this preview as a closed-source CutCut product.

Upstream:
- https://github.com/jub0t/Concat
- https://github.com/jub0t/Concat/blob/main/src/README.md
- https://github.com/jub0t/Concat/blob/main/LICENSING.md

## Install in the existing Termux repository

Extract this ZIP, then copy the `.github` folder into your existing repository. From Termux:

```bash
cd ~/cutcut-video-editor
mkdir -p .github/workflows
# Copy cutcut-android.yml from the extracted package into:
# ~/cutcut-video-editor/.github/workflows/cutcut-android.yml

git add .github/workflows/cutcut-android.yml
git commit -m "Add Concat native Android engine build"
git push
```

Or upload the workflow using GitHub's web editor at:
`https://github.com/Foyejbd/cutcut-video-editor`

## Run and download

1. Open the repository's Actions tab.
2. Select **CutCut Android Engine Build**.
3. Choose **Run workflow** if it did not start on push.
4. Wait for **Android ARM64 APK** to finish.
5. Open the completed run's Summary page and download the artifact **CutCut-Android-Engine-Preview**.
6. Extract the ZIP. It contains `CutCut-Android-Engine-Preview.apk` and `SHA256SUMS.txt`.

## Implementation roadmap

### Phase 1: Native engine build
- Build Concat for Android ARM64 in GitHub Actions.
- Verify APK installation and startup on a physical ARM64 Android phone.
- Capture logs and identify device-specific issues.

### Phase 2: CutCut identity and UI
- Review the upstream app's Android package ID, app label, icons, splash screen, and theme resources.
- Apply a distinct CutCut identity without using Concat's trademark assets.
- Design the mobile home screen and editing workspace around the supplied CapCut-style reference.

### Phase 3: Editing workflows
- Validate media import, timeline operations, preview playback, trim/split, text, effects, audio, and export on-device.
- Prioritize stable core editing before adding AI features.

### Phase 4: Distribution
- Pin the upstream engine to a reviewed commit.
- Prepare a persistent signing key and secure GitHub Actions secrets.
- Publish a signed release APK and provide the corresponding complete source and licence notices.
