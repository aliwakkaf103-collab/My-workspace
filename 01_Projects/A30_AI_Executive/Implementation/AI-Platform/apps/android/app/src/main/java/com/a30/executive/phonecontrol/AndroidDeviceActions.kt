package com.a30.executive.phonecontrol

import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.hardware.camera2.CameraCharacteristics
import android.hardware.camera2.CameraManager
import android.os.Build
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat
import java.util.concurrent.atomic.AtomicInteger

object PhoneControlChannels {
    const val CHANNEL_ID = "phone_control"

    fun register(context: Context) {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.O) return
        val nm = context.getSystemService(NotificationManager::class.java)
        nm.createNotificationChannel(NotificationChannel(CHANNEL_ID, "التحكم بالهاتف", NotificationManager.IMPORTANCE_DEFAULT))
    }
}

class AndroidDeviceActions(private val context: Context) : DeviceActions {
    private val ids = AtomicInteger(6100)

    override fun openApp(packageName: String): Boolean {
        val launch = context.packageManager.getLaunchIntentForPackage(packageName) ?: return false
        launch.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
        // Android 10+ blocks activity starts from the background, so also post a notification the user can tap.
        val pending = PendingIntent.getActivity(context, ids.incrementAndGet(), launch, PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT)
        postNotification("A30", "فتح التطبيق: $packageName", pending)
        try {
            context.startActivity(launch)
        } catch (_: Exception) {
            // Falls back to the tap-to-open notification above.
        }
        return true
    }

    override fun showNotification(title: String, text: String): Boolean = postNotification(title, text, null)

    override fun setTorch(on: Boolean): Boolean {
        val cm = context.getSystemService(Context.CAMERA_SERVICE) as CameraManager
        val id = cm.cameraIdList.firstOrNull { cid ->
            val c = cm.getCameraCharacteristics(cid)
            c.get(CameraCharacteristics.FLASH_INFO_AVAILABLE) == true
        } ?: return false
        cm.setTorchMode(id, on)
        return true
    }

    private fun postNotification(title: String, text: String, pending: PendingIntent?): Boolean {
        val nm = NotificationManagerCompat.from(context)
        if (!nm.areNotificationsEnabled()) return false
        PhoneControlChannels.register(context)
        val b = NotificationCompat.Builder(context, PhoneControlChannels.CHANNEL_ID)
            .setSmallIcon(android.R.drawable.ic_dialog_info)
            .setContentTitle(title)
            .setContentText(text)
            .setStyle(NotificationCompat.BigTextStyle().bigText(text))
            .setAutoCancel(true)
        if (pending != null) b.setContentIntent(pending)
        @Suppress("MissingPermission") // areNotificationsEnabled() checked above
        nm.notify(ids.incrementAndGet(), b.build())
        return true
    }
}
