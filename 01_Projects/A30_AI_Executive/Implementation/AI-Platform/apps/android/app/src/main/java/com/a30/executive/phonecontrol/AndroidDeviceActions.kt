package com.a30.executive.phonecontrol

import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.hardware.camera2.CameraCharacteristics
import android.hardware.camera2.CameraManager
import android.content.ClipData
import android.content.ClipboardManager
import android.media.AudioAttributes
import android.media.AudioManager
import android.media.RingtoneManager
import android.net.Uri
import android.os.Build
import android.os.Handler
import android.os.Looper
import android.os.VibrationEffect
import android.os.Vibrator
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

    @Suppress("DEPRECATION")
    override fun vibrate(ms: Int): Boolean {
        val v = context.getSystemService(Context.VIBRATOR_SERVICE) as? Vibrator ?: return false
        if (!v.hasVibrator()) return false
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            v.vibrate(VibrationEffect.createOneShot(ms.toLong(), VibrationEffect.DEFAULT_AMPLITUDE))
        } else {
            v.vibrate(ms.toLong())
        }
        return true
    }

    override fun setClipboard(text: String): Boolean {
        val cm = context.getSystemService(Context.CLIPBOARD_SERVICE) as? ClipboardManager ?: return false
        cm.setPrimaryClip(ClipData.newPlainText("A30", text))
        return true
    }

    override fun openUrl(url: String): Boolean {
        if (!SafeCommandExecutor.isSafeHttpsUrl(url)) return false
        val intent = Intent(Intent.ACTION_VIEW, Uri.parse(url))
            .addCategory(Intent.CATEGORY_BROWSABLE)
            .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
        if (intent.resolveActivity(context.packageManager) == null) return false
        // Android 10+ blocks activity starts from the background, so also post a tap-to-open notification.
        val pending = PendingIntent.getActivity(context, ids.incrementAndGet(), intent, PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT)
        postNotification("A30", "فتح الرابط: ${Uri.parse(url).host.orEmpty()}", pending)
        try {
            context.startActivity(intent)
        } catch (_: Exception) {
            // Falls back to the tap-to-open notification above.
        }
        return true
    }

    /**
     * Find my phone. Plays the alarm sound at full alarm volume, then stops and puts the alarm volume back.
     * A second ring while one is active first stops the first and restores the volume, so the saved value is always the user's own.
     */
    override fun ring(seconds: Int): Boolean {
        val audio = context.getSystemService(Context.AUDIO_SERVICE) as? AudioManager ?: return false
        val uri = RingtoneManager.getActualDefaultRingtoneUri(context, RingtoneManager.TYPE_ALARM)
            ?: RingtoneManager.getDefaultUri(RingtoneManager.TYPE_RINGTONE)
            ?: return false
        val tone = RingtoneManager.getRingtone(context, uri) ?: return false
        synchronized(ringLock) {
            stopRingLocked(audio)
            if (savedVolume == null) savedVolume = audio.getStreamVolume(AudioManager.STREAM_ALARM)
            audio.setStreamVolume(AudioManager.STREAM_ALARM, audio.getStreamMaxVolume(AudioManager.STREAM_ALARM), 0)
            val attrs = AudioAttributes.Builder()
                .setUsage(AudioAttributes.USAGE_ALARM)
                .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION)
                .build()
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) {
                tone.audioAttributes = attrs
                tone.isLooping = true
            } else {
                @Suppress("DEPRECATION")
                tone.streamType = AudioManager.STREAM_ALARM
            }
            activeTone = tone
            tone.play()
            val stop = Runnable { synchronized(ringLock) { stopRingLocked(audio) } }
            stopRunnable = stop
            ringHandler.postDelayed(stop, seconds * 1000L)
        }
        return true
    }

    private fun stopRingLocked(audio: AudioManager) {
        stopRunnable?.let { ringHandler.removeCallbacks(it) }
        stopRunnable = null
        try { activeTone?.stop() } catch (_: Exception) { }
        activeTone = null
        savedVolume?.let { try { audio.setStreamVolume(AudioManager.STREAM_ALARM, it, 0) } catch (_: Exception) { } }
        savedVolume = null
    }

    private val ringLock = Any()
    private val ringHandler = Handler(Looper.getMainLooper())
    private var activeTone: android.media.Ringtone? = null
    private var stopRunnable: Runnable? = null
    private var savedVolume: Int? = null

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
