package com.a30.executive.di

import android.content.Context
import androidx.room.Room
import com.a30.executive.BuildConfig
import com.a30.executive.data.local.A30Database
import com.a30.executive.analytics.A30Analytics
import com.a30.executive.data.remote.A30ApiService
import com.a30.executive.data.remote.RefreshRequest
import com.a30.executive.data.security.AuthInterceptor
import com.a30.executive.data.security.SessionAuthenticator
import com.a30.executive.data.security.TokenStore
import dagger.Module
import dagger.Provides
import dagger.hilt.InstallIn
import dagger.hilt.android.qualifiers.ApplicationContext
import dagger.hilt.components.SingletonComponent
import kotlinx.coroutines.runBlocking
import com.posthog.PostHogOkHttpInterceptor
import okhttp3.OkHttpClient
import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory
import java.util.concurrent.TimeUnit
import javax.inject.Singleton

@Module
@InstallIn(SingletonComponent::class)
object AppModule {
    @Provides
    @Singleton
    fun provideDatabase(@ApplicationContext context: Context): A30Database =
        Room.databaseBuilder(context, A30Database::class.java, "a30_executive.db").build()

    @Provides
    @Singleton
    fun provideOkHttpClient(tokenStore: TokenStore): OkHttpClient {
        val baseClient = OkHttpClient.Builder()
            .connectTimeout(60, TimeUnit.SECONDS)
            .readTimeout(90, TimeUnit.SECONDS)
            .callTimeout(120, TimeUnit.SECONDS)
            .retryOnConnectionFailure(true)
            .addInterceptor(AuthInterceptor(tokenStore))
            .addInterceptor(PostHogOkHttpInterceptor())
            .build()

        val refreshRetrofit = Retrofit.Builder()
            .baseUrl(BuildConfig.API_BASE_URL)
            .client(baseClient)
            .addConverterFactory(GsonConverterFactory.create())
            .build()
        val refreshApi = refreshRetrofit.create(A30ApiService::class.java)

        return baseClient.newBuilder()
            .authenticator(
                SessionAuthenticator(
                    tokenStore = tokenStore,
                    refreshCall = { refresh ->
                        try {
                            val res = runBlocking { refreshApi.refresh(RefreshRequest(refresh)) }
                            tokenStore.saveSession(
                                res.data.access_token,
                                res.data.refresh_token,
                                res.data.tenant_id,
                                res.data.user_id,
                            )
                            res.data.access_token
                        } catch (_: Exception) {
                            null
                        }
                    },
                    onSessionExpired = {
                        tokenStore.clear()
                        A30Analytics.reset()
                    },
                )
            )
            .build()
    }

    @Provides
    @Singleton
    fun provideApiService(client: OkHttpClient): A30ApiService =
        Retrofit.Builder()
            .baseUrl(BuildConfig.API_BASE_URL)
            .client(client)
            .addConverterFactory(GsonConverterFactory.create())
            .build()
            .create(A30ApiService::class.java)
}
