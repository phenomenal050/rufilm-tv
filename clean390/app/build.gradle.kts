plugins { id("com.android.application") }
android {
    namespace = "tv.rufilm.clean"
    compileSdk = 35
    defaultConfig {
        applicationId = "tv.rufilm.clean390"
        minSdk = 23
        targetSdk = 28
        versionCode = 390
        versionName = "1.0-clean390"
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
}
