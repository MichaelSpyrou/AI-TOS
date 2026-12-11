# AI-tos v30.1 — Update Manager foundation

This branch is based on the v20.33 wrapper scaffold. It introduces the v30.1 application version and a manual stable-release checker.

## What changed
- New application source: `AI-tos_Personal_Learning_Studio_v30.1.html`.
- Settings include an Update Manager that checks the repository's latest published stable GitHub Release.
- The checker validates the release tag format, excludes drafts/prereleases, compares numeric versions, and links to the official release page.
- Wrapper package version is now `30.1.0`; the web preparation script points to the v30.1 HTML file.

## Update behaviour and important limits
- Checks are user-initiated from Settings; there is no background polling or silent installation.
- A newer release opens its GitHub Releases page. The user must select the correct APK/EXE and approve installation through Android/Windows.
- This is a release-discovery checker, **not** an in-app binary updater or OTA asset updater.
- GitHub Releases must be published before the checker can find a new version. A branch commit alone is not a release.
- This release does not yet verify a signed manifest or SHA-256 before installation. Do not treat the release page as cryptographic verification.
- Android upgrades require a stable application ID and APKs signed with the same persistent release keystore. Losing/changing that key prevents normal in-place upgrades.
- Windows packages are not code-signed in this scaffold.
- Export a backup before updating. Do not assume data migration between browser and wrapper storage origins.

## Build
Requirements and commands are inherited from the wrapper scaffold:
- Node.js 20+
- Android Studio, Android SDK and JDK 21 for Android
- Windows 10/11 for Windows packaging

PowerShell:
```powershell
npm install
npm run android:add
npm run android:sync
npm run android:debug
```

Windows:
```powershell
npm install
npm run win:run
npm run win:dist
```

No APK/EXE binaries are compiled or included by this commit. No device/runtime testing is claimed.
