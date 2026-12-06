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

# Add the downloader screen and route from the home screen.
downloader = app / "src/main/java/app/concat/editor/ui/downloader/DownloaderScreen.kt"
downloader.parent.mkdir(parents=True, exist_ok=True)
downloader.write_text(r'''package app.concat.editor.ui.downloader

import android.os.Environment
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import dev.ffmpegkit_maintained.ytdlp.DownloadProgressCallback
import dev.ffmpegkit_maintained.ytdlp.YtDlp
import dev.ffmpegkit_maintained.ytdlp.YtDlpRequest
import app.concat.editor.ui.theme.ConcatColors
import app.concat.editor.ui.theme.ConcatType
import app.concat.editor.ui.theme.Spacing
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import java.io.File

@Composable
fun DownloaderScreen(onBack: () -> Unit) {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    var url by remember { mutableStateOf("") }
    var quality by remember { mutableStateOf("720") }
    var progress by remember { mutableFloatStateOf(0f) }
    var status by remember { mutableStateOf("Paste a video URL to begin") }
    var running by remember { mutableStateOf(false) }
    var expanded by remember { mutableStateOf(false) }
    var cookiesPath by remember { mutableStateOf<String?>(null) }
    var cookiesName by remember { mutableStateOf<String?>(null) }
    val cookiesPicker = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        if (uri != null) {
            try {
                val target = File(context.filesDir, "yt-dlp-cookies.txt")
                context.contentResolver.openInputStream(uri)?.use { input ->
                    target.outputStream().use { output -> input.copyTo(output) }
                } ?: error("Could not read cookies file")
                cookiesPath = target.absolutePath
                cookiesName = "cookies.txt"
                status = "Cookies file imported and stored privately on this device."
            } catch (e: Exception) {
                status = e.message ?: "Could not import cookies file"
            }
        }
    }
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(Spacing.lg),
        verticalArrangement = Arrangement.spacedBy(Spacing.md)) {
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
            Text("Video Downloader", style = ConcatType.title, color = ConcatColors.fg)
            TextButton(onClick = onBack) { Text("Back") }
        }
        Text("Only download videos you have permission to save. Site support varies.",
            style = ConcatType.caption, color = ConcatColors.fgMuted)
        OutlinedTextField(url, { url = it }, Modifier.fillMaxWidth(), label = { Text("Video URL") },
            singleLine = true, enabled = !running)
        OutlinedButton(
            onClick = { cookiesPicker.launch(arrayOf("text/plain", "application/octet-stream", "*/*")) },
            enabled = !running,
            modifier = Modifier.fillMaxWidth()
        ) { Text(if (cookiesName == null) "Import cookies.txt (optional)" else "Cookies imported") }
        if (cookiesName != null) {
            Text("Cookies are stored privately in app storage.", style = ConcatType.caption, color = ConcatColors.fgMuted)
        }
        Box {
            OutlinedButton(onClick = { expanded = true }, enabled = !running) { Text("Quality: ${quality}p max") }
            DropdownMenu(expanded, { expanded = false }) {
                listOf("360", "480", "720", "1080").forEach { q ->
                    DropdownMenuItem(text = { Text("${q}p") }, onClick = { quality = q; expanded = false })
                }
            }
        }
        Button(onClick = {
            running = true
            progress = 0f
            status = "Starting downloader…"
            scope.launch {
                try {
                    val dir = File(context.getExternalFilesDir(Environment.DIRECTORY_MOVIES), "CutKut")
                    dir.mkdirs()
                    val before = dir.listFiles()?.map { it.absolutePath }?.toSet().orEmpty()
                    val result = withContext(Dispatchers.IO) {
                        YtDlp.init(context.applicationContext)
                        val request = YtDlpRequest(url.trim())
                            .setOutputTemplate(File(dir, "%(title).180B.%(ext)s").absolutePath)
                            .addOption("-f", "best[height<=${quality}][vcodec!=none][acodec!=none]/best[vcodec!=none][acodec!=none]")
                            .addOption("--newline")
                            .addOption("--no-part")
                            .addOption("--no-playlist")
                        cookiesPath?.let { request.addOption("--cookies", it) }
                        YtDlp.executeAsync(request, DownloadProgressCallback { value, eta, _ ->
                            scope.launch {
                                progress = (value / 100f).coerceIn(0f, 1f)
                                status = if (eta > 0) "Downloading… ETA ${eta}s" else "Downloading…"
                            }
                        }).get()
                    }
                    if (!result.isSuccess) error("yt-dlp failed (exit ${result.exitCode})")
                    val file = dir.listFiles()?.filter { it.isFile && it.absolutePath !in before }
                        ?.maxByOrNull { it.lastModified() } ?: error("Output file not found")
                    progress = 1f
                    status = "Saved: ${file.name}\nLocation: Movies/CutKut (app storage). Use Add Media in the editor to import it."
                } catch (e: Exception) {
                    val detail = e.cause?.message ?: e.message ?: "Download failed"
                    status = if (detail.contains("403", ignoreCase = true) && url.contains("youtube", ignoreCase = true)) {
                        "YouTube returned HTTP 403. This free Android yt-dlp build does not include curl-cffi TLS impersonation or a YouTube PO-token provider, so some videos cannot be downloaded from this app. Cookies alone may not fix this. Try a supported direct video URL or another permitted source. Details: " + detail
                    } else if (detail.contains("403", ignoreCase = true)) {
                        "The source refused the download request (HTTP 403). Check whether the URL is public and whether you have permission to download it. Details: " + detail
                    } else detail
                } finally { running = false }
            }
        }, enabled = !running && url.trim().startsWith("https://"), modifier = Modifier.fillMaxWidth()) {
            Text(if (running) "Downloading…" else "Download video")
        }
        if (running || progress > 0f) LinearProgressIndicator(progress = { progress }, modifier = Modifier.fillMaxWidth())
        Text(status, style = ConcatType.body, color = ConcatColors.fg)
    }
}
''')

activity = app / "src/main/java/app/concat/editor/MainActivity.kt"
m = activity.read_text()
if "DownloaderScreen" not in m:
    m = m.replace("import app.concat.editor.ui.editor.EditorScreen",
                  "import app.concat.editor.ui.editor.EditorScreen\nimport app.concat.editor.ui.downloader.DownloaderScreen", 1)
    m = m.replace("var settings by rememberSaveable { mutableStateOf(false) }",
                  "var settings by rememberSaveable { mutableStateOf(false) }\n                var downloader by rememberSaveable { mutableStateOf(false) }", 1)
    m = m.replace("if (path == null && settings) {",
                  "if (path == null && downloader) {\n                    DownloaderScreen(onBack = { downloader = false })\n                } else if (path == null && settings) {", 1)
    m = m.replace("onSettings = { settings = true },",
                  "onSettings = { settings = true },\n                        onDownloader = { downloader = true },", 1)
activity.write_text(m)



# Add a dedicated Video Clipping entry immediately below the existing home quick actions.
projects = app / "src/main/java/app/concat/editor/ui/projects/ProjectsScreen.kt"
p = projects.read_text()
if 'QuickAction(ConcatIcons.Frame, "Video Clipping"' not in p:
    anchor = """        item(span = { GridItemSpan(maxLineSpan) }) {
            Row(horizontalArrangement = Arrangement.spacedBy(Spacing.sm)) {
                QuickAction(ConcatIcons.Rows, stringResource(R.string.mediaPane_autoCaptions), Modifier.weight(1f)) { creating = "captions" }
                QuickAction(ConcatIcons.Waveform, stringResource(R.string.speech_textToSpeech), Modifier.weight(1f)) { creating = "speech" }
                QuickAction(ConcatIcons.Slot, stringResource(R.string.mediaPane_templates), Modifier.weight(1f)) { templates = true }
            }
        }
"""
    if anchor not in p: sys.exit("ProjectsScreen home quick-action row not found")
    p = p.replace(anchor, anchor + """        item(span = { GridItemSpan(maxLineSpan) }) {
            Row(horizontalArrangement = Arrangement.spacedBy(Spacing.sm)) {
                QuickAction(ConcatIcons.Frame, "Video Clipping", Modifier.weight(1f)) { creating = "clip" }
                Spacer(Modifier.weight(2f))
            }
        }
""", 1)
projects.write_text(p)

# Open the existing media picker when Video Clipping is selected.
e = editor.read_text()
if "pickForClipping" not in e:
    picker_anchor = """    val pickForCaptions = rememberLauncherForActivityResult(ActivityResultContracts.PickVisualMedia()) { uri ->
        if (uri != null) model.import(listOf(uri), audio = false)
        panel = Panel.Captions
    }
"""
    if picker_anchor not in e: sys.exit("EditorScreen captions picker anchor not found")
    e = e.replace(picker_anchor, picker_anchor + """    val pickForClipping = rememberLauncherForActivityResult(ActivityResultContracts.PickVisualMedia()) { uri ->
        if (uri != null) model.import(listOf(uri), audio = false)
    }
    var askedForClip by remember { mutableStateOf(startTool != "clip") }
    var clippingPresetApplied by remember { mutableStateOf(false) }
    LaunchedEffect(view != null, startTool) {
        if (askedForClip || view == null || startTool != "clip") return@LaunchedEffect
        askedForClip = true
        if (view.clips.isEmpty()) {
            pickForClipping.launch(PickVisualMediaRequest(ActivityResultContracts.PickVisualMedia.VideoOnly))
        }
    }
    LaunchedEffect(view?.clips?.size, startTool) {
        val clip = view?.clips?.firstOrNull { it.kind != ClipKind.Audio }
        if (startTool == "clip" && clip != null && !clippingPresetApplied) {
            clippingPresetApplied = true
            model.select(clip.id)
            model.setSpeed(1.5)
            panel = Panel.Speed
        }
    }
""", 1)
editor.write_text(e)

# Connect downloader shortcut to its native screen.
activity = app / "src/main/java/app/concat/editor/MainActivity.kt"
m = activity.read_text()
if "DownloaderScreen" not in m:
    m = m.replace("import app.concat.editor.ui.editor.EditorScreen",
                  "import app.concat.editor.ui.editor.EditorScreen\nimport app.concat.editor.ui.downloader.DownloaderScreen", 1)
if "var downloader by rememberSaveable" not in m:
    m = m.replace("var settings by rememberSaveable { mutableStateOf(false) }",
                  "var settings by rememberSaveable { mutableStateOf(false) }\n                var downloader by rememberSaveable { mutableStateOf(false) }", 1)
if "DownloaderScreen(onBack" not in m:
    m = m.replace("if (path == null && settings) {",
                  "if (path == null && downloader) {\n                    DownloaderScreen(onBack = { downloader = false })\n                } else if (path == null && settings) {", 1)
if "onDownloader = { downloader = true }" not in m:
    m = m.replace("onSettings = { settings = true },",
                  "onSettings = { settings = true },\n                        onDownloader = { downloader = true },", 1)
if "onDownloader = { downloader = true }" not in m:
    sys.exit("MainActivity ProjectsScreen navigation anchor not found")
activity.write_text(m)

print("CutKut feature patches applied.")

# Add practical crop and zoom presets in the editor's actual ClipLook.kt source.
look = app / "src/main/java/app/concat/editor/ui/editor/ClipLook.kt"
l = look.read_text()
if "Auto 9:16" not in l:
    crop_start = l.index("fun CropPanel(")
    crop_end = l.index("/** The shapes a mask", crop_start)
    crop = l[crop_start:crop_end]
    reset = """            ChoiceChip(stringResource(R.string.phoneCommon_reset), false, onClick = {
                left = 0f; top = 0f; right = 0f; bottom = 0f
                send()
            })
"""
    if reset not in crop: sys.exit("CropPanel reset action not found")
    crop = crop.replace(reset, """            ChoiceChip("Auto 9:16", false, onClick = {
                left = 0.342f; right = 0.342f; top = 0f; bottom = 0f
                send()
            })
            ChoiceChip("Auto Square", false, onClick = {
                left = 0.21875f; right = 0.21875f; top = 0f; bottom = 0f
                send()
            })
""" + reset, 1)
    l = l[:crop_start] + crop + l[crop_end:]
if "Auto Zoom" not in l:
    anchor = """    ToolPanel(stringResource(R.string.phoneClipLook_animation), onClose = onClose, onConfirm = onClose) {
        Row(horizontalArrangement = Arrangement.spacedBy(Spacing.xs)) {
"""
    if anchor not in l: sys.exit("AnimationPanel header anchor not found")
    l = l.replace(anchor, """    ToolPanel(stringResource(R.string.phoneClipLook_animation), onClose = onClose, onConfirm = onClose) {
        ChoiceChip("Auto Zoom", false, onClick = {
            kinds[Phase.Enter] = "zoom-in"
            seconds[Phase.Enter] = 0.6f
            kinds[Phase.Loop] = "breathe"
            seconds[Phase.Loop] = 1.2f
            shown = "zoom-in"
            length = 0.6f
            phase = Phase.Enter
            send()
        })
        Row(horizontalArrangement = Arrangement.spacedBy(Spacing.xs)) {
""", 1)
look.write_text(l)

# Existing SPEEDS already includes 1.5x; no duplicate control is needed.
print("CutKut clipping entry, 1.5x startup preset, crop presets and auto zoom patched.")
print("CutKut creator presets applied to ClipLook.kt and Panels.kt.")

look = app / "src/main/java/app/concat/editor/ui/editor/ClipLook.kt"
l = look.read_text()
if "Auto Zoom" not in l:
    anchor = """    ToolPanel(stringResource(R.string.phoneClipLook_animation), onClose = onClose, onConfirm = onClose) {
        Row(horizontalArrangement = Arrangement.spacedBy(Spacing.xs)) {
"""
    if anchor not in l: sys.exit("AnimationPanel header anchor not found")
    l = l.replace(anchor, """    ToolPanel(stringResource(R.string.phoneClipLook_animation), onClose = onClose, onConfirm = onClose) {
        ChoiceChip("Auto Zoom", false, onClick = {
            kinds[Phase.Enter] = "zoom-in"
            seconds[Phase.Enter] = 0.6f
            kinds[Phase.Loop] = "breathe"
            seconds[Phase.Loop] = 1.2f
            shown = "zoom-in"
            length = 0.6f
            phase = Phase.Enter
            send()
        })
        Row(horizontalArrangement = Arrangement.spacedBy(Spacing.xs)) {
""", 1)
look.write_text(l)

# Keep the 1.5x speed preset explicit and easy to find in the existing panel.
panels_text = panels.read_text()
speed_anchor = """        Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(Spacing.sm)) {
            for (speed in SPEEDS) {
"""
if "ChoiceChip(\"Quick 1.5x\"" not in panels_text:
    if speed_anchor not in panels_text: sys.exit("SpeedPanel preset anchor not found")
    panels_text = panels_text.replace(speed_anchor, """        ChoiceChip("Quick 1.5x", abs(clip.speed - 1.5) < 1e-3, onClick = {
            rail = log2(1.5).toFloat()
            onApply(1.5)
        })
        Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(Spacing.sm)) {
            for (speed in SPEEDS) {
""", 1)
panels.write_text(panels_text)

print("CutKut creator presets and downloader format handling applied.")
