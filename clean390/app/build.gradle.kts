plugins { id("com.android.application") }
android {
    namespace = "tv.rufilm.clean"
    compileSdk = 35
    defaultConfig {
        applicationId = "tv.rufilm.clean391"
        minSdk = 23
        targetSdk = 28
        versionCode = 391
        versionName = "1.0-clean391"
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
}
