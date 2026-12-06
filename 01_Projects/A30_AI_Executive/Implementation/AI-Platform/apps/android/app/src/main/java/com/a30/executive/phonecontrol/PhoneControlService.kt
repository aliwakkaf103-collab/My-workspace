package com.a30.executive.phonecontrol

import android.app.Notification
import android.app.Service
import android.content.Context
import android.content.Intent
import android.content.pm.ServiceInfo
import android.os.Build
import android.os.IBinder
import androidx.core.app.NotificationCompat
import com.a30.executive.BuildConfig
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.cancel
import kotlinx.coroutines.delay
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch

/** Foreground service (visible notification with a stop action) that runs the poll loop. Started and stopped only by the user. */
class PhoneControlService : Service() {
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.IO)
    private var job: Job? = null

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        if (intent?.action == ACTION_STOP) {
            stopSelf()
            return START_NOT_STICKY
        }
        PhoneControlChannels.register(this)
        val stop = Intent(this, PhoneControlService::class.java).apply { action = ACTION_STOP }
        val stopPending = android.app.PendingIntent.getService(this, 0, stop, android.app.PendingIntent.FLAG_IMMUTABLE)
        val n: Notification = NotificationCompat.Builder(this, PhoneControlChannels.CHANNEL_ID)
            .setSmallIcon(android.R.drawable.stat_notify_sync)
            .setContentTitle("A30")
            .setContentText("التحكم بالهاتف مفعّل")
            .setOngoing(true)
            .addAction(0, "إيقاف", stopPending)
            .build()
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            startForeground(NOTIF_ID, n, ServiceInfo.FOREGROUND_SERVICE_TYPE_DATA_SYNC)
        } else {
            startForeground(NOTIF_ID, n)
        }
        if (job?.isActive != true) {
            val poller = DevicePoller(
                api = DeviceApiClient(BuildConfig.API_BASE_URL, OkHttpTransport()),
                store = EncryptedDeviceTokenStore(this),
                executor = SafeCommandExecutor(AndroidDeviceActions(applicationContext), AndroidUiActions()),
                sleep = { delay(it) },
            )
            job = scope.launch {
                poller.run { isActive }
                stopSelf() // not paired, or token rejected (401): nothing left to do
            }
        }
        return START_NOT_STICKY
    }

    override fun onDestroy() {
        scope.cancel()
        super.onDestroy()
    }

    override fun onBind(intent: Intent?): IBinder? = null

    companion object {
        private const val ACTION_STOP = "com.a30.executive.phonecontrol.STOP"
        private const val NOTIF_ID = 6001

        fun start(context: Context) {
            val i = Intent(context, PhoneControlService::class.java)
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) context.startForegroundService(i) else context.startService(i)
        }

        fun stop(context: Context) {
            context.stopService(Intent(context, PhoneControlService::class.java))
        }
    }
}
