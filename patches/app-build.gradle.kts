// Test updater direct metadata pointer
plugins { id("com.android.application") }

val stableKeystorePath = System.getenv("ANDROID_NATIVE_KEYSTORE_PATH")
val stableKeystorePassword = System.getenv("ANDROID_NATIVE_KEYSTORE_PASSWORD")
val stableKeyAlias = System.getenv("ANDROID_NATIVE_KEY_ALIAS")
val stableKeyPassword = System.getenv("ANDROID_NATIVE_KEY_PASSWORD")
val hasStableSigning = !stableKeystorePath.isNullOrBlank() &&
    !stableKeystorePassword.isNullOrBlank() &&
    !stableKeyAlias.isNullOrBlank() &&
    !stableKeyPassword.isNullOrBlank()

android {
    namespace = "tv.rufilm.app"
    compileSdk = 35

    lint {
        disable += "ExpiredTargetSdkVersion"
    }

    defaultConfig {
        applicationId = "tv.rufilm.native"
        minSdk = 23
        targetSdk = 28
        versionCode = 264
        versionName = "4.3.47"
    }

    if (hasStableSigning) {
        signingConfigs {
            create("native") {
                storeFile = file(stableKeystorePath!!)
                storePassword = stableKeystorePassword
                keyAlias = stableKeyAlias
                keyPassword = stableKeyPassword
            }
        }
    }

    buildTypes {
        getByName("debug") {
            if (hasStableSigning) signingConfig = signingConfigs.getByName("native")
        }
        getByName("release") {
            isMinifyEnabled = false
            if (hasStableSigning) signingConfig = signingConfigs.getByName("native")
        }
    }
}

dependencies {
    implementation("androidx.annotation:annotation:1.9.1")
    implementation("androidx.core:core:1.15.0")
    implementation("androidx.webkit:webkit:1.12.1")
    implementation("androidx.media3:media3-exoplayer:1.5.1")
    implementation("androidx.media3:media3-exoplayer-hls:1.5.1")
    implementation("androidx.media3:media3-exoplayer-dash:1.5.1")
    implementation("androidx.media3:media3-ui:1.5.1")
}

// Native test build: separate package ID and dedicated signing key.
// Stable RuFilmTV (tv.rufilm.app) remains untouched.

// Route Alloha episode requests through the browser iframe before handing the manifest to Media3.
