package com.a30.executive

import java.net.SocketTimeoutException
import java.net.UnknownHostException
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.ResponseBody.Companion.toResponseBody
import org.junit.Assert.assertTrue
import org.junit.Test
import retrofit2.HttpException
import retrofit2.Response

class NetworkErrorsTest {
    @Test fun timeoutMentionsWakingServer() {
        assertTrue(describeNetworkError(SocketTimeoutException("x")).contains("waking"))
    }
    @Test fun unknownHostMentionsDns() {
        assertTrue(describeNetworkError(UnknownHostException("h")).contains("DNS"))
    }
    @Test fun http401IsWrongPassword() {
        val r = Response.error<Any>(401, "{}".toResponseBody("application/json".toMediaType()))
        val m = describeNetworkError(HttpException(r))
        assertTrue(m.contains("Wrong email or password") && m.contains("401"))
    }
    @Test fun http502ArabicHasCode() {
        val r = Response.error<Any>(502, "".toResponseBody("application/json".toMediaType()))
        assertTrue(describeNetworkError(HttpException(r), "ar").contains("502"))
    }
    @Test fun defaultDebugUrlIsProd() {
        assertTrue(BuildConfig.API_BASE_URL.startsWith("https://a30-ai-platform-api.onrender.com/api/v1"))
    }
}
