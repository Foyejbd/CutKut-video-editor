#!/usr/bin/env python3
from pathlib import Path
import re, sys, shutil

base = Path(__file__).resolve().parents[1]
android = base / "android-native"
gradle = android / "app/build.gradle.kts"
manifest = android / "app/src/main/AndroidManifest.xml"
projects = android / "app/src/main/java/app/concat/editor/ui/projects/ProjectsScreen.kt"

for p in (gradle, manifest, projects):
    if not p.exists():
        sys.exit(f"ERROR: expected Concat source file not found: {p}")

g = gradle.read_text()
g, n = re.subn(r'applicationId\s*=\s*"[^"]+"', 'applicationId = "com.foyejbd.cutkut.videoeditor"', g, count=1)
if n != 1:
    sys.exit("ERROR: Could not locate applicationId safely")
# Version name is managed by the upstream Gradle configuration.
# Only override it when a simple literal versionName exists.
g = re.sub(
    r'versionName\s*=\s*"[^"]+"',
    'versionName = "1.0.0"',
    g,
    count=1
)
gradle.write_text(g)

m = manifest.read_text()
m, n = re.subn(r'android:label="[^"]+"', 'android:label="CutKut Video Editor"', m, count=1)
if n != 1:
    sys.exit("ERROR: Could not locate app label safely")
m, n = re.subn(r'android:icon="@mipmap/ic_launcher"', 'android:icon="@drawable/cutkut_launcher"', m, count=1)
if n != 1:
    sys.exit("ERROR: Could not locate launcher icon safely")
manifest.write_text(m)

icon_target = android / "app/src/main/res/drawable-nodpi/cutkut_launcher.png"
icon_target.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(base / "android-assets/cutkut_launcher.png", icon_target)

s = projects.read_text()
if "CUTKUT_ABOUT_DIALOG" not in s:
    s = s.replace("import android.app.Application\n",
                  "import android.app.Application\nimport android.content.Intent\nimport android.net.Uri\n")
    s = s.replace("import androidx.compose.ui.platform.LocalHapticFeedback\n",
                  "import androidx.compose.ui.platform.LocalHapticFeedback\nimport androidx.compose.ui.platform.LocalContext\n")
    anchor = '    var deleting by remember { mutableStateOf<ProjectInfo?>(null) }\n'
    if anchor not in s:
        sys.exit("ERROR: ProjectsScreen state anchor not found")
    s = s.replace(anchor, anchor + '    var about by rememberSaveable { mutableStateOf(false) }\n    val context = LocalContext.current\n', 1)
    s = s.replace('Text("Concat", style = ConcatType.display',
                  'Text("CutKut", style = ConcatType.display', 1)
    anchor = '                    IconAction(ConcatIcons.Settings, stringResource(R.string.common_settings), onSettings)\n'
    if anchor not in s:
        sys.exit("ERROR: Settings action anchor not found")
    s = s.replace(anchor, '                    TextButton(onClick = { about = true }) { Text("About") }\n' + anchor, 1)
    dialog = """    // CUTKUT_ABOUT_DIALOG: developer information and upstream licence credit.
    if (about) {
        AlertDialog(
            onDismissRequest = { about = false },
            containerColor = ConcatColors.launchRaised,
            title = { Text("CutKut Video Editor", style = ConcatType.title) },
            text = {
                Column(verticalArrangement = Arrangement.spacedBy(Spacing.sm)) {
                    Text("Developed by Foyejbd", style = ConcatType.body, color = ConcatColors.fg)
                    Text("Android video editor", style = ConcatType.caption, color = ConcatColors.fgMuted)
                    Text("Open-source engine credit: Concat by jub0t. Licensed under AGPL-3.0-or-later. This modified application must be distributed with the corresponding source and licence notices as required by that licence.", style = ConcatType.caption, color = ConcatColors.fgMuted)
                }
            },
            confirmButton = {
                TextButton(onClick = {
                    about = false
                    context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse("https://www.facebook.com/share/1CowmwqpK6/")))
                }) { Text("Developer Facebook") }
            },
            dismissButton = {
                TextButton(onClick = {
                    about = false
                    context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse("https://github.com/jub0t/Concat")))
                }) { Text("Concat source & licence") }
            },
        )
    }
"""
    anchor = '    creating?.let { tool ->\n'
    if anchor not in s:
        sys.exit("ERROR: Dialog insertion point not found")
    s = s.replace(anchor, dialog + anchor, 1)
    projects.write_text(s)
print("CutKut branding patch applied.")
