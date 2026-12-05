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

class SafeCommandExecutor(private val actions: DeviceActions) {

    fun execute(cmd: DeviceCommand): CommandAck {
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
