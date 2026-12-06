package com.a30.executive

import java.net.URI

/** Pure URL rules for the WebView host, kept free of Android types so they are unit-testable. */
object WebPolicy {
    // The web app and the API (through the Pages proxy) share this origin.
    const val SITE_HOST = "a30-ai-executive.pages.dev"
    const val API_HOST = "a30-ai-executive.pages.dev"

    /** True when a navigation should stay inside the app WebView. */
    fun isInApp(url: String?): Boolean {
        if (url.isNullOrBlank()) return false
        if (url == "about:blank" || url.startsWith("blob:") || url.startsWith("data:")) return true
        val uri = runCatching { URI(url) }.getOrNull() ?: return false
        if (uri.scheme != "https") return false
        val host = uri.host?.lowercase() ?: return false
        return host == SITE_HOST || host == API_HOST
    }

    /** Google blocks sign-in inside embedded WebViews, so those pages open in the system browser. */
    fun isExternalAuth(url: String?): Boolean {
        val host = runCatching { URI(url ?: "").host }.getOrNull()?.lowercase() ?: return false
        return host == "accounts.google.com" || host.endsWith(".accounts.google.com")
    }

    /**
     * Maps the a30app://auth/google deep link (sent by the API after Google sign-in from the app) to the
     * site URL the WebView loads. Only a well-formed ticket (gt) or a known error code is forwarded; anything
     * else returns null. The ticket is useless without the nonce held by the WebView.
     */
    fun googleReturnUrl(link: String?): String? {
        if (link.isNullOrBlank()) return null
        val uri = runCatching { URI(link) }.getOrNull() ?: return null
        if (uri.scheme != "a30app" || uri.host != "auth" || uri.path != "/google") return null
        val params = (uri.rawQuery ?: "").split('&').filter { it.contains('=') }.associate { it.substringBefore('=') to it.substringAfter('=') }
        val base = "https://$SITE_HOST/"
        val ticket = params["gt"]
        if (ticket != null) return if (Regex("[A-Za-z0-9_-]{16,128}").matches(ticket)) "$base?gt=$ticket" else null
        val err = params["google_error"]
        if (err != null && err in GOOGLE_ERRORS) return "$base?google_error=$err"
        return null
    }

    private val GOOGLE_ERRORS = setOf("cancelled", "not_configured", "state", "exchange", "identity", "closed", "locked", "server")

    /** Drops the query and fragment so reset codes, OAuth state and ids never reach logcat. */
    fun redactUrl(url: String?): String = (url ?: "").substringBefore('#').substringBefore('?')

    fun versionLabel(name: String, code: Int): String = "v$name ($code)"

    fun extensionFor(mime: String?): String = when (mime?.lowercase()?.substringBefore(';')) {
        "application/json" -> ".json"
        "text/csv" -> ".csv"
        "text/plain" -> ".txt"
        "application/pdf" -> ".pdf"
        "text/markdown" -> ".md"
        "application/zip" -> ".zip"
        else -> ""
    }

    fun safeFileName(raw: String?, mime: String?): String {
        val base = (raw ?: "download").substringAfterLast('/').replace(Regex("[^A-Za-z0-9._\\-]"), "_").take(80).ifBlank { "download" }
        return if (base.contains('.')) base else base + extensionFor(mime)
    }
}
