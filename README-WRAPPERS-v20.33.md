# AI-tos v20.33 — Android APK & Windows EXE wrappers

This branch contains reproducible wrapper project sources. It does NOT contain compiled or signed APK/EXE binaries.

## Included
- Versioned v20.33 HTML application.
- Capacitor 7 configuration for Android.
- Electron configuration for Windows installer and portable EXE.
- Script to copy the versioned HTML into the generated web asset folder.

## Requirements
- Node.js 20+ and npm.
- Android: Android Studio, Android SDK, JDK 21.
- Windows packaging: build on Windows 10/11. No signing certificate is configured.

## Android APK
From the repository folder in PowerShell:

    npm install
    npm run android:add
    npm run android:sync
    npm run android:open

Allow Gradle sync in Android Studio and build/install the debug APK. Or run:

    npm run android:debug

Expected output:
android/app/build/outputs/apk/debug/app-debug.apk

Copy the APK to the Xiaomi by USB and install it. Android may require enabling installation permission for the file manager. A release APK requires a private signing key; never commit that key.

## Windows EXE
On Windows 10/11:

    npm install
    npm run win:run
    npm run win:dist

Installer and portable executable are written under dist/. The installer is unsigned, so SmartScreen may show an unrecognized-app warning.

## Data and Dropbox safety — read before first use
The app logic is shared, but each runtime has its own browser storage origin/profile:
- Existing Chrome/Edge data is NOT automatically imported into Android or Windows wrappers.
- Android Capacitor WebView and Electron have separate IndexedDB stores.
- Installing a wrapper does not itself migrate or delete browser data.
- Export a backup from the existing app first. Test importing that backup into each wrapper before relying on it.
- Do not connect a production Dropbox account during initial testing. Use a disposable Dropbox test folder/account and verify upload, download, conflicts, backup, and explicit-delete behavior.

The v20.32 Dropbox deletion/tombstone changes have not yet passed a full multi-device test matrix. This release does not claim Dropbox sync is proven safe.

## Limitations
- iPad/iPadOS wrapper is not included.
- Dropbox OAuth and external-browser hand-off must be tested on a physical Android device.
- No APK/EXE binary, release signing key, Apple signing profile, or Windows code-signing certificate is included.
- This is a buildable project scaffold, not a claim that generated binaries have been device-tested.
