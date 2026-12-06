package com.a30.executive.phonecontrol

import kotlinx.coroutines.runBlocking
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

/** Vectors were signed by apps/api/app/device_signing.py with the seed bytes 0..31. */
class CommandSignatureTest {
    private val pub = "A6EHv/POEL4dcN0Y50vAmWfk1jCbpQ1fHdyGZBJVMbg="
    private val created = "2026-12-06T10:00:00.123456Z"
    private val c1Payload =
        """{"title":"hi","text":"\u0645\u0631\u062d\u0628\u0627 \u00e9 \"q\" \\ \n \ud83d\ude00 \u007f","n":100,"f":1.5,"nested":{"b":[1,2,{"z":null,"a":true}]}}"""
    private val c1Sig = "V1ntqgv5Tw5jHbAOL00IsB4VwLi1Ak95lcrZVqYzErhUFBNF4tr82oLjdGst+B8+8SVmeuphWi9dOaC0Z6pHDg=="
    private val c2Sig = "FEAl2fYM6KB2ryQ7SAZ9GYT2gOB00eJESOa8t/YNfrCIgGADwcV5yhCGAP3sGF/rF+XAUK/qsOaAs4dECPXUDA=="

    private fun cmd(id: String, kind: String, payload: String, sig: String?, device: String = "d-1") =
        DeviceCommand(id, kind, emptyMap(), "t-1", device, created, sig, payload)

    @Test fun python_signed_vectors_verify_including_unicode_and_nested_payload() {
        assertTrue(CommandSignature.verify(pub, cmd("c1", "device.notify", c1Payload, c1Sig)))
        assertTrue(CommandSignature.verify(pub, cmd("c2", "device.notify", """{ "ms" : 250 }""", c2Sig)))
    }

    @Test fun any_change_fails() {
        assertFalse(CommandSignature.verify(pub, cmd("c2", "device.torch", """{"ms":250}""", c2Sig)))
        assertFalse(CommandSignature.verify(pub, cmd("c2", "device.notify", """{"ms":251}""", c2Sig)))
        assertFalse(CommandSignature.verify(pub, cmd("c2", "device.notify", """{"ms":250}""", c2Sig, device = "d-2")))
        assertFalse(CommandSignature.verify(pub, cmd("c3", "device.notify", """{"ms":250}""", c2Sig)))
        assertFalse(CommandSignature.verify(pub, cmd("c2", "device.notify", """{"ms":250}""", null)))
        assertFalse(CommandSignature.verify(pub, cmd("c2", "device.notify", """{"ms":250}""", "not-base64!!")))
        assertFalse(CommandSignature.verify("bad-key", cmd("c2", "device.notify", """{"ms":250}""", c2Sig)))
    }

    private class PinnedStore(private val key: String?) : DeviceTokenStore {
        override fun token() = "dvt.tenant.secret"
        override fun deviceId() = "d-1"
        override fun signingKey() = key
        override fun save(device: PairedDevice) = Unit
        override fun clear() = Unit
    }

    private fun item(id: String, kind: String, payload: String, sig: String?) =
        """{"id":"$id","kind":"$kind","payload":$payload,"tenant_id":"t-1","device_id":"d-1","created_at":"$created"${if (sig != null) ""","signature":"$sig"""" else ""}}"""

    @Test fun pinned_key_runs_only_verified_commands() = runBlocking {
        val actions = FakeActions()
        val t = FakeTransport(
            ok(pollBody(item("c1", "device.notify", c1Payload, c1Sig), item("x", "device.torch", """{"on":true}""", null))),
            ok("{}"), ok("{}"),
        )
        DevicePoller(DeviceApiClient("https://api.example.test/api/v1/", t), PinnedStore(pub), SafeCommandExecutor(actions), PollerConfig()) { }.pollOnce()
        assertEquals(1, actions.calls.size)
        assertTrue(actions.calls[0].startsWith("notify:hi|"))
        assertTrue(t.requests[2].url.endsWith("/device/commands/x/result") && t.requests[2].body!!.contains("refused:bad_signature"))
    }

    @Test fun no_pinned_key_keeps_old_behaviour() = runBlocking {
        val actions = FakeActions()
        val t = FakeTransport(ok(pollBody(cmdJson("a", "device.torch", """{"on":true}"""))), ok("{}"))
        DevicePoller(DeviceApiClient("https://api.example.test/api/v1/", t), PinnedStore(null), SafeCommandExecutor(actions), PollerConfig()) { }.pollOnce()
        assertEquals(listOf("torch:true"), actions.calls)
    }

    @Test fun pairing_reply_carries_the_public_key() {
        val body = """{"data":{"device_id":"d-1","device_token":"dvt.t.s","signing_public_key":"$pub"}}"""
        val out = DeviceApiClient("https://api.example.test/api/v1/", FakeTransport(ok(body))).pair("sign-ws", "123456")
        assertEquals(pub, (out as PairOutcome.Paired).device.signingPublicKey)
    }
}
