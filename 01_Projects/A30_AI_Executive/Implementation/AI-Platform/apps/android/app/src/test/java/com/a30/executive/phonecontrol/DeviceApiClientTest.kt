package com.a30.executive.phonecontrol

import com.google.gson.JsonParser
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.IOException

class DeviceApiClientTest {
    private val base = "https://api.example.test/api/v1/"

    @Test fun pair_success_uses_real_path_and_body_and_redacts_token() {
        val t = FakeTransport(ok("""{"data":{"device_id":"d-1","device_token":"dvt.t.abc","scope":"commands","token_type":"device"},"meta":{}}"""))
        val res = DeviceApiClient(base, t).pair(" acme ", " ABCD-EFGH ")
        res as PairOutcome.Paired
        assertEquals("dvt.t.abc", res.device.deviceToken)
        assertFalse(res.toString().contains("dvt.t.abc"))
        assertFalse(res.device.toString().contains("dvt.t.abc"))
        val r = t.requests.single()
        assertEquals("POST", r.method)
        assertEquals("https://api.example.test/api/v1/devices/pair", r.url)
        assertFalse("pair must not send auth", r.headers.containsKey("Authorization"))
        val body = JsonParser.parseString(r.body).asJsonObject
        assertEquals("acme", body["tenant_slug"].asString)
        assertEquals("ABCD-EFGH", body["code"].asString)
    }

    @Test fun pair_failure_modes() {
        assertEquals(PairOutcome.Rejected(400, "INVALID_PAIRING_CODE"), DeviceApiClient(base, FakeTransport(HttpResponse(400, """{"error":{"code":"INVALID_PAIRING_CODE","message":"x"}}"""))).pair("a", "b"))
        assertEquals(PairOutcome.RateLimited, DeviceApiClient(base, FakeTransport(HttpResponse(429, "{}"))).pair("a", "b"))
        assertEquals(PairOutcome.NetworkError, DeviceApiClient(base, FakeTransport(IOException("down"))).pair("a", "b"))
        // 200 without a dvt token is not accepted
        assertTrue(DeviceApiClient(base, FakeTransport(ok("""{"data":{"device_id":"d","device_token":"jwt.x.y"}}"""))).pair("a", "b") is PairOutcome.Rejected)
        assertTrue(DeviceApiClient(base, FakeTransport(ok("not json"))).pair("a", "b") is PairOutcome.Rejected)
    }

    @Test fun base_url_without_trailing_slash_works() {
        val t = FakeTransport(ok(pollBody()))
        DeviceApiClient("https://h/api/v1", t).pollCommands("dvt.t.s")
        assertEquals("https://h/api/v1/device/commands", t.requests.single().url)
    }

    @Test fun poll_parses_items_and_sends_bearer() {
        val t = FakeTransport(ok(pollBody(cmdJson("1", "device.torch", """{"on":true}"""), cmdJson("2", "calls.place", """{"number":"1"}"""))))
        val res = DeviceApiClient(base, t).pollCommands("dvt.t.s") as PollOutcome.Commands
        assertEquals(listOf("1", "2"), res.items.map { it.id })
        assertEquals(true, res.items[0].payload["on"])
        assertEquals("Bearer dvt.t.s", t.requests.single().headers["Authorization"])
        assertEquals("GET", t.requests.single().method)
    }

    @Test fun poll_statuses() {
        assertEquals(PollOutcome.Unauthorized, DeviceApiClient(base, FakeTransport(HttpResponse(401, "{}"))).pollCommands("t"))
        assertEquals(PollOutcome.Error, DeviceApiClient(base, FakeTransport(HttpResponse(500, "{}"))).pollCommands("t"))
        assertEquals(PollOutcome.Error, DeviceApiClient(base, FakeTransport(IOException("x"))).pollCommands("t"))
        assertEquals(PollOutcome.Error, DeviceApiClient(base, FakeTransport(ok("garbage"))).pollCommands("t"))
    }

    @Test fun post_result_path_body_and_statuses() {
        val t = FakeTransport(ok("{}"), HttpResponse(401, ""), HttpResponse(404, ""), HttpResponse(409, ""), HttpResponse(502, ""), IOException("x"))
        val api = DeviceApiClient(base, t)
        val ack = CommandAck.failed(DeviceKinds.REFUSED_NOT_SUPPORTED)
        assertEquals(ResultOutcome.Ok, api.postResult("dvt.t.s", "cmd-9", ack))
        assertEquals(ResultOutcome.Unauthorized, api.postResult("t", "c", ack))
        assertEquals(ResultOutcome.Gone, api.postResult("t", "c", ack))
        assertEquals(ResultOutcome.Gone, api.postResult("t", "c", ack))
        assertEquals(ResultOutcome.Error, api.postResult("t", "c", ack))
        assertEquals(ResultOutcome.Error, api.postResult("t", "c", ack))
        val r = t.requests.first()
        assertEquals("https://api.example.test/api/v1/device/commands/cmd-9/result", r.url)
        val body = JsonParser.parseString(r.body).asJsonObject
        assertEquals("failed", body["status"].asString)
        assertEquals("refused:not_supported_on_device", body["result"].asJsonObject["error"].asString)
    }
}
