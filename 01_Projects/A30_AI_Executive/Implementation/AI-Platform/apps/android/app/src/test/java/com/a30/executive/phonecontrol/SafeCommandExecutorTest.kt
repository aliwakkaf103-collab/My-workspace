package com.a30.executive.phonecontrol

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class SafeCommandExecutorTest {
    private val actions = FakeActions()
    private val ex = SafeCommandExecutor(actions)

    private fun run(kind: String, payload: Map<String, Any?> = emptyMap()) = ex.execute(DeviceCommand("c1", kind, payload))

    @Test fun supported_set_is_exactly_three() {
        assertEquals(setOf("device.open_app", "device.notify", "device.torch"), DeviceKinds.SUPPORTED)
    }

    @Test fun sensitive_and_unknown_kinds_are_refused_and_never_executed() {
        for (kind in listOf("messages.send", "messages.read", "calls.place", "calls.end", "payments.initiate", "payments.status", "device.ping", "device.locate", "rm.everything", "")) {
            val ack = run(kind, mapOf("package" to "com.x.y", "text" to "hi", "on" to true))
            assertEquals("failed", ack.status)
            assertEquals("refused:not_supported_on_device", ack.result["error"])
        }
        assertTrue("no action may run", actions.calls.isEmpty())
    }

    @Test fun open_app_valid() {
        val ack = run(DeviceKinds.OPEN_APP, mapOf("package" to "com.android.chrome"))
        assertEquals("done", ack.status)
        assertEquals(listOf("open:com.android.chrome"), actions.calls)
    }

    @Test fun open_app_rejects_bad_package_without_calling_actions() {
        for (p in listOf("", "chrome", "com.x; rm", "../../etc", "com..x", "1com.x", "com.x y")) {
            assertEquals("invalid_payload", run(DeviceKinds.OPEN_APP, mapOf("package" to p)).result["error"])
        }
        assertEquals("invalid_payload", run(DeviceKinds.OPEN_APP, emptyMap()).result["error"])
        assertEquals("invalid_payload", run(DeviceKinds.OPEN_APP, mapOf("package" to 5)).result["error"])
        assertTrue(actions.calls.isEmpty())
    }

    @Test fun open_app_missing_app_fails() {
        actions.appExists = false
        assertEquals("app_not_found", run(DeviceKinds.OPEN_APP, mapOf("package" to "com.nope.app")).result["error"])
    }

    @Test fun notify_valid_default_title_and_limits() {
        assertEquals("done", run(DeviceKinds.NOTIFY, mapOf("title" to "T", "text" to "hello")).status)
        assertEquals("done", run(DeviceKinds.NOTIFY, mapOf("text" to "no title")).status)
        assertEquals(listOf("notify:T|hello", "notify:A30|no title"), actions.calls)
    }

    @Test fun notify_rejects_empty_or_oversize() {
        actions.calls.clear()
        assertEquals("invalid_payload", run(DeviceKinds.NOTIFY, mapOf("text" to "  ")).result["error"])
        assertEquals("invalid_payload", run(DeviceKinds.NOTIFY, mapOf("text" to "x".repeat(301))).result["error"])
        assertEquals("invalid_payload", run(DeviceKinds.NOTIFY, mapOf("title" to "t".repeat(81), "text" to "x")).result["error"])
        assertTrue(actions.calls.isEmpty())
    }

    @Test fun notify_disabled_reports_failure() {
        actions.notifOk = false
        assertEquals("notifications_disabled", run(DeviceKinds.NOTIFY, mapOf("text" to "x")).result["error"])
    }

    @Test fun torch_requires_boolean() {
        assertEquals("done", run(DeviceKinds.TORCH, mapOf("on" to true)).status)
        assertEquals("done", run(DeviceKinds.TORCH, mapOf("on" to false)).status)
        assertEquals("invalid_payload", run(DeviceKinds.TORCH, mapOf("on" to "true")).result["error"])
        assertEquals("invalid_payload", run(DeviceKinds.TORCH, emptyMap()).result["error"])
        assertEquals(listOf("torch:true", "torch:false"), actions.calls)
    }

    @Test fun torch_without_flash_fails_and_exceptions_are_contained() {
        actions.flash = false
        assertEquals("no_flash_unit", run(DeviceKinds.TORCH, mapOf("on" to true)).result["error"])
        val boom = SafeCommandExecutor(object : DeviceActions {
            override fun openApp(packageName: String): Boolean = throw IllegalStateException("secret detail")
            override fun showNotification(title: String, text: String): Boolean = true
            override fun setTorch(on: Boolean): Boolean = true
        })
        val ack = boom.execute(DeviceCommand("c", DeviceKinds.OPEN_APP, mapOf("package" to "com.a.b")))
        assertEquals("execution_failed", ack.result["error"])
        assertTrue(!ack.result.values.any { it.toString().contains("secret detail") })
    }
}
