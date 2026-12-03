package com.a30.executive.phonecontrol

import kotlinx.coroutines.runBlocking
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.IOException

class DevicePollerTest {
    private val base = "https://api.example.test/api/v1/"
    private val sleeps = mutableListOf<Long>()

    private fun poller(t: FakeTransport, store: FakeStore, actions: FakeActions = FakeActions(), cfg: PollerConfig = PollerConfig()) =
        DevicePoller(DeviceApiClient(base, t), store, SafeCommandExecutor(actions), cfg) { sleeps.add(it) }

    @Test fun interval_never_below_15s() {
        assertEquals(15_000L, PollerConfig(intervalMs = 1_000).effectiveIntervalMs)
        assertEquals(15_000L, PollerConfig(intervalMs = 0).effectiveIntervalMs)
        assertEquals(30_000L, PollerConfig(intervalMs = 30_000).effectiveIntervalMs)
        val t = FakeTransport(ok(pollBody()))
        val step = runBlocking { poller(t, FakeStore(), cfg = PollerConfig(intervalMs = 10)).pollOnce() }
        assertEquals(Step.Wait(15_000L), step)
    }

    @Test fun executes_supported_refuses_rest_and_acks_each_with_command_id() = runBlocking {
        val actions = FakeActions()
        val t = FakeTransport(
            ok(pollBody(cmdJson("a", "device.torch", """{"on":true}"""), cmdJson("b", "messages.send", """{"to":"x"}"""), cmdJson("c", "weird.kind"))),
            ok("{}"), ok("{}"), ok("{}"),
        )
        val step = poller(t, FakeStore(), actions).pollOnce()
        assertEquals(Step.Wait(15_000L), step)
        assertEquals(listOf("torch:true"), actions.calls)
        assertEquals(4, t.requests.size)
        assertTrue(t.requests[1].url.endsWith("/device/commands/a/result") && t.requests[1].body!!.contains("\"done\""))
        assertTrue(t.requests[2].url.endsWith("/device/commands/b/result") && t.requests[2].body!!.contains("refused:not_supported_on_device"))
        assertTrue(t.requests[3].url.endsWith("/device/commands/c/result") && t.requests[3].body!!.contains("\"failed\""))
        assertTrue(t.requests.drop(1).all { it.headers["Authorization"] == "Bearer dvt.tenant.secret" })
    }

    @Test fun same_command_id_never_executed_twice() = runBlocking {
        val actions = FakeActions()
        val one = cmdJson("a", "device.torch", """{"on":true}""")
        val t = FakeTransport(ok(pollBody(one)), ok("{}"), ok(pollBody(one)))
        val p = poller(t, FakeStore(), actions)
        p.pollOnce(); p.pollOnce()
        assertEquals(listOf("torch:true"), actions.calls)
        assertEquals(3, t.requests.size) // second poll, no second result post
    }

    @Test fun poll_401_clears_token_and_stops() = runBlocking {
        val store = FakeStore()
        val step = poller(FakeTransport(HttpResponse(401, "{}")), store).pollOnce()
        assertEquals(Step.Stop(StopReason.UNAUTHORIZED), step)
        assertTrue(store.cleared)
        assertNull(store.token())
    }

    @Test fun result_401_clears_token_and_stops() = runBlocking {
        val store = FakeStore()
        val t = FakeTransport(ok(pollBody(cmdJson("a", "device.torch", """{"on":true}"""))), HttpResponse(401, ""))
        assertEquals(Step.Stop(StopReason.UNAUTHORIZED), poller(t, store).pollOnce())
        assertTrue(store.cleared)
    }

    @Test fun not_paired_stops_without_any_request() = runBlocking {
        val t = FakeTransport()
        assertEquals(Step.Stop(StopReason.NOT_PAIRED), poller(t, FakeStore(tok = null)).pollOnce())
        assertEquals(0, t.requests.size)
    }

    @Test fun errors_back_off_exponentially_capped_and_reset_on_success() = runBlocking {
        val t = FakeTransport(IOException("x"), HttpResponse(500, ""), HttpResponse(503, ""), ok(pollBody()), IOException("x"))
        val p = poller(t, FakeStore(), cfg = PollerConfig(maxBackoffMs = 100_000L))
        assertEquals(Step.Wait(30_000L), p.pollOnce())
        assertEquals(Step.Wait(60_000L), p.pollOnce())
        assertEquals(Step.Wait(100_000L), p.pollOnce()) // 120s capped
        assertEquals(Step.Wait(15_000L), p.pollOnce())  // success resets
        assertEquals(Step.Wait(30_000L), p.pollOnce())
    }

    @Test fun result_post_retries_then_gives_up_without_stopping() = runBlocking {
        val t = FakeTransport(ok(pollBody(cmdJson("a", "device.torch", """{"on":true}"""))), HttpResponse(500, ""), IOException("x"), HttpResponse(500, ""))
        val step = poller(t, FakeStore()).pollOnce()
        assertEquals(Step.Wait(15_000L), step)
        assertEquals(4, t.requests.size) // 1 poll + 3 result attempts
        assertEquals(listOf(2_000L, 2_000L), sleeps)
    }

    @Test fun result_gone_is_not_retried() = runBlocking {
        val t = FakeTransport(ok(pollBody(cmdJson("a", "device.torch", """{"on":true}"""))), HttpResponse(409, ""))
        poller(t, FakeStore()).pollOnce()
        assertEquals(2, t.requests.size)
    }

    @Test fun run_loops_until_unauthorized() = runBlocking {
        val t = FakeTransport(ok(pollBody()), ok(pollBody()), HttpResponse(401, "{}"))
        val reason = poller(t, FakeStore()).run { true }
        assertEquals(StopReason.UNAUTHORIZED, reason)
        assertEquals(listOf(15_000L, 15_000L), sleeps)
    }
}
