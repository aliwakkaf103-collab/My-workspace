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

val releaseStoreFile = providers.environmentVariable("ANDROID_KEYSTORE_PATH").orNull
val releaseStorePassword = providers.environmentVariable("ANDROID_KEYSTORE_PASSWORD").orNull
val releaseKeyAlias = providers.environmentVariable("ANDROID_KEY_ALIAS").orNull
val releaseKeyPassword = providers.environmentVariable("ANDROID_KEY_PASSWORD").orNull
val hasReleaseSigning = listOf(
    releaseStoreFile,
    releaseStorePassword,
    releaseKeyAlias,
    releaseKeyPassword,
).all { !it.isNullOrBlank() }
val requireReleaseSigning = providers.environmentVariable("A30_REQUIRE_RELEASE_SIGNING").orNull == "true"
if (requireReleaseSigning && !hasReleaseSigning) {
    throw GradleException("Release signing is required but ANDROID_KEYSTORE_PATH/PASSWORD, ANDROID_KEY_ALIAS, or ANDROID_KEY_PASSWORD is missing.")
}

tasks.configureEach {
    // PostHog symbolication is optional. Never fail an otherwise valid APK build
    // when a PR or an owner environment has no PostHog personal API key.
    if (name == "uploadPostHogProguardMappingsRelease") {
        onlyIf("PostHog mapping upload requires POSTHOG_CLI_API_KEY") {
            !providers.environmentVariable("POSTHOG_CLI_API_KEY").orNull.isNullOrBlank()
        }
    }

    if (name.contains("Release", ignoreCase = true)) {
        doFirst {
            if (releaseApiBaseUrl.isNullOrBlank() || !releaseApiBaseUrl.startsWith("https://")) {
                throw GradleException("Set A30_API_BASE_URL to the production HTTPS API URL before building a release APK.")
            }
            if (requireReleaseSigning && !hasReleaseSigning) {
                throw GradleException("A30_REQUIRE_RELEASE_SIGNING=true but release signing credentials are incomplete.")
            }
        }
    }
}

android {
    signingConfigs {
        if (hasReleaseSigning) {
            create("release") {
                storeFile = file(releaseStoreFile!!)
                storePassword = releaseStorePassword
                keyAlias = releaseKeyAlias
                keyPassword = releaseKeyPassword
            }
        }
    }

    namespace = "com.a30.executive"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.a30.executive"
        minSdk = 26
        targetSdk = 35
        versionCode = 1
        versionName = "2.0.0"
        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
        buildConfigField("String", "API_BASE_URL", "\"$releaseApiBaseUrlForBuild\"")
    }

    buildTypes {
        debug {
            // Local emulator remains the default for developer builds. CI can
            // override this with the live HTTPS API to produce a phone-testable
            // debug APK without embedding any secret.
            val debugApiBaseUrl = providers.gradleProperty("A30_DEBUG_API_BASE_URL").orNull
                ?: System.getenv("A30_DEBUG_API_BASE_URL")
                ?: "http://10.0.2.2:8000/api/v1/"
            val debugApiBaseUrlForBuild = debugApiBaseUrl
                .replace("\\", "\\\\")
                .replace("\"", "\\\"")
            buildConfigField("String", "API_BASE_URL", "\"$debugApiBaseUrlForBuild\"")
        }
        release {
            isMinifyEnabled = true
            isShrinkResources = true
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
            if (hasReleaseSigning) {
                signingConfig = signingConfigs.getByName("release")
            }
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
    implementation(libs.coroutines.android)
    implementation(libs.shizuku.api)
    implementation(libs.shizuku.provider)
    implementation(platform(libs.firebase.bom))
    implementation(libs.firebase.messaging)
    testImplementation(libs.junit)
}
