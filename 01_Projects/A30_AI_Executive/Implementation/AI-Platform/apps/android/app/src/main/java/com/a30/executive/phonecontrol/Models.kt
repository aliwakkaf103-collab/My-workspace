package com.a30.executive.phonecontrol

/** Command kinds this app is willing to execute. Everything else is refused, never run. */
object DeviceKinds {
    const val OPEN_APP = "device.open_app"
    const val NOTIFY = "device.notify"
    const val TORCH = "device.torch"
    const val VIBRATE = "device.vibrate"
    const val CLIPBOARD_SET = "device.clipboard_set"
    const val OPEN_URL = "device.open_url"
    const val RING = "device.ring"
    val SUPPORTED: Set<String> = setOf(OPEN_APP, NOTIFY, TORCH, VIBRATE, CLIPBOARD_SET, OPEN_URL, RING)

    // Accessibility kinds: always owner-approved on the server, run only through UiActions, never part of SUPPORTED.
    const val UI_READ = "device.ui_read"
    const val UI_TAP = "device.ui_tap"
    const val UI_TYPE = "device.ui_type"
    const val UI_KEY = "device.ui_key"
    const val UI_SCROLL = "device.ui_scroll"
    val UI_KINDS: Set<String> = setOf(UI_READ, UI_TAP, UI_TYPE, UI_KEY, UI_SCROLL)

    const val REFUSED_NOT_SUPPORTED = "refused:not_supported_on_device"
    const val REFUSED_BAD_SIGNATURE = "refused:bad_signature"
}

data class DeviceCommand(
    val id: String,
    val kind: String,
    val payload: Map<String, Any?>,
    // Signing fields (server key A30_DEVICE_SIGNING_KEY). Null when the server sends none.
    val tenantId: String? = null,
    val deviceId: String? = null,
    val createdAt: String? = null,
    val signature: String? = null,
    /** Raw payload JSON text, so the signature is checked over the exact numbers the server signed. */
    val payloadJson: String? = null,
)

/** Body of POST /device/commands/{id}/result. The server only accepts status done or failed. */
data class CommandAck(val status: String, val result: Map<String, Any?>) {
    companion object {
        fun done(result: Map<String, Any?> = emptyMap()) = CommandAck("done", result)
        fun failed(error: String, extra: Map<String, Any?> = emptyMap()) =
            CommandAck("failed", mapOf("error" to error) + extra)
    }
}

/** Holds the device token; toString never prints it. */
class PairedDevice(val deviceId: String, val deviceToken: String, val signingPublicKey: String? = null) {
    override fun toString(): String = "PairedDevice(deviceId=$deviceId, deviceToken=<redacted>)"
}

sealed class PairOutcome {
    data class Paired(val device: PairedDevice) : PairOutcome()
    /** 400 INVALID_PAIRING_CODE or other 4xx: code wrong, used or expired. */
    data class Rejected(val httpCode: Int, val errorCode: String?) : PairOutcome()
    object RateLimited : PairOutcome()
    object NetworkError : PairOutcome()
}

sealed class PollOutcome {
    data class Commands(val items: List<DeviceCommand>) : PollOutcome()
    object Unauthorized : PollOutcome()
    object Error : PollOutcome()
}

sealed class ResultOutcome {
    object Ok : ResultOutcome()
    object Unauthorized : ResultOutcome()
    /** 404 or 409: command expired or is not awaiting a result. Retrying will not help. */
    object Gone : ResultOutcome()
    object Error : ResultOutcome()
}
