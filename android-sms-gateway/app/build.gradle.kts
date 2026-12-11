plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}
android {
    namespace = "ir.arn.smsgateway"
    compileSdk = 35
    defaultConfig {
        applicationId = "ir.arn.smsgateway"
        minSdk = 26
        targetSdk = 28
        versionCode = 1
        versionName = "0.1.0"
    }
}
dependencies { implementation("com.squareup.okhttp3:okhttp:4.12.0") }
