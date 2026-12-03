# Exact-source build configuration — review baseline only

Source: [opstic/GmsCore 2a680646cbfaf3a4a484bd4dc8f53c21404c8c4b](https://github.com/opstic/GmsCore/tree/2a680646cbfaf3a4a484bd4dc8f53c21404c8c4b), existing PR #3360. No new candidate, no approved contribution base. Static source inspection, not a Gradle execution.

| Module | Plugin | SDK compile/target/min | Java | Kotlin JVM | Direct project dependencies |
|---|---|---|---|---|---|
| Asterism API | Android library, AIDL | 35/29/19 | 8 | none in script | basement; safe-parcel processor |
| Asterism core | Android library, Kotlin | 35/29/19 | 8 | 1.8 | Asterism API, base core, Constellation core |
| Constellation API | Android library, AIDL | 35/29/19 | 8 | none in script | basement; safe-parcel processor |
| Constellation core | Android library, Kotlin, Wire | 35/29/19 | 8 | 1.8 | Constellation API, base core, IID, auth-base, DroidGuard, tasks-ktx |
| play-services-core | Android application, Kotlin | inherited 35/29/19 | 8 | 1.8 | includes Asterism core and Constellation core, plus other application modules |

Four library manifests contain no uses-sdk element; values explicitly inherit root Gradle properties. The app declares maps/target flavor dimensions; merged variants not enumerated. Four module scripts contain no direct testImplementation; the recursive tree returned no src/test or src/androidTest file under those four module roots. Shared or other-module test coverage remains unverified; no claim that tests do not exist elsewhere.

the audit recorded wrapper Gradle 8.11.1, AGP 8.2.2, build-tools 34.0.0 at this pin. New direct reads establish Kotlin 1.9.22, Gradle heap 4096m, AndroidX, Gradle caching and configuration caching, and CI JDK 17 plus assemble/lint matrix tasks. JDK runtime requirement is distinct from Java 8 bytecode target.

## Exact blob references

| Path | Blob |
|---|---|
| settings.gradle | 51a7f47d8bc596ca174cae8249dfe7e07e3fee66 |
| gradle.properties | 1c50760c87616e8470c0dc25707c2613c639c478 |
| build.gradle | c05a2b956f132b54c24b017d138f3b28d7bf7e7c |
| gradlew | f5feea6d6b116baaca5a2642d4d9fa1f47d574a7 |
| gradle/wrapper/gradle-wrapper.jar | a4b76b9530d66f5e68d973ea569d8e19de379189 |
| gradle/wrapper/gradle-wrapper.properties | 00277a3d65ef2a64898901426eee5dee2ce7c38b |
| play-services-asterism/build.gradle | 0f73a6901ca3bdcbd85e023b5a8b2f1fc0ed7ab3 |
| play-services-asterism/core/build.gradle | e37fe498f4330a205f3a4b5e1b412c8a405125ee |
| play-services-constellation/build.gradle | f2bacc16a6f7187a0fdf056164877e59a6d020b6 |
| play-services-constellation/core/build.gradle | 6df901984a1552c4d590fc4ec0cc14011a4731e0 |
| play-services-core/build.gradle | d22c89842e6b85ef36d9adaf61cbdee36d6670cf |
| play-services-asterism/src/main/AndroidManifest.xml | bf92ddcaf3257b8b4e3393e2ac8f3a6ef5f7444f |
| play-services-asterism/core/src/main/AndroidManifest.xml | 5031ca6820b15062abf72858efd22e116c9214ea |
| play-services-constellation/src/main/AndroidManifest.xml | 670e962e030832f34a15439a2864c8c45ffbd3ee |
| play-services-constellation/core/src/main/AndroidManifest.xml | 4b9166754e17ea9577c1b84d632992dd7f29b88e |
| .github/workflows/build.yml | 0ae962d846d9ca6623baf547c78cf57c4b055a3b |

Acceptance: static configuration mapped for the review reference; actual dependency resolution, Gradle task list, merged manifests, tests, assembly/lint, and runtime compatibility remain unqualified. A08 and F08 do not close.
