package com.a30.executive.phonecontrol

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Test

class DeviceTokenHandlingTest {
    @Test fun token_is_only_in_authorization_header_never_in_url_or_body() {
        val secret = "dvt.tenant.SUPERSECRET"
        val t = FakeTransport(ok(pollBody()), ok("{}"))
        val api = DeviceApiClient("https://h/api/v1/", t)
        api.pollCommands(secret)
        api.postResult(secret, "c1", CommandAck.done())
        for (r in t.requests) {
            assertFalse(r.url.contains("SUPERSECRET"))
            assertFalse((r.body ?: "").contains("SUPERSECRET"))
            assertEquals("Bearer $secret", r.headers["Authorization"])
        }
    }

    @Test fun paired_device_toString_is_redacted() {
        assertFalse(PairedDevice("d", "dvt.t.SECRET").toString().contains("SECRET"))
    }

    @Test fun store_roundtrip_and_clear() {
        val s = FakeStore(tok = null)
        assertNull(s.token())
        s.save(PairedDevice("d1", "dvt.t.x"))
        assertEquals("dvt.t.x", s.token())
        s.clear()
        assertNull(s.token())
    }
}
