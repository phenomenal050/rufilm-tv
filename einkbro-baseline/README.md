# Independent EinkBro baseline 16.7.1

This is an unofficial diagnostic build of [EinkBro](https://github.com/plateaukao/einkbro), upstream tag v16.7.1, exact commit 031095d018ec9c6e8de333885341496bcdacb5b0. The original browser source is not modified. The upstream releaseAlt variant uses package info.plateaukao.einkbro.a and is built as separate ARM32 and ARM64 APKs. The experimental workflow uses a temporary test-only signing key, not the original developer's key. It will not upgrade an installed build signed by a different key.

The corresponding upstream source archive, original license notice, this file and exact build workflow accompany the binaries. EinkBro is licensed GPL-3.0-or-later; copyright and upstream attribution remain with its authors. This is not an official release. No RuFilmTV source or production update channels are changed.

Build prerequisites: Java 17, Android SDK 36, Gradle wrapper from the pinned upstream tree. Run the independent build workflow with its stated signing parameters. For a local build, use your own test signing key. Only use trusted, authorized test sources. Upstream browser defaults are unchanged; do not disable certificate validation or bypass access restrictions.
