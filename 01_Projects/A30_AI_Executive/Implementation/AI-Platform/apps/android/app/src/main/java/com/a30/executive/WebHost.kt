package com.a30.executive

import android.annotation.SuppressLint
import android.content.ContentValues
import android.content.Context
import android.graphics.Bitmap
import android.net.Uri
import android.os.Build
import android.os.Environment
import android.provider.MediaStore
import android.util.Base64
import android.webkit.CookieManager
import android.webkit.JavascriptInterface
import android.webkit.PermissionRequest
import android.webkit.ValueCallback
import android.webkit.WebChromeClient
import android.webkit.WebResourceError
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebSettings
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.Toast
import java.io.File

/** Callbacks the Activity provides so the WebView can reach Android-only features. */
interface WebHostCallbacks {
    fun onLoading(loading: Boolean, progress: Int)
    fun onError(message: String?)
    fun openExternal(url: String)
    fun chooseFile(callback: ValueCallback<Array<Uri>>, params: WebChromeClient.FileChooserParams): Boolean
    fun requestMic(request: PermissionRequest)
    fun download(url: String, userAgent: String?, contentDisposition: String?, mime: String?)
}

/** Receives a blob downloaded by page JavaScript and saves it to the Downloads folder. */
class DownloadBridge(private val context: Context) {
    @JavascriptInterface
    fun save(name: String?, mime: String?, base64: String?) {
        val bytes = runCatching { Base64.decode(base64 ?: "", Base64.DEFAULT) }.getOrNull()
        val fileName = WebPolicy.safeFileName(name, mime)
        val ok = bytes != null && bytes.isNotEmpty() && runCatching { write(fileName, mime ?: "application/octet-stream", bytes) }.getOrDefault(false)
        android.os.Handler(android.os.Looper.getMainLooper()).post {
            Toast.makeText(context, if (ok) "Saved to Downloads: $fileName" else "Download failed", Toast.LENGTH_LONG).show()
        }
    }

    private fun write(name: String, mime: String, bytes: ByteArray): Boolean {
        if (Build.VERSION.SDK_INT >= 29) {
            val values = ContentValues().apply {
                put(MediaStore.Downloads.DISPLAY_NAME, name)
                put(MediaStore.Downloads.MIME_TYPE, mime)
                put(MediaStore.Downloads.IS_PENDING, 1)
            }
            val resolver = context.contentResolver
            val uri = resolver.insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, values) ?: return false
            resolver.openOutputStream(uri)?.use { it.write(bytes) } ?: return false
            values.clear()
            values.put(MediaStore.Downloads.IS_PENDING, 0)
            resolver.update(uri, values, null, null)
            return true
        }
        val dir = context.getExternalFilesDir(Environment.DIRECTORY_DOWNLOADS) ?: return false
        File(dir, name).writeBytes(bytes)
        return true
    }
}

object WebHost {
    const val BRIDGE = "A30Android"

    /** JS that fetches a blob: URL inside the page and hands its bytes to the Android bridge. */
    fun blobScript(blobUrl: String, mime: String?, name: String?): String {
        val u = blobUrl.replace("\\", "\\\\").replace("'", "\\'")
        val m = (mime ?: "").replace("'", "")
        val n = (name ?: "").replace("\\", "").replace("'", "")
        return "(function(){fetch('$u').then(function(r){return r.blob();}).then(function(b){" +
            "var f=new FileReader();f.onloadend=function(){var s=String(f.result);" +
            "$BRIDGE.save('$n',('$m'||b.type),s.substring(s.indexOf(',')+1));};f.readAsDataURL(b);});})();"
    }

    @SuppressLint("SetJavaScriptEnabled", "JavascriptInterface")
    fun configure(web: WebView, cb: WebHostCallbacks, bridge: DownloadBridge) {
        val s = web.settings
        s.javaScriptEnabled = true
        s.domStorageEnabled = true
        s.databaseEnabled = true
        s.allowFileAccess = false
        s.allowContentAccess = false
        s.mediaPlaybackRequiresUserGesture = false
        s.mixedContentMode = WebSettings.MIXED_CONTENT_NEVER_ALLOW
        s.setSupportZoom(false)
        s.userAgentString = s.userAgentString + " A30AndroidApp/" + BuildConfig.VERSION_NAME
        val cm = CookieManager.getInstance()
        cm.setAcceptCookie(true)
        cm.setAcceptThirdPartyCookies(web, true)
        web.addJavascriptInterface(bridge, BRIDGE)
        web.setDownloadListener { url, ua, cd, mime, _ -> cb.download(url, ua, cd, mime) }
        web.webChromeClient = object : WebChromeClient() {
            override fun onProgressChanged(view: WebView?, newProgress: Int) {
                cb.onLoading(newProgress < 100, newProgress)
            }

            override fun onShowFileChooser(w: WebView?, callback: ValueCallback<Array<Uri>>, params: FileChooserParams): Boolean =
                cb.chooseFile(callback, params)

            override fun onPermissionRequest(request: PermissionRequest) = cb.requestMic(request)
        }
        web.webViewClient = object : WebViewClient() {
            override fun shouldOverrideUrlLoading(view: WebView, request: WebResourceRequest): Boolean {
                val url = request.url.toString()
                if (WebPolicy.isInApp(url)) return false
                cb.openExternal(url)
                return true
            }

            override fun onPageStarted(view: WebView?, url: String?, favicon: Bitmap?) {
                cb.onError(null)
                cb.onLoading(true, 0)
            }

            override fun onPageFinished(view: WebView?, url: String?) {
                CookieManager.getInstance().flush()
                cb.onLoading(false, 100)
            }

            override fun onReceivedError(view: WebView?, request: WebResourceRequest?, error: WebResourceError?) {
                if (request?.isForMainFrame == true) {
                    cb.onError("${error?.description ?: "Network error"} (${error?.errorCode ?: 0})")
                }
            }

            override fun onReceivedHttpError(view: WebView?, request: WebResourceRequest?, errorResponse: WebResourceResponse?) {
                if (request?.isForMainFrame == true && (errorResponse?.statusCode ?: 0) >= 500) {
                    cb.onError("Server error (HTTP ${errorResponse?.statusCode})")
                }
            }
        }
    }
}
