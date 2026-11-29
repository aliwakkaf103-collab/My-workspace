package com.a30.executive.shizuku

import android.content.pm.PackageManager
import rikka.shizuku.Shizuku
import javax.inject.Inject
import javax.inject.Singleton

enum class ShizukuStatus {
    DISABLED_BY_USER,
    NOT_INSTALLED_OR_STOPPED,
    PERMISSION_REQUIRED,
    READY,
}

data class ShizukuActionPreview(
    val actionId: String,
    val descriptionAr: String,
    val descriptionEn: String,
    val requiresUserConfirmation: Boolean = true,
)

/**
 * Optional Shizuku adapter.
 * - App works 100% without Shizuku.
 * - Disabled by default; never requests permission unless user explicitly enables it.
 * - Never executes arbitrary shell commands from LLM output or bypasses Android permissions.
 */
@Singleton
class ShizukuAdapter @Inject constructor() {
    private val allowedDiagnosticActions = setOf("battery_status", "app_standby_bucket")

    fun checkStatus(userOptedIn: Boolean): ShizukuStatus {
        if (!userOptedIn) return ShizukuStatus.DISABLED_BY_USER
        return try {
            if (!Shizuku.pingBinder()) {
                ShizukuStatus.NOT_INSTALLED_OR_STOPPED
            } else if (Shizuku.checkSelfPermission() == PackageManager.PERMISSION_GRANTED) {
                ShizukuStatus.READY
            } else {
                ShizukuStatus.PERMISSION_REQUIRED
            }
        } catch (_: Throwable) {
            ShizukuStatus.NOT_INSTALLED_OR_STOPPED
        }
    }

    fun requestPermissionIfOptedIn(userOptedIn: Boolean, requestCode: Int = 1001) {
        if (!userOptedIn) return
        try {
            if (Shizuku.pingBinder() && Shizuku.checkSelfPermission() != PackageManager.PERMISSION_GRANTED) {
                Shizuku.requestPermission(requestCode)
            }
        } catch (_: Throwable) {
            // Graceful fallback to standard Android APIs
        }
    }

    fun previewAction(actionId: String): ShizukuActionPreview? {
        if (actionId !in allowedDiagnosticActions) return null
        return ShizukuActionPreview(
            actionId = actionId,
            descriptionAr = "فحص تشخيصي آمن للقراءة فقط: $actionId",
            descriptionEn = "Safe read-only diagnostic check: $actionId",
            requiresUserConfirmation = true,
        )
    }
}
