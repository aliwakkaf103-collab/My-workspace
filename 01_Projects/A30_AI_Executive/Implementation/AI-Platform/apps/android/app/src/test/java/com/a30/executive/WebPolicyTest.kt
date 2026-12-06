package com.a30.executive

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class WebPolicyTest {
    @Test fun siteAndApiStayInApp() {
        assertTrue(WebPolicy.isInApp("https://a30-ai-executive.pages.dev/"))
        assertTrue(WebPolicy.isInApp("https://a30-ai-executive.pages.dev/tasks?x=1"))
        assertTrue(WebPolicy.isInApp("https://a30-ai-executive.pages.dev/api/v1/export"))
        assertTrue(WebPolicy.isInApp("blob:https://a30-ai-executive.pages.dev/abc"))
    }
    @Test fun othersLeaveTheApp() {
        assertFalse(WebPolicy.isInApp("https://evil.example/a30-ai-executive.pages.dev"))
        assertFalse(WebPolicy.isInApp("https://a30-ai-executive.pages.dev.evil.example/"))
        assertFalse(WebPolicy.isInApp("http://a30-ai-executive.pages.dev/"))
        assertFalse(WebPolicy.isInApp("intent://x"))
        assertFalse(WebPolicy.isInApp(null))
    }
    @Test fun redactUrlDropsQueryAndFragment() {
        assertEquals("https://a30-ai-executive.pages.dev/reset", WebPolicy.redactUrl("https://a30-ai-executive.pages.dev/reset?token=abc#x"))
        assertEquals("https://a.example/p", WebPolicy.redactUrl("https://a.example/p#frag?x"))
        assertEquals("", WebPolicy.redactUrl(null))
    }
    @Test fun googleAuthIsExternal() {
        assertTrue(WebPolicy.isExternalAuth("https://accounts.google.com/o/oauth2/v2/auth"))
        assertFalse(WebPolicy.isExternalAuth("https://a30-ai-executive.pages.dev/"))
    }
    @Test fun versionAndFileNames() {
        assertEquals("v2.1.0 (3)", WebPolicy.versionLabel("2.1.0", 3))
        assertEquals("export.json", WebPolicy.safeFileName("a/b/export", "application/json"))
        assertEquals("my_file.csv", WebPolicy.safeFileName("my file.csv", null))
        assertEquals("download", WebPolicy.safeFileName("", null))
    }
    @Test fun buildConfigPointsAtSite() {
        assertEquals("https://a30-ai-executive.pages.dev/", BuildConfig.WEB_URL)
        assertEquals("2.1.0", BuildConfig.VERSION_NAME)
    }
    @Test fun blobScriptEscapes() {
        val js = WebHost.blobScript("blob:https://x/a'b", "text/plain", "n'a.txt")
        assertFalse(js.contains("a'b'"))
        assertTrue(js.contains("A30Android.save"))
    }
    @Test fun googleReturnLinkMapsToSite() {
        val t = "abcdEFGH1234_-xyzABCD1234"
        assertEquals("https://a30-ai-executive.pages.dev/?gt=$t", WebPolicy.googleReturnUrl("a30app://auth/google?gt=$t"))
        assertEquals("https://a30-ai-executive.pages.dev/?google_error=cancelled", WebPolicy.googleReturnUrl("a30app://auth/google?google_error=cancelled"))
    }
    @Test fun googleReturnLinkRejectsAnythingElse() {
        assertEquals(null, WebPolicy.googleReturnUrl(null))
        assertEquals(null, WebPolicy.googleReturnUrl("a30app://auth/google?gt=short"))
        assertEquals(null, WebPolicy.googleReturnUrl("a30app://auth/google?gt=abcdEFGH1234_-xyzABCD1234%0Aevil"))
        assertEquals(null, WebPolicy.googleReturnUrl("a30app://auth/google?google_error=%3Cscript%3E"))
        assertEquals(null, WebPolicy.googleReturnUrl("a30app://evil/google?gt=abcdEFGH1234_-xyzABCD1234"))
        assertEquals(null, WebPolicy.googleReturnUrl("https://a30-ai-executive.pages.dev/?gt=abcdEFGH1234_-xyzABCD1234"))
        assertEquals(null, WebPolicy.googleReturnUrl("a30app://auth/google"))
    }
    @Test fun lookAlikeGoogleHostsAreNotAuth() {
        assertFalse(WebPolicy.isExternalAuth("https://evilaccounts.google.com.evil.example/"))
        assertFalse(WebPolicy.isExternalAuth("https://notaccounts.google.com.example/"))
    }
}
