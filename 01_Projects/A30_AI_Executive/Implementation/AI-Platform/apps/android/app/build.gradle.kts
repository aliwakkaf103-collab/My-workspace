plugins {
    alias(libs.plugins.android.application)
    alias(libs.plugins.kotlin.android)
    alias(libs.plugins.kotlin.compose)
    alias(libs.plugins.hilt.android)
    alias(libs.plugins.ksp)
}

apply(plugin = "com.posthog.android")

val releaseApiBaseUrl = providers.gradleProperty("A30_API_BASE_URL").orNull
    ?: System.getenv("A30_API_BASE_URL")
val releaseApiBaseUrlForBuild = releaseApiBaseUrl
    ?.replace("\\", "\\\\")
    ?.replace("\"", "\\\"")
    ?: "https://api.example.invalid/api/v1/"

tasks.configureEach {
    if (name.contains("Release", ignoreCase = true)) {
        doFirst {
            if (releaseApiBaseUrl.isNullOrBlank() || !releaseApiBaseUrl.startsWith("https://")) {
                throw GradleException("Set A30_API_BASE_URL to the production HTTPS API URL before building a release APK.")
            }
        }
    }
}

android {
    namespace = "com.a30.executive"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.a30.executive"
        minSdk = 26
        targetSdk = 35
        versionCode = 3
        versionName = "2.1.0"
        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
        buildConfigField("String", "API_BASE_URL", "\"$releaseApiBaseUrlForBuild\"")
        buildConfigField("String", "WEB_URL", "\"https://a30-ai-executive.pages.dev/\"")
    }

    val releaseKeystore = System.getenv("A30_KEYSTORE_PATH")
    signingConfigs {
        if (!releaseKeystore.isNullOrBlank() && file(releaseKeystore).exists()) {
            create("release") {
                storeFile = file(System.getenv("A30_KEYSTORE_PATH"))
                storePassword = System.getenv("A30_KEYSTORE_PASSWORD")
                keyAlias = System.getenv("A30_KEY_ALIAS") ?: "a30"
                keyPassword = System.getenv("A30_KEYSTORE_PASSWORD")
            }
        }
    }

    buildTypes {
        debug {
            // Default is the live API through the Cloudflare Pages proxy
            // (same-origin keeps the session cookies first-party in the WebView).
            // Override with A30_DEBUG_API_BASE_URL for a local emulator or another host.
            val debugApiBaseUrl = providers.gradleProperty("A30_DEBUG_API_BASE_URL").orNull
                ?: System.getenv("A30_DEBUG_API_BASE_URL")
                ?: "https://a30-ai-executive.pages.dev/api/v1/"
            val debugApiBaseUrlForBuild = debugApiBaseUrl
                .replace("\\", "\\\\")
                .replace("\"", "\\\"")
            buildConfigField("String", "API_BASE_URL", "\"$debugApiBaseUrlForBuild\"")
        }
        release {
            isMinifyEnabled = true
            isShrinkResources = true
            signingConfigs.findByName("release")?.let { signingConfig = it }
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions {
        jvmTarget = "17"
    }
    buildFeatures {
        compose = true
        buildConfig = true
    }
}

dependencies {
    implementation("com.posthog:posthog-android:4.+")
    implementation(libs.androidx.core.ktx)
    implementation(libs.androidx.lifecycle.runtime)
    implementation(libs.androidx.activity.compose)
    implementation(platform(libs.androidx.compose.bom))
    implementation(libs.androidx.compose.ui)
    implementation(libs.androidx.compose.material3)
    implementation(libs.androidx.navigation.compose)
    implementation(libs.hilt.android)
    ksp(libs.hilt.compiler)
    implementation(libs.hilt.work)
    implementation(libs.hilt.navigation.compose)
    implementation(libs.retrofit.core)
    implementation(libs.retrofit.gson)
    implementation(libs.okhttp.core)
    implementation(libs.room.runtime)
    implementation(libs.room.ktx)
    ksp(libs.room.compiler)
    implementation(libs.work.runtime)
    implementation(libs.datastore.prefs)
    implementation(libs.security.crypto)
    implementation("org.bouncycastle:bcprov-jdk18on:1.77")
    implementation(libs.coroutines.android)
    implementation(libs.shizuku.api)
    implementation(libs.shizuku.provider)
    implementation(platform(libs.firebase.bom))
    implementation(libs.firebase.messaging)
    testImplementation(libs.junit)
    androidTestImplementation(libs.androidx.test.runner)
    androidTestImplementation(libs.androidx.test.rules)
    androidTestImplementation(libs.androidx.test.ext.junit)
    androidTestImplementation(libs.androidx.espresso.web)
}
