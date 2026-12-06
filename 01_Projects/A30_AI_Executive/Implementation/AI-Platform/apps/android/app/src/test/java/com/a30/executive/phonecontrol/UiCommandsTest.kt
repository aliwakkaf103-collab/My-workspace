package com.a30.executive.phonecontrol

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class UiCommandsTest {
    private class FakeUi(var enabled: Boolean = true, var fg: String? = "com.whatsapp") : UiActions {
        val calls = mutableListOf<String>()
        var ok = true
        override fun serviceEnabled() = enabled
        override fun foregroundPackage() = fg
        override fun readScreen(maxChars: Int): String? { calls.add("read"); return "Hello\nWorld" }
        override fun tapText(text: String): Boolean { calls.add("tap:$text"); return ok }
        override fun typeText(text: String): Boolean { calls.add("type:${text.length}"); return ok }
        override fun pressKey(key: String): Boolean { calls.add("key:$key"); return ok }
        override fun scroll(direction: String): Boolean { calls.add("scroll:$direction"); return ok }
    }

    private fun run(ui: UiActions?, kind: String, payload: Map<String, Any?>) =
        SafeCommandExecutor(FakeActions(), ui).execute(DeviceCommand("c", kind, payload))

    @Test fun service_off_or_missing_refuses_everything() {
        for (ui in listOf<UiActions?>(null, FakeUi(enabled = false))) {
            assertEquals("accessibility_off", run(ui, DeviceKinds.UI_READ, emptyMap()).result["error"])
            assertEquals("accessibility_off", run(ui, DeviceKinds.UI_TAP, mapOf("text" to "Send")).result["error"])
        }
    }

    @Test fun happy_paths_run_once_and_ack_done() {
        val ui = FakeUi()
        assertEquals("done", run(ui, DeviceKinds.UI_READ, emptyMap()).status)
        assertEquals("done", run(ui, DeviceKinds.UI_TAP, mapOf("text" to "Send")).status)
        assertEquals("done", run(ui, DeviceKinds.UI_KEY, mapOf("key" to "back")).status)
        assertEquals("done", run(ui, DeviceKinds.UI_SCROLL, mapOf("direction" to "down")).status)
        assertEquals(listOf("read", "tap:Send", "key:back", "scroll:down"), ui.calls)
    }

    @Test fun read_returns_the_text_capped() {
        val ack = run(FakeUi(), DeviceKinds.UI_READ, emptyMap())
        assertEquals("Hello\nWorld", ack.result["text"])
        assertEquals("com.whatsapp", ack.result["package"])
    }

    @Test fun type_checks_the_foreground_app_and_never_echoes_text() {
        val ui = FakeUi()
        val ok = run(ui, DeviceKinds.UI_TYPE, mapOf("text" to "secret-note-4711", "package" to "com.whatsapp"))
        assertEquals("done", ok.status)
        assertFalse(ok.result.values.any { it.toString().contains("4711") })
        val wrong = run(ui, DeviceKinds.UI_TYPE, mapOf("text" to "x", "package" to "com.other.app"))
        assertEquals("wrong_app", wrong.result["error"])
        assertEquals(listOf("type:16"), ui.calls)
    }

    @Test fun block_list_apps_are_refused_but_back_and_home_still_work() {
        for (pkg in listOf("com.android.settings", "com.android.vending", "com.mybank.app", "com.google.android.apps.walletnfcrel", null)) {
            val ui = FakeUi(fg = pkg)
            assertEquals("blocked_app", run(ui, DeviceKinds.UI_READ, emptyMap()).result["error"])
            assertEquals("blocked_app", run(ui, DeviceKinds.UI_TAP, mapOf("text" to "OK")).result["error"])
            assertEquals("blocked_app", run(ui, DeviceKinds.UI_KEY, mapOf("key" to "recents")).result["error"])
            assertEquals("done", run(ui, DeviceKinds.UI_KEY, mapOf("key" to "home")).status)
        }
        assertFalse(UiBlockList.isBlocked("com.whatsapp"))
        assertTrue(UiBlockList.isBlocked(""))
    }

    @Test fun bad_payloads_never_touch_the_screen() {
        val ui = FakeUi()
        val bad = listOf(
            DeviceKinds.UI_READ to mapOf<String, Any?>("x" to 1),
            DeviceKinds.UI_TAP to emptyMap<String, Any?>(),
            DeviceKinds.UI_TAP to mapOf<String, Any?>("text" to "x".repeat(101)),
            DeviceKinds.UI_TYPE to mapOf<String, Any?>("text" to "hi"),
            DeviceKinds.UI_TYPE to mapOf<String, Any?>("text" to "hi", "package" to "bad pkg"),
            DeviceKinds.UI_KEY to mapOf<String, Any?>("key" to "power"),
            DeviceKinds.UI_SCROLL to mapOf<String, Any?>("direction" to "left"),
        )
        for ((k, p) in bad) assertEquals("$k $p", "invalid_payload", run(ui, k, p).result["error"])
        assertTrue(ui.calls.isEmpty())
    }

    @Test fun action_failures_get_specific_errors() {
        val ui = FakeUi().apply { ok = false }
        assertEquals("no_match", run(ui, DeviceKinds.UI_TAP, mapOf("text" to "Send")).result["error"])
        assertEquals("no_input_focus", run(ui, DeviceKinds.UI_TYPE, mapOf("text" to "a", "package" to "com.whatsapp")).result["error"])
        assertEquals("key_failed", run(ui, DeviceKinds.UI_KEY, mapOf("key" to "back")).result["error"])
        assertEquals("cannot_scroll", run(ui, DeviceKinds.UI_SCROLL, mapOf("direction" to "up")).result["error"])
    }
}
