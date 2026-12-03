package com.a30.executive.phonecontrol

import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import java.io.IOException
import java.util.concurrent.TimeUnit

data class HttpRequest(val method: String, val url: String, val headers: Map<String, String>, val body: String?)
data class HttpResponse(val code: Int, val body: String)

/** Blocking transport. Implementations throw IOException on network failure. Tests use a fake. */
fun interface HttpTransport {
    @Throws(IOException::class)
    fun execute(request: HttpRequest): HttpResponse
}

/**
 * Plain OkHttp client with NO interceptors: the user session interceptor and the analytics
 * interceptor must never see the device token.
 */
class OkHttpTransport(
    private val client: OkHttpClient = OkHttpClient.Builder()
        .connectTimeout(15, TimeUnit.SECONDS)
        .readTimeout(30, TimeUnit.SECONDS)
        .build(),
) : HttpTransport {
    override fun execute(request: HttpRequest): HttpResponse {
        val builder = Request.Builder().url(request.url)
        request.headers.forEach { (k, v) -> builder.header(k, v) }
        val body = request.body?.toRequestBody("application/json".toMediaType())
        builder.method(request.method, body)
        client.newCall(builder.build()).execute().use { res ->
            return HttpResponse(res.code, res.body?.string().orEmpty())
        }
    }
}
