# AI-tos v30.2 — Data-safe import and installer builds

This branch is based on v30.1 and leaves all earlier branches and files unchanged.

## Changes in v30.2
- New application source: `AI-tos_Personal_Learning_Studio_v30.2.html`.
- Backup import validates the top-level structure and session objects before changing live state.
- Import stages the new state, preserves the current API key and Dropbox authorization, and restores the previous in-memory state if the IndexedDB save fails.
- Import saves locally without immediately pushing the imported dataset to Dropbox.
- Removed the duplicate “Restore previous Dropbox backup” control.
- Update Manager now identifies the installed application as v30.2.

## Installer build workflow
Pushing this branch runs GitHub Actions for:
- Android debug APK (installable for testing; signed with the standard debug key).
- Windows NSIS installer and portable EXE (unsigned).

Artifacts are attached to the workflow run for download. These are test builds, not production-signed releases.

## Data safety findings and limitations
- Local application data is stored in IndexedDB. Browser, Android WebView, and Electron use separate storage origins/profiles; they do not automatically share or migrate existing data.
- The backup JSON export excludes the Gemini API key and Dropbox access tokens.
- Import now stages state before persistence, but an independent export/import test against real sample datasets and a device-level migration test are still required.
- Dropbox synchronization is still a timestamp/last-writer-wins design. It does not provide transactional multi-device conflict resolution. Simultaneous offline edits can overwrite one another.
- Dropbox sync has not been tested against a disposable Dropbox account in this build. Do not treat it as verified safe for production data.
- No automatic Dropbox push occurs immediately after importing a backup. The next ordinary save may schedule sync; make a separate backup before reconnecting multiple devices.
- The existing one-time legacy disease-card reset remains in the source; a clean migration audit is still required before trusting upgrades with historical card data.

## Build outputs and signing
- Android output: `android/app/build/outputs/apk/debug/app-debug.apk`. This is a debug-signed APK for installation/testing. It is not the final production release APK. A persistent private release keystore is required for normal in-place updates.
- Windows output: `dist/*.exe` (NSIS installer and portable executable). Packages are not Authenticode-signed.
- iPadOS is not included. A native iPad app requires Apple's signing/distribution process; this workflow does not produce an iPad installer.

## What has not been verified
- No real-device installation or visual/runtime test on Xiaomi HyperOS, iPad Pro, or Windows 11.
- No browser-to-wrapper data migration test.
- No Dropbox multi-device/conflict/deletion test.
- No production signing, signed update manifest, SHA-256 release verification, or published GitHub Release.
