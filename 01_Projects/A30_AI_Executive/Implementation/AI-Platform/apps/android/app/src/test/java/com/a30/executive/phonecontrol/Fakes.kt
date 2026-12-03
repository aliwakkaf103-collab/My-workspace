package com.a30.executive.phonecontrol

import java.io.IOException

class FakeTransport(private val responses: ArrayDeque<Any>) : HttpTransport {
    val requests = mutableListOf<HttpRequest>()
    constructor(vararg r: Any) : this(ArrayDeque(r.toList()))

    override fun execute(request: HttpRequest): HttpResponse {
        requests.add(request)
        return when (val next = responses.removeFirstOrNull() ?: HttpResponse(500, "")) {
            is IOException -> throw next
            is HttpResponse -> next
            else -> error("bad fake")
        }
    }
}

class FakeStore(var tok: String? = "dvt.tenant.secret") : DeviceTokenStore {
    var saved: PairedDevice? = null
    var cleared = false
    override fun token() = tok
    override fun deviceId() = "dev"
    override fun save(device: PairedDevice) { saved = device; tok = device.deviceToken }
    override fun clear() { cleared = true; tok = null }
}

class FakeActions(var appExists: Boolean = true, var notifOk: Boolean = true, var flash: Boolean = true) : DeviceActions {
    val calls = mutableListOf<String>()
    override fun openApp(packageName: String): Boolean { calls.add("open:$packageName"); return appExists }
    override fun showNotification(title: String, text: String): Boolean { calls.add("notify:$title|$text"); return notifOk }
    override fun setTorch(on: Boolean): Boolean { calls.add("torch:$on"); return flash }
}

fun ok(body: String) = HttpResponse(200, body)
fun pollBody(vararg items: String) = """{"data":{"items":[${items.joinToString(",")}]},"meta":{"request_id":"r","schema_version":"1"}}"""
fun cmdJson(id: String, kind: String, payload: String = "{}") = """{"id":"$id","kind":"$kind","payload":$payload,"status":"delivered"}"""
