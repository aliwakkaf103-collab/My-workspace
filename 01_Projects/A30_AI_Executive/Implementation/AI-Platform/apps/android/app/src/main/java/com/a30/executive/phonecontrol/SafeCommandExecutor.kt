package com.a30.executive.phonecontrol

/** The only three things the phone will ever do on remote request. */
interface DeviceActions {
    /** Returns true if the app exists and a launch was requested. */
    fun openApp(packageName: String): Boolean
    /** Returns false when notifications are not allowed. */
    fun showNotification(title: String, text: String): Boolean
    /** Returns false when the device has no flash unit. */
    fun setTorch(on: Boolean): Boolean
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

    companion object {
        const val MAX_TITLE = 80
        const val MAX_TEXT = 300
        val PACKAGE_RE = Regex("^[A-Za-z][A-Za-z0-9_]*(\\.[A-Za-z][A-Za-z0-9_]*)+$")
    }
}
