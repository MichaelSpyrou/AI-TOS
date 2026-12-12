# AI-tos v30.4 — Eagle app icon

This branch is based on `ai-tos-v30.2-data-safety-installers`. It creates a new version and leaves v30.2 and all earlier branches/files unchanged.

## Changes in v30.4
- Mobile header now shows only Home, Study, Library, and a 44px dropdown control; Analytics, Calendar, Settings, Search, and the remaining tools are inside the expandable menu.
- Corrected the mobile header's safe-area padding so the top inset is not overwritten by a later padding shorthand. The reading content typography and layout are unchanged.
- Increased mobile navigation hit areas and separated the menu options into full-width rows.
- Increased the in-app eagle glyph size and specified emoji-font fallbacks.
- New application source: `AI-tos_Personal_Learning_Studio_v30.4.html`.
- Version and Update Manager identity advanced to v30.4.
- Added the standalone 🦅 emoji as a transparent icon with no tile, border, or background.
- Added an icon generation script using Noto Color Emoji to render Android launcher PNGs and a Windows ICO with transparent backgrounds, plus Android adaptive-icon resources.
- Electron window and Windows installer are configured to use the eagle icon.
- Build workflow produces a new Android debug APK and Windows installer/portable EXE artifacts.

## Build and verification
- Workflow: `.github/workflows/build-v30.4-installers.yml`.
- Android output is a debug-signed APK for testing, not a production release.
- Windows EXEs are unsigned.
- CI syntax checks do not replace visual testing on the Xiaomi HyperOS device or Windows 11.
- The build uses Noto Color Emoji to render the actual color emoji glyph into transparent PNG/ICO assets; Android adaptive icons use a transparent background layer.
- Mobile header now reserves top cutout/safe-area space and gives primary tab controls a 44px touch target.

## Data safety
This icon/version update does not migrate or merge local data and does not change Dropbox synchronization behavior. The new Android wrapper still has a separate local IndexedDB store. Do not sync the empty v30.4 installation over the existing Dropbox dataset. First export a JSON backup from the old working version, then import it into the new installation and verify it locally before reconnecting Dropbox.

The v30.2 data-safety limitations remain: Dropbox is timestamp/last-writer-wins and has not been validated with a disposable multi-device test account. Debug APK signing is not suitable for guaranteed in-place upgrades; a persistent private release keystore is required.
