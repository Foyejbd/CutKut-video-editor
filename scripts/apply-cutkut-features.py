#!/usr/bin/env python3
from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1]
app=root/"android-native/app"
projects=app/"src/main/java/app/concat/editor/ui/projects/ProjectsScreen.kt"
editor=app/"src/main/java/app/concat/editor/ui/editor/EditorScreen.kt"
gradle=app/"build.gradle.kts"
for p in (projects,editor,gradle):
    if not p.exists(): sys.exit(f"Missing {p}")
s=projects.read_text()
s=s.replace("    onSettings: () -> Unit = {},\n    model: ProjectsViewModel = viewModel(),","    onSettings: () -> Unit = {},\n    onDownloader: () -> Unit = {},\n    model: ProjectsViewModel = viewModel(),",1)
anchor='''        item(span = { GridItemSpan(maxLineSpan) }) {
            Row(horizontalArrangement = Arrangement.spacedBy(Spacing.sm)) {
                QuickAction(ConcatIcons.Rows, stringResource(R.string.mediaPane_autoCaptions), Modifier.weight(1f)) { creating = "captions" }
                QuickAction(ConcatIcons.Waveform, stringResource(R.string.speech_textToSpeech), Modifier.weight(1f)) { creating = "speech" }
                QuickAction(ConcatIcons.Slot, stringResource(R.string.mediaPane_templates), Modifier.weight(1f)) { templates = true }
            }
        }
'''
if "Video Clipping" not in s:
    if anchor not in s: sys.exit("Quick action anchor not found")
    s=s.replace(anchor,anchor+'''        item(span = { GridItemSpan(maxLineSpan) }) {
            Row(horizontalArrangement = Arrangement.spacedBy(Spacing.sm)) {
                QuickAction(ConcatIcons.Rows, "Video Clipping", Modifier.weight(1f)) { creating = "clip" }
                QuickAction(ConcatIcons.Waveform, "Video Downloader", Modifier.weight(1f)) { onDownloader() }
            }
        }
''',1)
projects.write_text(s)
s=editor.read_text()
anchor='''    val pickForCaptions = rememberLauncherForActivityResult(ActivityResultContracts.PickVisualMedia()) { uri ->
        if (uri != null) model.import(listOf(uri), audio = false)
        panel = Panel.Captions
    }
'''
if "pickForClipping" not in s:
    if anchor not in s: sys.exit("Caption picker anchor not found")
    s=s.replace(anchor,anchor+'''    val pickForClipping = rememberLauncherForActivityResult(ActivityResultContracts.PickVisualMedia()) { uri ->
        if (uri != null) model.import(listOf(uri), audio = false)
    }
    var askedForClip by remember { mutableStateOf(startTool != "clip") }
    LaunchedEffect(view != null) {
        if (askedForClip || view == null) return@LaunchedEffect
        askedForClip = true
        if (view.clips.isEmpty()) pickForClipping.launch(PickVisualMediaRequest(ActivityResultContracts.PickVisualMedia.VideoOnly))
    }
''',1)
editor.write_text(s)
g=gradle.read_text()
if "dev.ffmpegkit-maintained:yt-dlp-android:2.0.2" not in g:
    anchor='    implementation("net.java.dev.jna:jna:5.15.0@aar")\n'
    if anchor not in g: sys.exit("Gradle dependency anchor not found")
    g=g.replace(anchor,anchor+'    implementation("dev.ffmpegkit-maintained:yt-dlp-android:2.0.2")\n',1)
gradle.write_text(g)
print("CutKut clipping and downloader dependency patch applied.")
