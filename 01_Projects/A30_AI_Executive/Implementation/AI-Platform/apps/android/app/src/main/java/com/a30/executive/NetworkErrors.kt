package com.a30.executive

import java.io.IOException
import java.net.SocketTimeoutException
import java.net.UnknownHostException
import javax.net.ssl.SSLException
import retrofit2.HttpException

/** Human-readable reason for a failed API call, never a bare "failed". */
fun describeNetworkError(e: Throwable, lang: String = "en"): String {
    val ar = lang == "ar"
    return when (e) {
        is HttpException -> {
            val code = e.code()
            val body = runCatching { e.response()?.errorBody()?.string() }.getOrNull().orEmpty()
            val api = Regex("\"message\"\\s*:\\s*\"([^\"]{1,120})\"").find(body)?.groupValues?.get(1)
            val reason = when (code) {
                401 -> if (ar) "البريد أو كلمة المرور غير صحيحة" else "Wrong email or password"
                429 -> if (ar) "محاولات كثيرة، انتظر قليلاً" else "Too many attempts, wait a bit"
                502, 503, 504 -> if (ar) "الخادم غير جاهز بعد، أعد المحاولة" else "Server not ready yet, try again"
                else -> api ?: (if (ar) "خطأ من الخادم" else "Server error")
            }
            "$reason (HTTP $code)"
        }
        is SocketTimeoutException ->
            if (ar) "انتهت المهلة. الخادم المجاني نائم، أعد المحاولة بعد دقيقة (timeout)" else "Timed out. The free server is waking up, try again in a minute (timeout)"
        is UnknownHostException ->
            if (ar) "لا يوجد اتصال بالإنترنت أو تعذر الوصول إلى الخادم (DNS)" else "No internet or server not reachable (DNS)"
        is SSLException ->
            if (ar) "فشل الاتصال الآمن (SSL): ${e.message ?: ""}" else "Secure connection failed (SSL): ${e.message ?: ""}"
        is IOException ->
            if (ar) "خطأ شبكة: ${e.message ?: e.javaClass.simpleName}" else "Network error: ${e.message ?: e.javaClass.simpleName}"
        else -> e.localizedMessage ?: e.javaClass.simpleName
    }
}
