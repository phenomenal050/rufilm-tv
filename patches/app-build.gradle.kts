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
    ndkVersion = "27.2.12479018"

    externalNativeBuild {
        cmake {
            path = file("src/main/opus/CMakeLists.txt")
            version = "3.22.1"
        }
    }

    lint {
        disable += "ExpiredTargetSdkVersion"
    }

    defaultConfig {
        applicationId = "tv.rufilm.native"
        minSdk = 23
        targetSdk = 28
        versionCode = 302
        versionName = "4.3.85-gst"
        ndk { abiFilters += listOf("armeabi-v7a", "arm64-v8a") }
        externalNativeBuild {
            cmake {
                targets += "opusV2JNI"
                arguments += listOf("-DOPUS_DISABLE_INTRINSICS=ON", "-DOPUS_BUILD_SHARED_LIBRARY=OFF",
                    "-DCMAKE_POSITION_INDEPENDENT_CODE=ON", "-DOPUS_BUILD_TESTING=OFF",
                    "-DOPUS_BUILD_PROGRAMS=OFF")
            }
        }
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
    implementation("androidx.media3:media3-decoder:1.5.1")
    implementation("androidx.media3:media3-exoplayer:1.5.1")
    implementation("androidx.media3:media3-exoplayer-hls:1.5.1")
    implementation("androidx.media3:media3-exoplayer-dash:1.5.1")
    implementation("androidx.media3:media3-ui:1.5.1")
}

// Native test build: separate package ID and dedicated signing key.
// Stable RuFilmTV (tv.rufilm.app) remains untouched.

// Route Alloha episode requests through the browser iframe before handing the manifest to Media3.
