# Preserve runtime metadata used by Retrofit, Gson, Hilt and Room.
-keepattributes *Annotation*,Signature,InnerClasses,EnclosingMethod

# Application classes referenced by AndroidManifest and dependency injection.
-keep class com.a30.executive.A30Application { *; }
-keep class com.a30.executive.services.** { *; }
-keep class com.a30.executive.data.remote.** { *; }
-keep class com.a30.executive.data.local.** { *; }
-keep class com.a30.executive.data.security.** { *; }
-keep class com.a30.executive.shizuku.** { *; }

# Retrofit service declarations and Gson-annotated DTO fields.
-keepclassmembers,allowobfuscation interface * {
    @retrofit2.http.* <methods>;
}
-keepclassmembers,allowobfuscation class * {
    @com.google.gson.annotations.SerializedName <fields>;
}

# Hilt-generated components and Shizuku provider integration.
-keep class dagger.hilt.** { *; }
-keep class androidx.hilt.** { *; }
-keep class rikka.shizuku.** { *; }

# Preserve generic signatures required by Retrofit converters and Room.
-keepattributes Signature
