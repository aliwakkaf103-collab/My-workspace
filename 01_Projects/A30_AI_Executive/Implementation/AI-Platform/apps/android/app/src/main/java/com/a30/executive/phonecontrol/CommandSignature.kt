package com.a30.executive.phonecontrol

import com.google.gson.JsonArray
import com.google.gson.JsonElement
import com.google.gson.JsonNull
import com.google.gson.JsonObject
import com.google.gson.JsonParser
import org.bouncycastle.crypto.params.Ed25519PublicKeyParameters
import org.bouncycastle.crypto.signers.Ed25519Signer
import java.util.Base64

/**
 * Verifies the Ed25519 signature the server puts on each command
 * (apps/api/app/device_signing.py). The signed bytes are the canonical JSON of
 * v, tenant_id, device_id, command_id, kind, payload, created_at: keys sorted,
 * no spaces, non-ASCII escaped as \uXXXX, exactly like Python's
 * json.dumps(sort_keys=True, separators=(",", ":"), ensure_ascii=True).
 * Fails closed: any parse or crypto error means "not verified".
 */
object CommandSignature {
    private const val VERSION = 1

    fun verify(publicKeyB64: String, command: DeviceCommand): Boolean {
        val sig = command.signature ?: return false
        val payload = command.payloadJson ?: return false
        val tenant = command.tenantId ?: return false
        val device = command.deviceId ?: return false
        val created = command.createdAt ?: return false
        return try {
            val pub = Ed25519PublicKeyParameters(Base64.getDecoder().decode(publicKeyB64), 0)
            val signer = Ed25519Signer()
            signer.init(false, pub)
            val msg = canonicalMessage(tenant, device, command.id, command.kind, JsonParser.parseString(payload), created)
            signer.update(msg, 0, msg.size)
            signer.verifySignature(Base64.getDecoder().decode(sig))
        } catch (_: Exception) {
            false
        }
    }

    internal fun canonicalMessage(
        tenantId: String, deviceId: String, commandId: String, kind: String, payload: JsonElement, createdAt: String,
    ): ByteArray {
        val body = JsonObject().apply {
            addProperty("v", VERSION)
            addProperty("tenant_id", tenantId)
            addProperty("device_id", deviceId)
            addProperty("command_id", commandId)
            addProperty("kind", kind)
            add("payload", payload)
            addProperty("created_at", createdAt)
        }
        val sb = StringBuilder()
        write(body, sb)
        return sb.toString().toByteArray(Charsets.UTF_8)
    }

    private fun write(e: JsonElement, sb: StringBuilder) {
        when {
            e is JsonNull -> sb.append("null")
            e is JsonObject -> {
                sb.append('{')
                var first = true
                for (k in e.keySet().sorted()) {
                    if (!first) sb.append(',')
                    first = false
                    string(k, sb)
                    sb.append(':')
                    write(e.get(k), sb)
                }
                sb.append('}')
            }
            e is JsonArray -> {
                sb.append('[')
                for ((i, x) in e.withIndex()) {
                    if (i > 0) sb.append(',')
                    write(x, sb)
                }
                sb.append(']')
            }
            else -> {
                val p = e.asJsonPrimitive
                when {
                    p.isBoolean -> sb.append(if (p.asBoolean) "true" else "false")
                    p.isNumber -> sb.append(p.asString)
                    else -> string(p.asString, sb)
                }
            }
        }
    }

    private fun string(s: String, sb: StringBuilder) {
        sb.append('"')
        for (c in s) {
            when {
                c == '"' -> sb.append("\\\"")
                c == '\\' -> sb.append("\\\\")
                c == '\n' -> sb.append("\\n")
                c == '\r' -> sb.append("\\r")
                c == '\t' -> sb.append("\\t")
                c == '\b' -> sb.append("\\b")
                c == '\u000c' -> sb.append("\\f")
                c.code < 0x20 || c.code > 0x7e -> sb.append(String.format("\\u%04x", c.code))
                else -> sb.append(c)
            }
        }
        sb.append('"')
    }
}
