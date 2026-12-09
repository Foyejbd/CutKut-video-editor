package com.gsmdos

import android.app.Activity
import android.app.AlertDialog
import android.content.Intent
import android.graphics.Color
import android.net.Uri
import android.os.Bundle
import android.provider.OpenableColumns
import android.view.Gravity
import android.widget.Button
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import android.widget.Toast
import java.io.File

class MainActivity : Activity() {
    private data class WindowsFile(val name: String, val path: String, val type: String)
    private val importedFiles = mutableListOf<WindowsFile>()
    private lateinit var fileList: LinearLayout
    private val pickFile = 4101
    private val prefs by lazy { getSharedPreferences("gsmdos_library", MODE_PRIVATE) }

    private fun dp(value: Int): Int = (value * resources.displayMetrics.density).toInt()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        loadLibrary()
        render()
    }

    private fun label(text: String, size: Float, color: Int, bold: Boolean = false): TextView {
        return TextView(this).apply {
            this.text = text
            textSize = size
            setTextColor(color)
            if (bold) setTypeface(typeface, android.graphics.Typeface.BOLD)
        }
    }

    private fun render() {
        val bg = Color.rgb(12, 16, 27)
        val panel = Color.rgb(24, 31, 47)
        val white = Color.rgb(239, 244, 255)
        val muted = Color.rgb(151, 164, 188)
        val accent = Color.rgb(67, 207, 178)

        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(22), dp(28), dp(22), dp(18))
            setBackgroundColor(bg)
        }
        root.addView(label("gsmDos", 32f, white, true))
        root.addView(label("WINDOWS DESKTOP FOR ANDROID", 11f, accent, true))
        root.addView(label("Import Windows installers and scripts into your library.", 14f, muted).apply {
            setPadding(0, dp(8), 0, dp(18))
        })

        val runtime = RuntimeStatus.inspect(filesDir)
        root.addView(TextView(this).apply {
            text = "WINDOWS RUNTIME  •  ${runtime.summary.uppercase()}"
            textSize = 12f
            setTextColor(if (runtime.ready) Color.rgb(90, 225, 160) else Color.rgb(255, 205, 110))
            setPadding(dp(14), dp(14), dp(14), dp(14))
            setBackgroundColor(panel)
            setOnClickListener { showRuntimeDetails(RuntimeStatus.inspect(filesDir)) }
        }, LinearLayout.LayoutParams(-1, -2))

        val runtimeButton = Button(this).apply {
            text = "▣   Runtime Manager"
            setOnClickListener { showRuntimeDetails(RuntimeStatus.inspect(filesDir)) }
        }
        root.addView(runtimeButton, LinearLayout.LayoutParams(-1, dp(48)).apply {
            topMargin = dp(8)
        })

        val importButton = Button(this).apply {
            text = "＋   Import EXE / MSI / BAT / CMD"
            setOnClickListener { chooseWindowsFile() }
        }
        root.addView(importButton, LinearLayout.LayoutParams(-1, dp(54)).apply {
            topMargin = dp(16)
        })

        root.addView(label("WINDOWS APPLICATIONS", 13f, white, true).apply {
            setPadding(0, dp(24), 0, dp(10))
        })

        val scroll = ScrollView(this)
        fileList = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
        scroll.addView(fileList)
        root.addView(scroll, LinearLayout.LayoutParams(-1, 0, 1f))
        root.addView(label(
            "Files are imported and saved in this app's private library. Running them requires the Wine + x86/x64 compatibility runtime, which is not included in this build.",
            12f, muted
        ).apply { setPadding(0, dp(14), 0, 0) })

        setContentView(root)
        refreshFiles(panel, white, muted)
    }

    private fun chooseWindowsFile() {
        // Do not set a narrow MIME filter. Android file providers often report EXE,
        // MSI and BAT files as application/octet-stream or application/x-unknown.
        val intent = Intent(Intent.ACTION_OPEN_DOCUMENT).apply {
            addCategory(Intent.CATEGORY_OPENABLE)
            type = "*/*"
        }
        startActivityForResult(intent, pickFile)
    }

    private fun displayName(uri: Uri): String {
        contentResolver.query(uri, arrayOf(OpenableColumns.DISPLAY_NAME), null, null, null)?.use { cursor ->
            if (cursor.moveToFirst()) {
                val index = cursor.getColumnIndex(OpenableColumns.DISPLAY_NAME)
                if (index >= 0) return cursor.getString(index)
            }
        }
        return uri.lastPathSegment?.substringAfterLast('/') ?: "windows-file"
    }

    private fun loadLibrary() {
        val names = prefs.getStringSet("files", emptySet()) ?: emptySet()
        names.forEach { name ->
            val file = File(File(filesDir, "windows-apps"), name)
            if (file.exists()) importedFiles.add(WindowsFile(name, file.absolutePath, extension(name)))
        }
    }

    private fun extension(name: String): String =
        name.substringAfterLast('.', "").uppercase().ifBlank { "FILE" }

    private fun refreshFiles(panel: Int, white: Int, muted: Int) {
        fileList.removeAllViews()
        if (importedFiles.isEmpty()) {
            fileList.addView(label("Your Windows application library is empty.\nTap Import to add EXE, MSI, BAT or CMD files.", 14f, muted).apply {
                setPadding(dp(14), dp(18), dp(14), dp(18))
                setBackgroundColor(panel)
            })
            return
        }
        importedFiles.forEach { item ->
            val row = LinearLayout(this).apply {
                orientation = LinearLayout.VERTICAL
                setPadding(dp(14), dp(12), dp(14), dp(12))
                setBackgroundColor(panel)
                setOnClickListener { showFileDetails(item) }
            }
            row.addView(label("▣   ${item.name}", 14f, white, true))
            row.addView(label("${item.type} WINDOWS FILE  •  Tap for details", 10f, muted).apply {
                setPadding(0, dp(5), 0, 0)
            })
            fileList.addView(row, LinearLayout.LayoutParams(-1, -2).apply {
                bottomMargin = dp(8)
            })
        }
    }

    private fun showRuntimeDetails(status: RuntimeStatus) {
        val details = """
            ARM64 host: ${status.isArm64}
            PRoot: ${status.hasProot}
            Box64 (x86-64): ${status.hasBox64}
            Box86 (x86 32-bit): ${status.hasBox86}
            Wine 32-bit: ${status.hasWine}
            Wine 64-bit: ${status.hasWine64}
            MSI installer: ${status.hasMsiexec}

            Graphics guidance:
            ${status.graphicsRecommendation}

            Runtime binaries are not bundled in this APK. Wine, Box, rootfs, graphics, audio and input dependencies still need to be integrated and tested.
        """.trimIndent()
        AlertDialog.Builder(this)
            .setTitle("gsmDos Runtime Manager")
            .setMessage(details)
            .setPositiveButton("OK", null)
            .show()
    }

    private fun showFileDetails(item: WindowsFile) {
        AlertDialog.Builder(this)
            .setTitle(item.name)
            .setMessage("Imported into gsmDos.\n\nFile type: ${item.type}\nSaved in the private app library.\n\nWindows runtime is not installed yet, so this file cannot be executed in this build.")
            .setPositiveButton("OK", null)
            .show()
    }

    @Deprecated("Deprecated in Android API, retained for broad device compatibility")
    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        super.onActivityResult(requestCode, resultCode, data)
        if (requestCode != pickFile || resultCode != Activity.RESULT_OK) return
        val uri = data?.data ?: return
        val name = displayName(uri)
        val ext = extension(name)
        val allowed = setOf("EXE", "MSI", "BAT", "CMD", "COM")
        if (ext !in allowed) {
            Toast.makeText(this, "Unsupported file. Select EXE, MSI, BAT, CMD or COM.", Toast.LENGTH_LONG).show()
            return
        }

        try {
            val directory = File(filesDir, "windows-apps").apply { mkdirs() }
            val safeName = name.replace(Regex("[^A-Za-z0-9._ -]"), "_")
            val destination = File(directory, safeName)
            contentResolver.openInputStream(uri)?.use { input ->
                destination.outputStream().use { output -> input.copyTo(output) }
            } ?: throw IllegalStateException("Cannot read selected file")

            importedFiles.removeAll { it.name.equals(safeName, ignoreCase = true) }
            importedFiles.add(WindowsFile(safeName, destination.absolutePath, ext))
            prefs.edit().putStringSet("files", importedFiles.map { it.name }.toSet()).apply()
            refreshFiles(Color.rgb(24, 31, 47), Color.rgb(239, 244, 255), Color.rgb(151, 164, 188))
            Toast.makeText(this, "$safeName added to Windows applications", Toast.LENGTH_SHORT).show()
        } catch (error: Exception) {
            Toast.makeText(this, "Import failed: ${error.message}", Toast.LENGTH_LONG).show()
        }
    }
}
