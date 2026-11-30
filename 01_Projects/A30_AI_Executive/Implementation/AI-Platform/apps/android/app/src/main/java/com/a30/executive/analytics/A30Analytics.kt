package com.a30.executive.analytics

import android.content.Context
import android.os.Handler
import android.os.Looper
import com.a30.executive.BuildConfig
import com.posthog.PostHog
import com.posthog.android.PostHogAndroid
import com.posthog.android.PostHogAndroidConfig
import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL
import java.util.concurrent.atomic.AtomicBoolean

object A30Analytics {
    private val started = AtomicBoolean(false)
    @Volatile private var ready = false
    @Volatile private var pendingDistinctId: String? = null
    @Volatile private var resetPending = false

    fun initialize(context: Context) {
        if (!started.compareAndSet(false, true)) return
        val appContext = context.applicationContext

        Thread {
            val config = fetchConfiguration()
            if (config == null) return@Thread

            Handler(Looper.getMainLooper()).post {
                try {
                    val apiHost = runCatching { URL(BuildConfig.API_BASE_URL).host }.getOrNull()
                    val sdkConfig = PostHogAndroidConfig(config.first, host = config.second).apply {
                        tracingHeaders = listOfNotNull(apiHost).distinct()
                        errorTrackingConfig.autoCapture = true
                    }
                    PostHogAndroid.setup(appContext, sdkConfig)
                    ready = true

                    if (resetPending) {
                        PostHog.reset()
                        resetPending = false
                        pendingDistinctId = null
                    } else {
                        pendingDistinctId?.let { PostHog.identify(it) }
                        pendingDistinctId = null
                    }
                } catch (_: Exception) {
                    ready = false
                }
            }
        }.start()
    }

    fun identifyUser(distinctId: String) {
        if (distinctId.isBlank()) return
        if (ready) PostHog.identify(distinctId) else {
            pendingDistinctId = distinctId
            resetPending = false
        }
    }

    fun reset() {
        if (ready) PostHog.reset() else {
            pendingDistinctId = null
            resetPending = true
        }
    }

    fun capture(event: String, properties: Map<String, Any> = emptyMap()) {
        if (ready) PostHog.capture(event, properties = properties)
    }

    private fun fetchConfiguration(): Pair<String, String>? {
        val endpoint = BuildConfig.API_BASE_URL.trimEnd('/') + "/analytics/config"
        repeat(6) { attempt ->
            var connection: HttpURLConnection? = null
            try {
                connection = URL(endpoint).openConnection() as HttpURLConnection
                connection.requestMethod = "GET"
                connection.connectTimeout = 3000
                connection.readTimeout = 3000
                connection.setRequestProperty("Accept", "application/json")

                if (connection.responseCode == HttpURLConnection.HTTP_OK) {
                    val body = connection.inputStream.bufferedReader().use { it.readText() }
                    val data = JSONObject(body).optJSONObject("data") ?: return null
                    if (data.optBoolean("enabled")) {
                        val token = data.optString("project_token").trim()
                        val host = data.optString("host", "https://us.i.posthog.com").trim()
                        if (token.isNotEmpty() && host.startsWith("https://")) return token to host
                    }
                    return null
                }
            } catch (_: Exception) {
                // Analytics is optional; API availability must never block the app.
            } finally {
                connection?.disconnect()
            }
            if (attempt < 5) Thread.sleep(2000)
        }
        return null
    }
}
