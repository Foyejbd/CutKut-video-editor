package com.gsmdos

import android.os.Build
import java.io.File

/**
 * Detects a gsmDos runtime bundle. This deliberately does not pretend that
 * Wine/Box binaries are present in the launcher APK.
 *
 * Runtime bundle layout (private app storage):
 * runtime/
 *   bin/proot, bin/box64, bin/box86
 *   rootfs/usr/bin/env
 *   rootfs/opt/wine/bin/wine, wine64, msiexec
 *   rootfs/usr/lib/... (runtime libraries)
 */
data class RuntimeStatus(
    val isArm64: Boolean,
    val hasProot: Boolean,
    val hasBox64: Boolean,
    val hasBox86: Boolean,
    val hasWine: Boolean,
    val hasWine64: Boolean,
    val hasMsiexec: Boolean,
    val graphicsRecommendation: String
) {
    val ready: Boolean
        get() = isArm64 && hasProot && hasBox64 && hasBox86 && hasWine && hasWine64 && hasMsiexec

    val summary: String
        get() = if (ready) "Runtime components detected" else "Runtime package incomplete"

    companion object {
        fun inspect(filesDir: File): RuntimeStatus {
            val runtime = File(filesDir, "runtime")
            val bin = File(runtime, "bin")
            val root = File(runtime, "rootfs")
            val wineBin = File(root, "opt/wine/bin")
            val abi = Build.SUPPORTED_ABIS.any { it == "arm64-v8a" }
            val gpu = (Build.HARDWARE + " " + Build.BOARD + " " + Build.MODEL).lowercase()
            val renderer = when {
                "adreno" in gpu || "qcom" in gpu -> "Adreno: Turnip when compatible; VirGL/Vortek fallback"
                "mali" in gpu || "mt" in gpu || "mediatek" in gpu -> "Mali: VirGL/Vortek compatibility path; validate per GPU"
                else -> "Unknown GPU: start with VirGL/software fallback"
            }
            return RuntimeStatus(
                isArm64 = abi,
                hasProot = File(bin, "proot").canExecute(),
                hasBox64 = File(bin, "box64").canExecute(),
                hasBox86 = File(bin, "box86").canExecute(),
                hasWine = File(wineBin, "wine").exists(),
                hasWine64 = File(wineBin, "wine64").exists(),
                hasMsiexec = File(wineBin, "msiexec").exists(),
                graphicsRecommendation = renderer
            )
        }
    }
}
