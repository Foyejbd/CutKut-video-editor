package com.gsmdos

import android.app.Activity
import android.content.Intent
import android.graphics.Color
import android.net.Uri
import android.os.Bundle
import android.view.Gravity
import android.view.ViewGroup
import android.widget.Button
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import android.widget.Toast

class MainActivity : Activity() {
    private val importedFiles = mutableListOf<String>()
    private lateinit var fileList: LinearLayout
    private val pickFile = 4101

    private fun dp(value: Int): Int = (value * resources.displayMetrics.density).toInt()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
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
        root.addView(label("WINDOWS APP DESKTOP FOR ANDROID", 11f, accent, true))
        root.addView(label("A desktop-style environment project", 14f, muted).apply {
            setPadding(0, dp(8), 0, dp(22))
        })

        val status = TextView(this).apply {
            text = "RUNTIME STATUS    •    NOT INSTALLED"
            textSize = 12f
            setTextColor(Color.rgb(255, 205, 110))
            setPadding(dp(14), dp(14), dp(14), dp(14))
            setBackgroundColor(panel)
        }
        root.addView(status, LinearLayout.LayoutParams(-1, -2))

        val importButton = Button(this).apply {
            text = "＋   Import EXE / MSI"
            setOnClickListener {
                val intent = Intent(Intent.ACTION_OPEN_DOCUMENT).apply {
                    addCategory(Intent.CATEGORY_OPENABLE)
                    type = "*/*"
                    putExtra(Intent.EXTRA_MIME_TYPES, arrayOf(
                        "application/vnd.microsoft.portable-executable",
                        "application/x-msi",
                        "application/octet-stream"
                    ))
                }
                startActivityForResult(intent, pickFile)
            }
        }
        val buttonParams = LinearLayout.LayoutParams(-1, dp(54)).apply {
            topMargin = dp(18)
        }
        root.addView(importButton, buttonParams)

        root.addView(label("MY WINDOWS APPS", 13f, white, true).apply {
            setPadding(0, dp(26), 0, dp(10))
        })

        val scroll = ScrollView(this)
        fileList = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
        scroll.addView(fileList)
        root.addView(scroll, LinearLayout.LayoutParams(-1, 0, 1f))
        root.addView(label(
            "Next milestone: integrate a compatible Wine runtime and ARM64 translation layer. Imported files are stored as Android document references; they are not executed yet.",
            12f, muted
        ).apply { setPadding(0, dp(16), 0, 0) })

        setContentView(root)
        refreshFiles(panel, white, muted)
    }

    private fun refreshFiles(panel: Int, white: Int, muted: Int) {
        fileList.removeAllViews()
        if (importedFiles.isEmpty()) {
            fileList.addView(label("No EXE files imported yet.", 14f, muted).apply {
                setPadding(dp(14), dp(18), dp(14), dp(18))
                setBackgroundColor(panel)
            })
            return
        }
        importedFiles.forEach { name ->
            fileList.addView(label("▣   $name", 14f, white).apply {
                setPadding(dp(14), dp(16), dp(14), dp(16))
                setBackgroundColor(panel)
            }, LinearLayout.LayoutParams(-1, -2).apply {
                bottomMargin = dp(8)
            })
        }
    }

    @Deprecated("Deprecated in Android API, retained for broad device compatibility")
    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        super.onActivityResult(requestCode, resultCode, data)
        if (requestCode == pickFile && resultCode == Activity.RESULT_OK) {
            val uri: Uri = data?.data ?: return
            contentResolver.takePersistableUriPermission(
                uri, Intent.FLAG_GRANT_READ_URI_PERMISSION
            )
            val name = uri.lastPathSegment?.substringAfterLast('/') ?: uri.toString()
            if (!importedFiles.contains(name)) importedFiles.add(name)
            refreshFiles(Color.rgb(24, 31, 47), Color.rgb(239, 244, 255), Color.rgb(151, 164, 188))
            Toast.makeText(this, "File added to gsmDos library", Toast.LENGTH_SHORT).show()
        }
    }
}
