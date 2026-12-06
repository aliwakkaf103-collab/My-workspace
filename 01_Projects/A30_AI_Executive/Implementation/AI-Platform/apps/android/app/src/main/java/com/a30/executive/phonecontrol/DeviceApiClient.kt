package com.a30.executive.phonecontrol

import com.google.gson.Gson
import com.google.gson.JsonObject
import com.google.gson.JsonParser
import java.io.IOException

/**
 * Endpoints (apps/api/app/device_pairing.py), all under the API base URL (ends with /api/v1/):
 *  POST devices/pair                      body {tenant_slug, code}      no auth
 *  GET  device/commands                   Authorization: Bearer dvt.*   data.items[]
 *  POST device/commands/{id}/result       body {status: done|failed, result: {}}
 * Responses use the {data, meta} envelope. The token is only ever put in the Authorization header.
 */
class DeviceApiClient(baseUrl: String, private val transport: HttpTransport) {
    private val base = if (baseUrl.endsWith("/")) baseUrl else "$baseUrl/"
    private val gson = Gson()

    fun pair(tenantSlug: String, code: String): PairOutcome {
        val body = JsonObject().apply {
            addProperty("tenant_slug", tenantSlug.trim())
            addProperty("code", code.trim())
        }
        val res = try {
            transport.execute(HttpRequest("POST", base + "devices/pair", jsonHeaders(null), gson.toJson(body)))
        } catch (_: IOException) {
            return PairOutcome.NetworkError
        }
        if (res.code == 429) return PairOutcome.RateLimited
        if (res.code != 200) return PairOutcome.Rejected(res.code, errorCode(res.body))
        val data = dataObject(res.body) ?: return PairOutcome.Rejected(res.code, null)
        val token = data.str("device_token")
        val deviceId = data.str("device_id")
        if (token == null || deviceId == null || !token.startsWith("dvt.")) return PairOutcome.Rejected(res.code, null)
        return PairOutcome.Paired(PairedDevice(deviceId, token, data.str("signing_public_key")))
    }

    fun pollCommands(deviceToken: String): PollOutcome {
        val res = try {
            transport.execute(HttpRequest("GET", base + "device/commands", jsonHeaders(deviceToken), null))
        } catch (_: IOException) {
            return PollOutcome.Error
        }
        if (res.code == 401) return PollOutcome.Unauthorized
        if (res.code != 200) return PollOutcome.Error
        val data = dataObject(res.body) ?: return PollOutcome.Error
        val arr = data.getAsJsonArray("items") ?: return PollOutcome.Error
        val items = ArrayList<DeviceCommand>()
        for (el in arr) {
            val o = el.takeIf { it.isJsonObject }?.asJsonObject ?: continue
            val id = o.str("id") ?: continue
            val kind = o.str("kind") ?: continue
            val payload: Map<String, Any?> = try {
                val p = o.get("payload")
                if (p != null && p.isJsonObject) {
                    @Suppress("UNCHECKED_CAST")
                    gson.fromJson(p, Map::class.java) as Map<String, Any?>
                } else emptyMap()
            } catch (_: Exception) {
                emptyMap()
            }
            val p = o.get("payload")
            items.add(
                DeviceCommand(
                    id, kind, payload,
                    tenantId = o.str("tenant_id"),
                    deviceId = o.str("device_id"),
                    createdAt = o.str("created_at"),
                    signature = o.str("signature"),
                    payloadJson = if (p != null && p.isJsonObject) p.toString() else null,
                ),
            )
        }
        return PollOutcome.Commands(items)
    }

    fun postResult(deviceToken: String, commandId: String, ack: CommandAck): ResultOutcome {
        val body = JsonObject().apply {
            addProperty("status", ack.status)
            add("result", gson.toJsonTree(ack.result))
        }
        val res = try {
            transport.execute(
                HttpRequest("POST", base + "device/commands/$commandId/result", jsonHeaders(deviceToken), gson.toJson(body)),
            )
        } catch (_: IOException) {
            return ResultOutcome.Error
        }
        return when (res.code) {
            200 -> ResultOutcome.Ok
            401 -> ResultOutcome.Unauthorized
            404, 409 -> ResultOutcome.Gone
            else -> ResultOutcome.Error
        }
    }

    private fun jsonHeaders(token: String?): Map<String, String> {
        val h = linkedMapOf("Accept" to "application/json", "Content-Type" to "application/json")
        if (token != null) h["Authorization"] = "Bearer $token"
        return h
    }

    private fun dataObject(body: String): JsonObject? = try {
        JsonParser.parseString(body).asJsonObject.getAsJsonObject("data")
    } catch (_: Exception) {
        null
    }

    private fun errorCode(body: String): String? = try {
        JsonParser.parseString(body).asJsonObject.getAsJsonObject("error")?.str("code")
    } catch (_: Exception) {
        null
    }

    private fun JsonObject.str(key: String): String? =
        get(key)?.takeIf { it.isJsonPrimitive && it.asJsonPrimitive.isString }?.asString
}
