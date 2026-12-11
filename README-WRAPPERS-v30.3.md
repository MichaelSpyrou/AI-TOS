# AI-tos v30.3 — Eagle app icon

This branch is based on `ai-tos-v30.2-data-safety-installers`. It creates a new version and leaves v30.2 and all earlier branches/files unchanged.

## Changes in v30.3
- New application source: `AI-tos_Personal_Learning_Studio_v30.3.html`.
- Version and Update Manager identity advanced to v30.3.
- Added the 🦅 eagle emoji app icon source on a navy/gold tile.
- Added an icon generation script that creates Android launcher PNGs at all standard density sizes and a Windows ICO.
- Electron window and Windows installer are configured to use the eagle icon.
- Build workflow produces a new Android debug APK and Windows installer/portable EXE artifacts.

## Build and verification
- Workflow: `.github/workflows/build-v30.3-installers.yml`.
- Android output is a debug-signed APK for testing, not a production release.
- Windows EXEs are unsigned.
- CI syntax checks do not replace visual testing on the Xiaomi HyperOS device or Windows 11.
- The emoji glyph rendering depends on the platform emoji font; the Android workflow installs Noto Color Emoji before generating launcher assets.

## Data safety
This icon/version update does not migrate or merge local data and does not change Dropbox synchronization behavior. The new Android wrapper still has a separate local IndexedDB store. Do not sync the empty v30.3 installation over the existing Dropbox dataset. First export a JSON backup from the old working version, then import it into the new installation and verify it locally before reconnecting Dropbox.

The v30.2 data-safety limitations remain: Dropbox is timestamp/last-writer-wins and has not been validated with a disposable multi-device test account. Debug APK signing is not suitable for guaranteed in-place upgrades; a persistent private release keystore is required.
