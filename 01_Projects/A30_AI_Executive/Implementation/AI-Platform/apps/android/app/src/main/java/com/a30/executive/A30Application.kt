package com.a30.executive

import android.app.Application
import androidx.work.Configuration
import dagger.hilt.android.HiltAndroidApp
import androidx.hilt.work.HiltWorkerFactory
import javax.inject.Inject
import com.a30.executive.services.NotificationChannels
import com.a30.executive.services.SyncWorker
import com.a30.executive.analytics.A30Analytics

@HiltAndroidApp
class A30Application : Application(), Configuration.Provider {
    @Inject
    lateinit var workerFactory: HiltWorkerFactory

    override fun onCreate() {
        super.onCreate()
        A30Analytics.initialize(this)
        NotificationChannels.registerAll(this)
        SyncWorker.schedule(this)
    }

    override val workManagerConfiguration: Configuration
        get() = Configuration.Builder()
            .setWorkerFactory(workerFactory)
            .build()
}
