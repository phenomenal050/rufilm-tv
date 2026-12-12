// Isolated Native Build434 Alloha test: unique package ID and one-run signing certificate.
plugins { id("com.android.application") }

val testKeystorePath = System.getenv("ANDROID_NATIVE_KEYSTORE_PATH")
val testKeystorePassword = System.getenv("ANDROID_NATIVE_KEYSTORE_PASSWORD")
val testKeyAlias = System.getenv("ANDROID_NATIVE_KEY_ALIAS")
val testKeyPassword = System.getenv("ANDROID_NATIVE_KEY_PASSWORD")
val hasTestSigning = !testKeystorePath.isNullOrBlank() &&
    !testKeystorePassword.isNullOrBlank() &&
    !testKeyAlias.isNullOrBlank() &&
    !testKeyPassword.isNullOrBlank()

android {
    namespace = "tv.rufilm.app"
    compileSdk = 36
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
        applicationId = "tv.rufilm.native.test"
        minSdk = 23
        targetSdk = 28
        versionCode = 380
        versionName = "4.3.163"
        externalNativeBuild {
            cmake {
                targets += "opusV2JNI"
                arguments += listOf("-DOPUS_DISABLE_INTRINSICS=ON", "-DOPUS_BUILD_SHARED_LIBRARY=OFF",
                    "-DCMAKE_POSITION_INDEPENDENT_CODE=ON", "-DOPUS_BUILD_TESTING=OFF",
                    "-DOPUS_BUILD_PROGRAMS=OFF")
            }
        }
    }

    signingConfigs {
        create("nativeTest") {
            if (hasTestSigning) {
                storeFile = file(testKeystorePath!!)
                storePassword = testKeystorePassword
                keyAlias = testKeyAlias
                keyPassword = testKeyPassword
            }
        }
    }

    buildTypes {
        getByName("debug") {
            if (hasTestSigning) signingConfig = signingConfigs.getByName("nativeTest")
        }
        getByName("release") {
            isMinifyEnabled = false
            if (hasTestSigning) signingConfig = signingConfigs.getByName("nativeTest")
        }
    }
}

dependencies {
    implementation("androidx.annotation:annotation:1.9.1")
    implementation("androidx.core:core:1.15.0")
    implementation("androidx.webkit:webkit:1.12.1")
    implementation("androidx.media3:media3-decoder:1.11.1")
    implementation("androidx.media3:media3-exoplayer:1.11.1")
    implementation("androidx.media3:media3-exoplayer-hls:1.11.1")
    implementation("androidx.media3:media3-exoplayer-dash:1.11.1")
    implementation("androidx.media3:media3-ui:1.11.1")
}

// Deliberately separate from tv.rufilm.native and the untouched Build434 Sidecar.
