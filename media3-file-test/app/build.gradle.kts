plugins { id("com.android.application") version "8.13.2" }
android {
    namespace = "tv.rufilm.media3test"
    compileSdk = 36
    defaultConfig {
        applicationId = "tv.rufilm.media3test"
        minSdk = 23
        targetSdk = 28
        versionCode = 1
        versionName = "1.0"
    }
    compileOptions { sourceCompatibility = JavaVersion.VERSION_17; targetCompatibility = JavaVersion.VERSION_17 }
}
dependencies {
    implementation("androidx.media3:media3-exoplayer:1.11.1")
    implementation("androidx.media3:media3-ui:1.11.1")
}
