package com.a30.executive

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class WebPolicyTest {
    @Test fun siteAndApiStayInApp() {
        assertTrue(WebPolicy.isInApp("https://ai-platform-0f4e.onrender.com/"))
        assertTrue(WebPolicy.isInApp("https://ai-platform-0f4e.onrender.com/tasks?x=1"))
        assertTrue(WebPolicy.isInApp("https://a30-ai-platform-api.onrender.com/api/v1/export"))
        assertTrue(WebPolicy.isInApp("blob:https://ai-platform-0f4e.onrender.com/abc"))
    }
    @Test fun othersLeaveTheApp() {
        assertFalse(WebPolicy.isInApp("https://evil.example/ai-platform-0f4e.onrender.com"))
        assertFalse(WebPolicy.isInApp("https://ai-platform-0f4e.onrender.com.evil.example/"))
        assertFalse(WebPolicy.isInApp("http://ai-platform-0f4e.onrender.com/"))
        assertFalse(WebPolicy.isInApp("intent://x"))
        assertFalse(WebPolicy.isInApp(null))
    }
    @Test fun redactUrlDropsQueryAndFragment() {
        assertEquals("https://ai-platform-0f4e.onrender.com/reset", WebPolicy.redactUrl("https://ai-platform-0f4e.onrender.com/reset?token=abc#x"))
        assertEquals("https://a.example/p", WebPolicy.redactUrl("https://a.example/p#frag?x"))
        assertEquals("", WebPolicy.redactUrl(null))
    }
    @Test fun googleAuthIsExternal() {
        assertTrue(WebPolicy.isExternalAuth("https://accounts.google.com/o/oauth2/v2/auth"))
        assertFalse(WebPolicy.isExternalAuth("https://ai-platform-0f4e.onrender.com/"))
    }
    @Test fun versionAndFileNames() {
        assertEquals("v2.1.0 (3)", WebPolicy.versionLabel("2.1.0", 3))
        assertEquals("export.json", WebPolicy.safeFileName("a/b/export", "application/json"))
        assertEquals("my_file.csv", WebPolicy.safeFileName("my file.csv", null))
        assertEquals("download", WebPolicy.safeFileName("", null))
    }
    @Test fun buildConfigPointsAtSite() {
        assertEquals("https://ai-platform-0f4e.onrender.com/", BuildConfig.WEB_URL)
        assertEquals("2.1.0", BuildConfig.VERSION_NAME)
    }
    @Test fun blobScriptEscapes() {
        val js = WebHost.blobScript("blob:https://x/a'b", "text/plain", "n'a.txt")
        assertFalse(js.contains("a'b'"))
        assertTrue(js.contains("A30Android.save"))
    }
}
