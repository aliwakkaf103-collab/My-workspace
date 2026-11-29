package com.a30.executive

import com.a30.executive.shizuku.ShizukuAdapter
import com.a30.executive.shizuku.ShizukuStatus
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Test

class AuthAndShizukuUnitTest {
    @Test
    fun shizuku_is_disabled_by_default_and_never_allows_arbitrary_commands() {
        val adapter = ShizukuAdapter()
        assertEquals(ShizukuStatus.DISABLED_BY_USER, adapter.checkStatus(userOptedIn = false))
        assertNull(adapter.previewAction("rm -rf /"))
        assertNotNull(adapter.previewAction("battery_status"))
    }
}
