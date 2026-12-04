package com.a30.executive

import androidx.test.core.app.ActivityScenario
import androidx.test.espresso.web.assertion.WebViewAssertions.webMatches
import androidx.test.espresso.web.sugar.Web.onWebView
import androidx.test.espresso.web.webdriver.DriverAtoms.findElement
import androidx.test.espresso.web.webdriver.DriverAtoms.getText
import androidx.test.espresso.web.webdriver.DriverAtoms.webClick
import androidx.test.espresso.web.webdriver.DriverAtoms.webKeys
import androidx.test.espresso.web.webdriver.Locator
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import org.hamcrest.CoreMatchers.notNullValue
import org.junit.Assume.assumeTrue
import org.junit.Test
import org.junit.runner.RunWith
import java.net.HttpURLConnection
import java.net.URL

/**
 * Logs in through the real WebView UI and verifies a logged-in screen renders.
 *
 * Credentials come from instrumentation arguments, never from the repo:
 *   adb shell am instrument -w -e a30Email "$A30_QA_EMAIL" -e a30Password "$A30_QA_PASSWORD" ...
 *   gcloud firebase test android run ... --environment-variables a30Email=...,a30Password=...
 *
 * Without both arguments the test skips (Assume), so secret-less CI stays green.
 * Use a dedicated QA account; this drives whatever WEB_URL the build points at.
 * Needs a debug build: espresso-web requires WebView debugging, which WebHost
 * enables only for BuildConfig.DEBUG.
 */
@RunWith(AndroidJUnit4::class)
class WebLoginTest {

    private fun arg(name: String): String? =
        InstrumentationRegistry.getArguments().getString(name)?.takeIf { it.isNotBlank() }

    @Test
    fun emailPasswordLoginReachesLoggedInChrome() {
        val email = arg("a30Email")
        val password = arg("a30Password")
        assumeTrue("a30Email/a30Password instrumentation args not provided; skipping", email != null && password != null)

        // Best-effort warm-up: the free-tier web and API services sleep when idle,
        // and a cold start can otherwise eat most of the first wait's budget.
        prewarm(BuildConfig.WEB_URL)
        prewarm(BuildConfig.API_BASE_URL.trimEnd('/') + "/health")

        ActivityScenario.launch(MainActivity::class.java).use {
            // Wait for the login form (cold Render start can take tens of seconds).
            waitForElement(Locator.ID, "auth-email", timeoutMs = 150_000)

            onWebView()
                .withElement(findElement(Locator.ID, "auth-email"))
                .perform(webKeys(email))
                .withElement(findElement(Locator.ID, "auth-password"))
                .perform(webKeys(password))
                .withElement(findElement(Locator.XPATH, "//form//button[@type='submit']"))
                .perform(webClick())

            // Logged-in markers: the user menu and main content only render for an
            // authenticated session; waitForElement throws if they never appear.
            waitForElement(Locator.CSS_SELECTOR, "[data-testid='user-menu']", timeoutMs = 150_000)
            onWebView()
                .withElement(findElement(Locator.ID, "main-content"))
                .check(webMatches(getText(), notNullValue(String::class.java)))
        }
    }

    private fun prewarm(url: String, timeoutMs: Int = 20_000) {
        try {
            val conn = URL(url).openConnection() as HttpURLConnection
            conn.connectTimeout = timeoutMs
            conn.readTimeout = timeoutMs
            conn.instanceFollowRedirects = true
            conn.inputStream.use { it.readBytes() }
            conn.disconnect()
        } catch (t: Throwable) {
            // Best effort only: a failed warm-up just leaves the cold start to the waits.
        }
    }

    private fun waitForElement(locator: Locator, value: String, timeoutMs: Long) {
        val deadline = System.currentTimeMillis() + timeoutMs
        var lastError: Throwable? = null
        while (System.currentTimeMillis() < deadline) {
            try {
                onWebView()
                    .withElement(findElement(locator, value))
                    .check(webMatches(getText(), notNullValue(String::class.java)))
                return
            } catch (t: Throwable) {
                // Element absent or WebView still loading; retry until the deadline.
                lastError = t
            }
            Thread.sleep(1_000)
        }
        throw AssertionError("Timed out after ${timeoutMs}ms waiting for $locator=$value", lastError)
    }
}
