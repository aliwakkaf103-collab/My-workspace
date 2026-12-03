package com.a30.executive.phonecontrol

import android.content.Context
import androidx.security.crypto.EncryptedSharedPreferences
import androidx.security.crypto.MasterKey

interface DeviceTokenStore {
    fun token(): String?
    fun deviceId(): String?
    fun save(device: PairedDevice)
    fun clear()
}

/** Device token in EncryptedSharedPreferences (AES256-GCM, key in Android Keystore). Separate file from the user session. */
class EncryptedDeviceTokenStore(context: Context) : DeviceTokenStore {
    private val prefs by lazy {
        val key = MasterKey.Builder(context.applicationContext).setKeyScheme(MasterKey.KeyScheme.AES256_GCM).build()
        EncryptedSharedPreferences.create(
            context.applicationContext,
            "a30_device_pairing",
            key,
            EncryptedSharedPreferences.PrefKeyEncryptionScheme.AES256_SIV,
            EncryptedSharedPreferences.PrefValueEncryptionScheme.AES256_GCM,
        )
    }

    override fun token(): String? = prefs.getString(KEY_TOKEN, null)
    override fun deviceId(): String? = prefs.getString(KEY_DEVICE_ID, null)

    override fun save(device: PairedDevice) {
        prefs.edit().putString(KEY_TOKEN, device.deviceToken).putString(KEY_DEVICE_ID, device.deviceId).apply()
    }

    override fun clear() {
        prefs.edit().clear().apply()
    }

    private companion object {
        const val KEY_TOKEN = "device_token"
        const val KEY_DEVICE_ID = "device_id"
    }
}
