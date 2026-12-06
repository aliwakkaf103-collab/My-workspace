package com.a30.executive.phonecontrol

data class PollerConfig(
    val intervalMs: Long = 15_000L,
    val maxBackoffMs: Long = 300_000L,
    val resultRetries: Int = 3,
    val resultRetryDelayMs: Long = 2_000L,
) {
    /** Never faster than every 15 s, whatever was configured. */
    val effectiveIntervalMs: Long get() = maxOf(intervalMs, MIN_INTERVAL_MS)

    companion object { const val MIN_INTERVAL_MS = 15_000L }
}

enum class StopReason { NOT_PAIRED, UNAUTHORIZED }

sealed class Step {
    data class Wait(val delayMs: Long) : Step()
    data class Stop(val reason: StopReason) : Step()
}

class DevicePoller(
    private val api: DeviceApiClient,
    private val store: DeviceTokenStore,
    private val executor: SafeCommandExecutor,
    private val config: PollerConfig = PollerConfig(),
    private val sleep: suspend (Long) -> Unit,
) {
    private var failures = 0
    private val handled = LinkedHashSet<String>()

    /** One poll + execute + ack round. Returns how long to wait, or why to stop. */
    suspend fun pollOnce(): Step {
        val token = store.token()
        if (token.isNullOrEmpty()) return Step.Stop(StopReason.NOT_PAIRED)
        when (val res = api.pollCommands(token)) {
            is PollOutcome.Unauthorized -> {
                store.clear()
                return Step.Stop(StopReason.UNAUTHORIZED)
            }
            is PollOutcome.Error -> return Step.Wait(backoff())
            is PollOutcome.Commands -> {
                failures = 0
                for (cmd in res.items) {
                    // Never run the same command id twice in this process.
                    if (!handled.add(cmd.id)) continue
                    if (handled.size > 500) handled.remove(handled.first())
                    // Once a server key is pinned, an unsigned or badly signed command is never run.
                    val pinned = store.signingKey()
                    val ack = if (pinned != null && !CommandSignature.verify(pinned, cmd)) {
                        CommandAck.failed(DeviceKinds.REFUSED_BAD_SIGNATURE)
                    } else {
                        executor.execute(cmd)
                    }
                    when (sendResult(token, cmd.id, ack)) {
                        ResultOutcome.Unauthorized -> {
                            store.clear()
                            return Step.Stop(StopReason.UNAUTHORIZED)
                        }
                        else -> Unit
                    }
                }
                return Step.Wait(config.effectiveIntervalMs)
            }
        }
    }

    private suspend fun sendResult(token: String, id: String, ack: CommandAck): ResultOutcome {
        var last: ResultOutcome = ResultOutcome.Error
        for (attempt in 1..config.resultRetries) {
            last = api.postResult(token, id, ack)
            if (last != ResultOutcome.Error) return last
            if (attempt < config.resultRetries) sleep(config.resultRetryDelayMs)
        }
        return last
    }

    private fun backoff(): Long {
        failures++
        val shift = minOf(failures, 10)
        val d = config.effectiveIntervalMs * (1L shl shift)
        return minOf(d, maxOf(config.maxBackoffMs, config.effectiveIntervalMs))
    }

    /** Loop until stopped. `active` is checked before every round. Returns the stop reason, or null if cancelled by the caller. */
    suspend fun run(active: () -> Boolean): StopReason? {
        while (active()) {
            when (val step = pollOnce()) {
                is Step.Stop -> return step.reason
                is Step.Wait -> sleep(step.delayMs)
            }
        }
        return null
    }
}
