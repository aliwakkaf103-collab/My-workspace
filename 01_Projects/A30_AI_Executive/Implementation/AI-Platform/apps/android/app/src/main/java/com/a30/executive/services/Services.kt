package com.a30.executive.services

import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.Context
import android.content.Intent
import android.content.pm.ServiceInfo
import android.os.Build
import android.os.IBinder
import androidx.core.app.NotificationCompat
import androidx.hilt.work.HiltWorker
import androidx.work.BackoffPolicy
import androidx.work.Constraints
import androidx.work.CoroutineWorker
import androidx.work.ExistingPeriodicWorkPolicy
import androidx.work.NetworkType
import androidx.work.PeriodicWorkRequestBuilder
import androidx.work.WorkManager
import androidx.work.WorkerParameters
import com.a30.executive.data.local.A30Database
import com.a30.executive.data.local.CachedTaskEntity
import com.a30.executive.data.remote.A30ApiService
import com.google.firebase.messaging.FirebaseMessagingService
import com.google.firebase.messaging.RemoteMessage
import dagger.assisted.Assisted
import dagger.assisted.AssistedInject
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.cancel
import kotlinx.coroutines.launch
import java.util.concurrent.TimeUnit

object NotificationChannels {
    const val TASKS = "a30_tasks"
    const val APPROVALS = "a30_approvals"
    const val BUDGET_ALERTS = "a30_budget_alerts"
    const val ERRORS = "a30_errors"
    const val FOREGROUND_SYNC = "a30_foreground_sync"

    fun registerAll(context: Context) {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.O) return
        val nm = context.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
        val channels = listOf(
            NotificationChannel(TASKS, "المهام والتنفيذ", NotificationManager.IMPORTANCE_DEFAULT),
            NotificationChannel(APPROVALS, "طلبات الموافقة", NotificationManager.IMPORTANCE_HIGH),
            NotificationChannel(BUDGET_ALERTS, "تنبيهات الميزانية", NotificationManager.IMPORTANCE_HIGH),
            NotificationChannel(ERRORS, "أخطاء النظام", NotificationManager.IMPORTANCE_HIGH),
            NotificationChannel(FOREGROUND_SYNC, "التشغيل الظاهر للمهام", NotificationManager.IMPORTANCE_LOW),
        )
        channels.forEach { nm.createNotificationChannel(it) }
    }
}

@HiltWorker
class SyncWorker @AssistedInject constructor(
    @Assisted appContext: Context,
    @Assisted params: WorkerParameters,
    private val api: A30ApiService,
    private val db: A30Database,
) : CoroutineWorker(appContext, params) {

    override suspend fun doWork(): Result {
        return try {
            val tasksRes = api.listTasks()
            val entities = tasksRes.data.items.mapNotNull { m ->
                val id = m["id"]?.toString() ?: return@mapNotNull null
                CachedTaskEntity(
                    id = id,
                    title = m["title"]?.toString().orEmpty(),
                    status = m["status"]?.toString().orEmpty(),
                    taskType = m["task_type"]?.toString().orEmpty(),
                    updatedAt = m["updated_at"]?.toString().orEmpty(),
                )
            }
            db.taskCacheDao().upsertAll(entities)
            Result.success()
        } catch (_: Exception) {
            if (runAttemptCount < 3) Result.retry() else Result.failure()
        }
    }

    companion object {
        private const val UNIQUE_NAME = "a30_periodic_sync"

        fun schedule(context: Context) {
            val constraints = Constraints.Builder()
                .setRequiredNetworkType(NetworkType.CONNECTED)
                .setRequiresBatteryNotLow(true)
                .build()
            val req = PeriodicWorkRequestBuilder<SyncWorker>(15, TimeUnit.MINUTES)
                .setConstraints(constraints)
                .setBackoffCriteria(BackoffPolicy.EXPONENTIAL, 30, TimeUnit.SECONDS)
                .build()
            WorkManager.getInstance(context).enqueueUniquePeriodicWork(
                UNIQUE_NAME,
                ExistingPeriodicWorkPolicy.KEEP,
                req,
            )
        }
    }
}

class ExecutiveForegroundService : Service() {
    private val scope = CoroutineScope(Dispatchers.IO + Job())

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        if (intent?.action == ACTION_STOP) {
            stopForeground(STOP_FOREGROUND_REMOVE)
            stopSelf()
            return START_NOT_STICKY
        }

        NotificationChannels.registerAll(this)
        val stopIntent = Intent(this, ExecutiveForegroundService::class.java).apply { action = ACTION_STOP }
        val stopPending = PendingIntent.getService(
            this,
            0,
            stopIntent,
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE,
        )

        val notification = NotificationCompat.Builder(this, NotificationChannels.FOREGROUND_SYNC)
            .setContentTitle("A30 AI Executive")
            .setContentText("جاري تنفيذ المهمة المصرح بها...")
            .setSmallIcon(android.R.drawable.ic_popup_sync)
            .setOngoing(true)
            .addAction(android.R.drawable.ic_media_pause, "إيقاف", stopPending)
            .build()

        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            startForeground(NOTIF_ID, notification, ServiceInfo.FOREGROUND_SERVICE_TYPE_DATA_SYNC)
        } else {
            startForeground(NOTIF_ID, notification)
        }

        scope.launch {
            // Visible foreground work completes and stops the service cleanly
            stopForeground(STOP_FOREGROUND_REMOVE)
            stopSelf()
        }
        return START_NOT_STICKY
    }

    override fun onDestroy() {
        scope.cancel()
        super.onDestroy()
    }

    override fun onBind(intent: Intent?): IBinder? = null

    companion object {
        const val ACTION_STOP = "com.a30.executive.ACTION_STOP_SERVICE"
        private const val NOTIF_ID = 3001
    }
}

class A30FirebaseMessagingService : FirebaseMessagingService() {
    override fun onMessageReceived(message: RemoteMessage) {
        NotificationChannels.registerAll(this)
        val kind = message.data["type"] ?: "task"
        val channel = when (kind) {
            "approval" -> NotificationChannels.APPROVALS
            "budget" -> NotificationChannels.BUDGET_ALERTS
            "error" -> NotificationChannels.ERRORS
            else -> NotificationChannels.TASKS
        }
        // Never include sensitive payload data in notification text
        val title = message.data["title"] ?: "A30 AI Executive"
        val body = message.data["safe_summary"] ?: "تحديث جديد في مساحة العمل"
        val nm = getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
        val notif = NotificationCompat.Builder(this, channel)
            .setContentTitle(title)
            .setContentText(body)
            .setSmallIcon(android.R.drawable.ic_dialog_info)
            .setAutoCancel(true)
            .build()
        nm.notify((System.currentTimeMillis() % 100000).toInt(), notif)
    }
}
