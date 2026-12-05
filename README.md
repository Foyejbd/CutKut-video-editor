# CutCut Video Editor V3

A web-first editing MVP built with HTML, CSS, JavaScript and Vite. It can run in browsers, Android through Capacitor, and Windows through Electron.

## V3 features
- Import video, image and audio assets
- Sequential multi-clip video/image timeline
- Drag-and-drop clip reordering
- Per-clip trim in/out points
- Split selected video clips at playhead
- Remove clips
- Text overlay and visual filters
- Undo / redo (buttons and Ctrl+Z / Ctrl+Y)
- Save project edit decisions to JSON
- Open project JSON and relink original media by selecting the source files
- Sequential WebM export using browser MediaRecorder

## Known limitations
This is still an MVP, not a full CapCut replacement. Audio assets can be imported but a dedicated audio timeline/mixer is not implemented. There are no transitions, keyframes, captions, speed ramps, or MP4/H.264 export yet. Export is WebM and depends on browser MediaRecorder support. Large/4K exports can exceed mobile device memory.

Project files store filenames and edit decisions, not the media bytes. When opening a project, select all original media files used by that project. Use the same filenames so the editor can reconnect them.

## Requirements
- Node.js 20.19+ or 22.12+
- npm
- Android: Android Studio, Android SDK, JDK 17
- Windows packaging: Windows machine recommended

## Run web
```bash
npm install
npm run start
```
Open the local URL printed by Vite, normally `http://localhost:5173`.

## Build web
```bash
npm run build
```
Upload the generated `dist/` folder to static hosting.

## Build Android APK
```bash
npm install
npm run build
npx cap sync android
npx cap open android
```
If this is the first Android build, run `npx cap add android` before `npx cap sync android`. In Android Studio wait for Gradle sync, then choose **Build > Build Bundle(s) / APK(s) > Build APK(s)**. APK output is usually `android/app/build/outputs/apk/debug/app-debug.apk`.

After web code changes:
```bash
npm run build
npx cap sync android
```

## Run / package Windows
```bash
npm install
npm run desktop:dev
npm run desktop:dist
```
The Windows installer and portable build are written to `release/`.

## GitHub
```bash
git init
git add .
git commit -m "CutCut Video Editor V3"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/cutcut-video-editor.git
git push -u origin main
```
