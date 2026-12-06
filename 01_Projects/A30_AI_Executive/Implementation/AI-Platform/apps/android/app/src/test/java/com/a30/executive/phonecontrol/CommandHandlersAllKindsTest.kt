package com.a30.executive.phonecontrol

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * One place that walks all 22 kinds the server allowlist knows
 * (apps/api/app/device_command_policy.py COMMAND_ALLOWLIST). Seven are executed on the phone;
 * the other ten (sensitive or not implemented) must be refused and must never reach DeviceActions.
 * tests/unit/test_android_command_handlers_parity.py keeps these lists equal to the server and Models.kt.
 */
class CommandHandlersAllKindsTest {

    /** Records every call; each behaviour can be switched to fail or throw. */
    private class Recorder : DeviceActions {
        val calls = mutableListOf<String>()
        var result = true
        var boom = false
        private fun hit(s: String): Boolean {
            calls.add(s)
            if (boom) throw IllegalStateException("private-detail-xyz")
            return result
        }
        override fun openApp(packageName: String) = hit("open:$packageName")
        override fun showNotification(title: String, text: String) = hit("notify:$title|$text")
        override fun setTorch(on: Boolean) = hit("torch:$on")
        override fun vibrate(ms: Int) = hit("vibrate:$ms")
        override fun setClipboard(text: String) = hit("clip:${text.length}")
        override fun openUrl(url: String) = hit("url:$url")
        override fun ring(seconds: Int) = hit("ring:$seconds")
    }

    private val serverKinds = listOf(
        "device.ping", "device.sync", "device.locate", "notifications.read",
        "messages.read", "messages.send", "calls.place", "calls.end",
        "payments.initiate", "payments.status",
        "device.open_app", "device.notify", "device.torch",
        "device.vibrate", "device.clipboard_set", "device.open_url", "device.ring",
        "device.ui_read", "device.ui_tap", "device.ui_type", "device.ui_key", "device.ui_scroll",
    )
    private val executedKinds = listOf(
        "device.open_app", "device.notify", "device.torch",
        "device.vibrate", "device.clipboard_set", "device.open_url", "device.ring",
    )
    private val refusedKinds = serverKinds - executedKinds.toSet() - DeviceKinds.UI_KINDS

    private fun run(rec: Recorder, kind: String, payload: Map<String, Any?>) =
        SafeCommandExecutor(rec).execute(DeviceCommand("cmd-1", kind, payload))

    /** kind -> (valid payload, exact action call expected) */
    private val happy: Map<String, Pair<Map<String, Any?>, String>> = mapOf(
        "device.open_app" to (mapOf("package" to "com.android.chrome") to "open:com.android.chrome"),
        "device.notify" to (mapOf("title" to "Hi", "text" to "hello") to "notify:Hi|hello"),
        "device.torch" to (mapOf("on" to true) to "torch:true"),
        "device.vibrate" to (mapOf("ms" to 750) to "vibrate:750"),
        "device.clipboard_set" to (mapOf("text" to "abc") to "clip:3"),
        "device.open_url" to (mapOf("url" to "https://example.com/x?y=1") to "url:https://example.com/x?y=1"),
        "device.ring" to (mapOf("seconds" to 7) to "ring:7"),
    )

    /** What the phone says when the OS-level action reports failure. */
    private val failureCode = mapOf(
        "device.open_app" to "app_not_found",
        "device.notify" to "notifications_disabled",
        "device.torch" to "no_flash_unit",
        "device.vibrate" to "no_vibrator",
        "device.clipboard_set" to "clipboard_unavailable",
        "device.open_url" to "no_app_for_url",
        "device.ring" to "cannot_ring",
    )

    private val invalid: Map<String, List<Map<String, Any?>>> = mapOf(
        "device.open_app" to listOf(emptyMap(), mapOf("package" to ""), mapOf("package" to "chrome"), mapOf("package" to 5), mapOf("package" to "com.x; rm")),
        "device.notify" to listOf(emptyMap(), mapOf("text" to " "), mapOf("text" to "x".repeat(301)), mapOf("text" to "ok", "title" to "t".repeat(81))),
        "device.torch" to listOf(emptyMap(), mapOf("on" to "true"), mapOf("on" to 1), mapOf("on" to null)),
        "device.vibrate" to listOf(emptyMap(), mapOf("ms" to 0), mapOf("ms" to -1), mapOf("ms" to 2001), mapOf("ms" to 1.5), mapOf("ms" to "5"), mapOf("ms" to true)),
        "device.clipboard_set" to listOf(emptyMap(), mapOf("text" to ""), mapOf("text" to "   "), mapOf("text" to "x".repeat(301)), mapOf("text" to 7)),
        "device.open_url" to listOf(
            emptyMap(), mapOf("url" to ""), mapOf("url" to "http://example.com"), mapOf("url" to "javascript:alert(1)"),
            mapOf("url" to "intent://x#Intent;end"), mapOf("url" to "file:///sdcard/a"), mapOf("url" to "https://u:p@example.com"),
            mapOf("url" to "https://"), mapOf("url" to "https://exa mple.com"), mapOf("url" to 9),
        ),
        "device.ring" to listOf(mapOf("seconds" to 0), mapOf("seconds" to 21), mapOf("seconds" to -2), mapOf("seconds" to "5"), mapOf("seconds" to true), mapOf("seconds" to 2.5)),
    )

    @Test fun the_lists_cover_22_kinds_split_7_ui_5_and_10() {
        assertEquals(22, serverKinds.size)
        assertEquals(22, serverKinds.toSet().size)
        assertEquals(5, DeviceKinds.UI_KINDS.size)
        assertEquals(7, executedKinds.size)
        assertEquals(10, refusedKinds.size)
        assertEquals(executedKinds.toSet(), DeviceKinds.SUPPORTED)
        assertEquals(executedKinds.toSet(), happy.keys)
        assertEquals(executedKinds.toSet(), failureCode.keys)
        assertEquals(executedKinds.toSet(), invalid.keys)
    }

    @Test fun every_executed_kind_runs_its_action_once_and_acks_done() {
        for ((kind, spec) in happy) {
            val rec = Recorder()
            val ack = run(rec, kind, spec.first)
            assertEquals(kind, "done", ack.status)
            assertEquals(kind, listOf(spec.second), rec.calls)
        }
    }

    @Test fun every_executed_kind_rejects_bad_payloads_without_touching_the_phone() {
        for ((kind, payloads) in invalid) {
            for (p in payloads) {
                val rec = Recorder()
                val ack = run(rec, kind, p)
                assertEquals("$kind $p", "failed", ack.status)
                assertEquals("$kind $p", "invalid_payload", ack.result["error"])
                assertTrue("$kind $p must not call the action", rec.calls.isEmpty())
            }
        }
    }

    @Test fun every_executed_kind_reports_a_specific_error_when_the_action_says_no() {
        for ((kind, spec) in happy) {
            val rec = Recorder().apply { result = false }
            val ack = run(rec, kind, spec.first)
            assertEquals(kind, "failed", ack.status)
            assertEquals(kind, failureCode[kind], ack.result["error"])
        }
    }

    @Test fun every_executed_kind_contains_exceptions_and_leaks_no_detail() {
        for ((kind, spec) in happy) {
            val rec = Recorder().apply { boom = true }
            val ack = run(rec, kind, spec.first)
            assertEquals(kind, "failed", ack.status)
            assertEquals(kind, "execution_failed", ack.result["error"])
            assertFalse(kind, ack.result.values.any { it.toString().contains("private-detail-xyz") })
        }
    }

    @Test fun the_ten_refused_kinds_are_refused_even_with_plausible_payloads() {
        val plausible = mapOf(
            "package" to "com.x.y", "text" to "hi", "on" to true, "ms" to 100, "url" to "https://example.com",
            "number" to "+10000000000", "to" to "+10000000000", "body" to "hi", "amount" to 5,
        )
        for (kind in refusedKinds) {
            val rec = Recorder()
            val ack = run(rec, kind, plausible)
            assertEquals(kind, "failed", ack.status)
            assertEquals(kind, DeviceKinds.REFUSED_NOT_SUPPORTED, ack.result["error"])
            assertEquals(kind, kind, ack.result["kind"])
            assertTrue("$kind must never reach the phone", rec.calls.isEmpty())
        }
    }

    @Test fun kind_matching_is_exact_so_case_and_spacing_tricks_are_refused() {
        for (kind in listOf("DEVICE.TORCH", " device.torch", "device.torch ", "device.torch\n", "device.torch.", "device.torchx", "Device.Ring")) {
            val rec = Recorder()
            val ack = run(rec, kind, mapOf("on" to true, "seconds" to 5))
            assertEquals(kind, DeviceKinds.REFUSED_NOT_SUPPORTED, ack.result["error"])
            assertTrue(rec.calls.isEmpty())
        }
    }

    @Test fun an_overlong_unknown_kind_is_truncated_in_the_ack() {
        val ack = run(Recorder(), "x".repeat(500), emptyMap())
        assertEquals(40, (ack.result["kind"] as String).length)
    }

    @Test fun whole_number_payloads_accept_json_doubles_that_are_whole() {
        // Gson hands numbers back as Double, so 2000.0 and 20.0 must work and 20.5 must not.
        val rec = Recorder()
        assertEquals("done", run(rec, "device.vibrate", mapOf("ms" to 2000.0)).status)
        assertEquals("done", run(rec, "device.ring", mapOf("seconds" to 20.0)).status)
        assertEquals("failed", run(rec, "device.ring", mapOf("seconds" to 20.5)).status)
        assertEquals(listOf("vibrate:2000", "ring:20"), rec.calls)
    }

    @Test fun ring_defaults_to_20_seconds_and_clipboard_is_never_echoed() {
        val rec = Recorder()
        val ring = run(rec, "device.ring", emptyMap())
        assertEquals("done", ring.status)
        assertEquals(listOf("ring:20"), rec.calls)
        val clip = run(Recorder(), "device.clipboard_set", mapOf("text" to "one-time-code-4711"))
        assertFalse(clip.result.values.any { it.toString().contains("4711") })
    }

    @Test fun https_url_helper_boundaries() {
        assertTrue(SafeCommandExecutor.isSafeHttpsUrl("HTTPS://Example.com"))
        assertTrue(SafeCommandExecutor.isSafeHttpsUrl("https://a.b-c.example:8443/p?q#f"))
        assertFalse(SafeCommandExecutor.isSafeHttpsUrl("https://a.com@evil.com"))
        assertFalse(SafeCommandExecutor.isSafeHttpsUrl("https://:443"))
        assertFalse(SafeCommandExecutor.isSafeHttpsUrl("https://" + "a".repeat(1993)))
        assertTrue(SafeCommandExecutor.isSafeHttpsUrl("https://" + "a".repeat(1992)))
    }
}
