[app]
title = Constraint Analyzer
package.name = constraintanalyzer
package.domain = org.analyzer
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json
version = 0.1
requirements = python3,kivy==2.2.1
orientation = portrait
fullscreen = 0
android.permissions = INTERNET
android.api = 33
android.minapi = 21
android.sdk = 33
android.ndk = 25b
android.sdk_path = /usr/local/lib/android/sdk
android.build_tools_version = 34.0.0
android.accept_sdk_license = True
android.skip_update = True
android.archs = arm64-v8a

[buildozer]
log_level = 2
warn_on_root = 1
