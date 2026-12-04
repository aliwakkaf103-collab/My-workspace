package com.a30.executive

import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File
import javax.xml.parsers.DocumentBuilderFactory

/**
 * Guards the manifest entries the WebView wrapper depends on, so a future edit
 * cannot silently drop them. Runs on the JVM: unit tests execute with the
 * module directory as the working directory, so the manifest path is relative.
 */
class ManifestTest {

    private val manifest = DocumentBuilderFactory.newInstance()
        .newDocumentBuilder()
        .parse(File("src/main/AndroidManifest.xml"))

    private fun permissions(): List<Pair<String, String?>> {
        val nodes = manifest.getElementsByTagName("uses-permission")
        return (0 until nodes.length).map { i ->
            val a = nodes.item(i).attributes
            val name = a.getNamedItem("android:name")?.nodeValue ?: ""
            val maxSdk = a.getNamedItem("android:maxSdkVersion")?.nodeValue
            name to maxSdk
        }
    }

    @Test
    fun writeExternalStorageIsDeclaredForApi28AndBelow() {
        // minSdk is 26 and DownloadManager writes to public Downloads; without
        // this, non-blob downloads fail on API 26-28 (Galaxy A30 ships with 28).
        val entry = permissions().firstOrNull { it.first == "android.permission.WRITE_EXTERNAL_STORAGE" }
        assertTrue("WRITE_EXTERNAL_STORAGE missing from manifest", entry != null)
        assertTrue("WRITE_EXTERNAL_STORAGE must be capped with maxSdkVersion=28", entry?.second == "28")
    }

    @Test
    fun dangerousPermissionsStayMinimal() {
        val names = permissions().map { it.first }
        // No install-packages or broad storage access may creep in.
        assertTrue(names.none { it == "android.permission.REQUEST_INSTALL_PACKAGES" })
        assertTrue(names.none { it == "android.permission.MANAGE_EXTERNAL_STORAGE" })
    }
}
