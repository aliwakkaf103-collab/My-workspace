package com.a30.executive.phonecontrol

/** The only things the phone will ever do on remote request. */
interface DeviceActions {
    /** Returns true if the app exists and a launch was requested. */
    fun openApp(packageName: String): Boolean
    /** Returns false when notifications are not allowed. */
    fun showNotification(title: String, text: String): Boolean
    /** Returns false when the device has no flash unit. */
    fun setTorch(on: Boolean): Boolean
    /** Returns false when the device has no vibrator. */
    fun vibrate(ms: Int): Boolean
    /** Returns false when the clipboard is not available. */
    fun setClipboard(text: String): Boolean
    /** Returns false when no app can open the link. The URL is already checked as https. */
    fun openUrl(url: String): Boolean
    /** Rings at full alarm volume for [seconds], then restores the previous volume. Returns false if it cannot ring. */
    fun ring(seconds: Int): Boolean
}

/** Accessibility-service actions. Implemented by the A30 AccessibilityService; null when the owner has not enabled it. */
interface UiActions {
    fun serviceEnabled(): Boolean
    /** Package of the app in the foreground, or null when unknown. */
    fun foregroundPackage(): String?
    /** Visible text of the foreground screen without password fields, at most [maxChars]; null when no window. */
    fun readScreen(maxChars: Int): String?
    /** Taps the item whose visible text or description equals [text]. */
    fun tapText(text: String): Boolean
    /** Types into the focused input. False when no input is focused or it is a password field. */
    fun typeText(text: String): Boolean
    /** key is back, home or recents. */
    fun pressKey(key: String): Boolean
    /** direction is up or down. */
    fun scroll(direction: String): Boolean
}

/** Apps the accessibility commands never touch: money, installers and system security pages. */
object UiBlockList {
    private val exact = setOf(
        "com.android.settings", "com.android.vending", "com.google.android.packageinstaller", "com.android.packageinstaller",
        "com.samsung.android.packageinstaller", "com.google.android.apps.walletnfcrel", "com.samsung.android.spay",
        "com.google.android.apps.nbu.paisa.user", "com.paypal.android.p2pmobile", "com.android.systemui",
        "com.samsung.android.samsungpass", "com.google.android.gms",
    )
    private val fragments = listOf("bank", "wallet", "paypal", "payments", "finance")
    fun isBlocked(pkg: String?): Boolean {
        if (pkg.isNullOrBlank()) return true
        val p = pkg.lowercase()
        return p in exact || fragments.any { p.contains(it) }
    }
}

class SafeCommandExecutor(private val actions: DeviceActions, private val ui: UiActions? = null) {

    fun execute(cmd: DeviceCommand): CommandAck {
        if (cmd.kind in DeviceKinds.UI_KINDS) {
            return try { executeUi(cmd) } catch (e: Exception) { CommandAck.failed("execution_failed", mapOf("type" to e.javaClass.simpleName)) }
        }
        if (cmd.kind !in DeviceKinds.SUPPORTED) {
            // messages.*, calls.*, payments.*, unknown: never executed, only acknowledged.
            return CommandAck.failed(DeviceKinds.REFUSED_NOT_SUPPORTED, mapOf("kind" to cmd.kind.take(40)))
        }
        return try {
            when (cmd.kind) {
                DeviceKinds.OPEN_APP -> openApp(cmd.payload)
                DeviceKinds.NOTIFY -> notify(cmd.payload)
                DeviceKinds.TORCH -> torch(cmd.payload)
                DeviceKinds.VIBRATE -> vibrate(cmd.payload)
                DeviceKinds.CLIPBOARD_SET -> clipboardSet(cmd.payload)
                DeviceKinds.OPEN_URL -> openUrl(cmd.payload)
                DeviceKinds.RING -> ring(cmd.payload)
                else -> CommandAck.failed(DeviceKinds.REFUSED_NOT_SUPPORTED, mapOf("kind" to cmd.kind.take(40)))
            }
        } catch (e: Exception) {
            CommandAck.failed("execution_failed", mapOf("type" to e.javaClass.simpleName))
        }
    }

    private fun executeUi(cmd: DeviceCommand): CommandAck {
        val p = cmd.payload
        // Validate first so a bad payload never reaches the screen.
        when (cmd.kind) {
            DeviceKinds.UI_READ -> if (p.isNotEmpty()) return CommandAck.failed("invalid_payload")
            DeviceKinds.UI_TAP -> {
                val t = p["text"] as? String
                if (t == null || t.isBlank() || t.length > MAX_UI_TAP) return CommandAck.failed("invalid_payload")
            }
            DeviceKinds.UI_TYPE -> {
                val t = p["text"] as? String
                val pkg = (p["package"] as? String)?.trim()
                if (t == null || t.isBlank() || t.length > MAX_UI_TYPE) return CommandAck.failed("invalid_payload")
                if (pkg.isNullOrEmpty() || pkg.length > 150 || !PACKAGE_RE.matches(pkg)) return CommandAck.failed("invalid_payload")
            }
            DeviceKinds.UI_KEY -> if (((p["key"] as? String) ?: "") !in UI_KEYS) return CommandAck.failed("invalid_payload")
            DeviceKinds.UI_SCROLL -> if (((p["direction"] as? String) ?: "") !in UI_DIRECTIONS) return CommandAck.failed("invalid_payload")
        }
        val u = ui
        if (u == null || !u.serviceEnabled()) return CommandAck.failed("accessibility_off")
        val fg = u.foregroundPackage()
        // Back and Home are always allowed so the owner can leave a screen; everything else checks the foreground app.
        val leaving = cmd.kind == DeviceKinds.UI_KEY && (p["key"] == "back" || p["key"] == "home")
        if (!leaving && UiBlockList.isBlocked(fg)) return CommandAck.failed("blocked_app")
        return when (cmd.kind) {
            DeviceKinds.UI_READ -> {
                val text = u.readScreen(MAX_UI_READ) ?: return CommandAck.failed("no_window")
                CommandAck.done(mapOf("package" to (fg ?: ""), "length" to text.length, "text" to text.take(MAX_UI_READ)))
            }
            DeviceKinds.UI_TAP -> if (u.tapText((p["text"] as String).trim())) CommandAck.done() else CommandAck.failed("no_match")
            DeviceKinds.UI_TYPE -> {
                if (fg != (p["package"] as String).trim()) return CommandAck.failed("wrong_app")
                // The typed text is never echoed back, only its length.
                val text = p["text"] as String
                if (u.typeText(text)) CommandAck.done(mapOf("length" to text.length)) else CommandAck.failed("no_input_focus")
            }
            DeviceKinds.UI_KEY -> if (u.pressKey(p["key"] as String)) CommandAck.done() else CommandAck.failed("key_failed")
            else -> if (u.scroll(p["direction"] as String)) CommandAck.done() else CommandAck.failed("cannot_scroll")
        }
    }

    private fun openApp(p: Map<String, Any?>): CommandAck {
        val pkg = (p["package"] as? String)?.trim()
        if (pkg.isNullOrEmpty() || pkg.length > 150 || !PACKAGE_RE.matches(pkg)) return CommandAck.failed("invalid_payload")
        return if (actions.openApp(pkg)) {
            CommandAck.done(mapOf("package" to pkg, "launch_requested" to true))
        } else {
            CommandAck.failed("app_not_found", mapOf("package" to pkg))
        }
    }

    private fun notify(p: Map<String, Any?>): CommandAck {
        val title = (p["title"] as? String)?.trim().orEmpty()
        val text = (p["text"] as? String)?.trim().orEmpty()
        if (text.isEmpty() || text.length > MAX_TEXT || title.length > MAX_TITLE) return CommandAck.failed("invalid_payload")
        return if (actions.showNotification(title.ifEmpty { "A30" }, text)) CommandAck.done() else CommandAck.failed("notifications_disabled")
    }

    private fun torch(p: Map<String, Any?>): CommandAck {
        val on = p["on"] as? Boolean ?: return CommandAck.failed("invalid_payload")
        return if (actions.setTorch(on)) CommandAck.done(mapOf("on" to on)) else CommandAck.failed("no_flash_unit")
    }

    /** JSON numbers can arrive as Int, Long or Double; accept only whole numbers, never booleans or strings. */
    private fun wholeNumber(v: Any?): Int? = when (v) {
        is Int -> v
        is Long -> if (v in Int.MIN_VALUE..Int.MAX_VALUE) v.toInt() else null
        is Double -> if (v == Math.floor(v) && !v.isInfinite() && v in Int.MIN_VALUE.toDouble()..Int.MAX_VALUE.toDouble()) v.toInt() else null
        else -> null
    }

    private fun vibrate(p: Map<String, Any?>): CommandAck {
        val ms = wholeNumber(p["ms"])
        if (ms == null || ms < 1 || ms > MAX_VIBRATE_MS) return CommandAck.failed("invalid_payload")
        return if (actions.vibrate(ms)) CommandAck.done(mapOf("ms" to ms)) else CommandAck.failed("no_vibrator")
    }

    private fun clipboardSet(p: Map<String, Any?>): CommandAck {
        val text = p["text"] as? String
        if (text == null || text.isBlank() || text.length > MAX_TEXT) return CommandAck.failed("invalid_payload")
        // The text itself is never echoed back in the ack.
        return if (actions.setClipboard(text)) CommandAck.done(mapOf("length" to text.length)) else CommandAck.failed("clipboard_unavailable")
    }

    private fun openUrl(p: Map<String, Any?>): CommandAck {
        val url = p["url"] as? String
        if (url == null || !isSafeHttpsUrl(url)) return CommandAck.failed("invalid_payload")
        return if (actions.openUrl(url)) CommandAck.done(mapOf("launch_requested" to true)) else CommandAck.failed("no_app_for_url")
    }

    private fun ring(p: Map<String, Any?>): CommandAck {
        val seconds = if (p.containsKey("seconds")) wholeNumber(p["seconds"]) else DEFAULT_RING_SECONDS
        if (seconds == null || seconds < 1 || seconds > MAX_RING_SECONDS) return CommandAck.failed("invalid_payload")
        return if (actions.ring(seconds)) CommandAck.done(mapOf("seconds" to seconds)) else CommandAck.failed("cannot_ring")
    }

    companion object {
        const val MAX_UI_TAP = 100
        const val MAX_UI_TYPE = 500
        const val MAX_UI_READ = 2000
        val UI_KEYS = setOf("back", "home", "recents")
        val UI_DIRECTIONS = setOf("up", "down")
        const val MAX_VIBRATE_MS = 2000
        const val MAX_URL = 2000
        const val MAX_RING_SECONDS = 20
        const val DEFAULT_RING_SECONDS = 20

        /** Absolute https URL with a host and no credentials; javascript:, intent:, file:, http: and the rest are refused. */
        fun isSafeHttpsUrl(url: String): Boolean {
            if (url.isEmpty() || url.length > MAX_URL) return false
            if (url.any { it.isWhitespace() || it.code < 32 || it.code == 127 }) return false
            if (!url.startsWith("https://", ignoreCase = true)) return false
            val rest = url.substring(8)
            val authority = rest.takeWhile { it != '/' && it != '?' && it != '#' }
            if (authority.isEmpty() || authority.contains('@') || authority.startsWith(":")) return false
            val host = authority.substringBefore(':')
            return host.isNotEmpty() && host.all { it.isLetterOrDigit() || it == '.' || it == '-' }
        }

        const val MAX_TITLE = 80
        const val MAX_TEXT = 300
        val PACKAGE_RE = Regex("^[A-Za-z][A-Za-z0-9_]*(\\.[A-Za-z][A-Za-z0-9_]*)+$")
    }
}
