package com.a30.executive.oauth

import android.content.Context
import android.content.Intent
import android.net.Uri

/**
 * Launches official OAuth 2.0 Authorization Code + PKCE URLs in the system browser / Custom Tabs.
 * Never embeds provider client_secret inside the APK.
 */
object OAuthCustomTabHelper {
    const val ANDROID_REDIRECT_URI = "com.a30.executive://oauth/callback"

    fun launchAuthorizationUrl(context: Context, authorizationUrl: String) {
        val intent = Intent(Intent.ACTION_VIEW, Uri.parse(authorizationUrl)).apply {
            addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
        }
        context.startActivity(intent)
    }
}
