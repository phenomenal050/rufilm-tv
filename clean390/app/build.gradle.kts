plugins { id("com.android.application") }
android {
    namespace = "tv.rufilm.clean"
    compileSdk = 35
    defaultConfig {
        applicationId = "tv.rufilm.clean391"
        minSdk = 23
        targetSdk = 28
        versionCode = 393
        versionName = "1.3-clean393"
    }
    val keyPath=System.getenv("ANDROID_KEYSTORE_PATH")
    val storePass=System.getenv("ANDROID_KEYSTORE_PASSWORD")
    val keyAliasValue=System.getenv("ANDROID_KEY_ALIAS")
    val keyPass=System.getenv("ANDROID_KEY_PASSWORD")
    if (!keyPath.isNullOrBlank() && !storePass.isNullOrBlank() && !keyAliasValue.isNullOrBlank() && !keyPass.isNullOrBlank()) {
        signingConfigs {
            create("persistent") {
                storeFile=file(keyPath!!)
                storePassword=storePass
                keyAlias=keyAliasValue
                keyPassword=keyPass
            }
        }
        buildTypes { getByName("debug") { signingConfig=signingConfigs.getByName("persistent") } }
    } else {
        error("Persistent signing required for Clean builds")
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
}
