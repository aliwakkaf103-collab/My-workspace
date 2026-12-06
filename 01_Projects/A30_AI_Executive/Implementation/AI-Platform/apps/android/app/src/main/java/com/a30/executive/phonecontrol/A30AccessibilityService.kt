package com.a30.executive.phonecontrol

import android.accessibilityservice.AccessibilityService
import android.os.Bundle
import android.view.accessibility.AccessibilityEvent
import android.view.accessibility.AccessibilityNodeInfo

/**
 * Optional service the owner turns on in Android Settings, Accessibility. It does nothing by itself:
 * it only runs the owner-approved device.ui_* commands (see docs/adr/0003-accessibility-in-app-control.md).
 */
class A30AccessibilityService : AccessibilityService() {
    override fun onServiceConnected() {
        instance = this
    }

    override fun onUnbind(intent: android.content.Intent?): Boolean {
        if (instance === this) instance = null
        return super.onUnbind(intent)
    }

    override fun onDestroy() {
        if (instance === this) instance = null
        super.onDestroy()
    }

    override fun onAccessibilityEvent(event: AccessibilityEvent?) { /* commands only; events are ignored */ }
    override fun onInterrupt() {}

    companion object {
        @Volatile var instance: A30AccessibilityService? = null
    }
}

/** Real screen actions on top of the accessibility service. Password fields are never read or typed into. */
class AndroidUiActions : UiActions {
    private fun svc() = A30AccessibilityService.instance

    override fun serviceEnabled() = svc() != null

    override fun foregroundPackage(): String? = svc()?.rootInActiveWindow?.packageName?.toString()

    override fun readScreen(maxChars: Int): String? {
        val root = svc()?.rootInActiveWindow ?: return null
        val sb = StringBuilder()
        collect(root, sb, maxChars, 0)
        return sb.toString().trim()
    }

    private fun collect(n: AccessibilityNodeInfo, sb: StringBuilder, max: Int, depth: Int) {
        if (sb.length >= max || depth > 40) return
        if (!n.isPassword && n.isVisibleToUser) {
            val t = (n.text ?: n.contentDescription)?.toString()?.trim()
            if (!t.isNullOrEmpty()) sb.append(t).append('\n')
        }
        for (i in 0 until n.childCount) n.getChild(i)?.let { collect(it, sb, max, depth + 1) }
    }

    override fun tapText(text: String): Boolean {
        val root = svc()?.rootInActiveWindow ?: return false
        val hits = root.findAccessibilityNodeInfosByText(text).filter {
            !it.isPassword && (it.text?.toString()?.trim().equals(text, true) || it.contentDescription?.toString()?.trim().equals(text, true))
        }
        for (h in hits) {
            var cur: AccessibilityNodeInfo? = h
            var hops = 0
            while (cur != null && hops < 6) {
                if (cur.isClickable && cur.isEnabled) return cur.performAction(AccessibilityNodeInfo.ACTION_CLICK)
                cur = cur.parent
                hops++
            }
        }
        return false
    }

    override fun typeText(text: String): Boolean {
        val node = svc()?.rootInActiveWindow?.findFocus(AccessibilityNodeInfo.FOCUS_INPUT) ?: return false
        if (node.isPassword || !node.isEditable) return false
        val args = Bundle().apply {
            putCharSequence(AccessibilityNodeInfo.ACTION_ARGUMENT_SET_TEXT_CHARSEQUENCE, (node.text?.toString().orEmpty()) + text)
        }
        return node.performAction(AccessibilityNodeInfo.ACTION_SET_TEXT, args)
    }

    override fun pressKey(key: String): Boolean {
        val s = svc() ?: return false
        return when (key) {
            "back" -> s.performGlobalAction(AccessibilityService.GLOBAL_ACTION_BACK)
            "home" -> s.performGlobalAction(AccessibilityService.GLOBAL_ACTION_HOME)
            "recents" -> s.performGlobalAction(AccessibilityService.GLOBAL_ACTION_RECENTS)
            else -> false
        }
    }

    override fun scroll(direction: String): Boolean {
        val root = svc()?.rootInActiveWindow ?: return false
        val node = findScrollable(root, 0) ?: return false
        val action = if (direction == "down") AccessibilityNodeInfo.ACTION_SCROLL_FORWARD else AccessibilityNodeInfo.ACTION_SCROLL_BACKWARD
        return node.performAction(action)
    }

    private fun findScrollable(n: AccessibilityNodeInfo, depth: Int): AccessibilityNodeInfo? {
        if (depth > 40) return null
        if (n.isScrollable) return n
        for (i in 0 until n.childCount) n.getChild(i)?.let { c -> findScrollable(c, depth + 1)?.let { return it } }
        return null
    }
}
