# AI-tos v30.5 — mobile layout and eagle launcher icon repair

This branch is based on `ai-tos-v30.4-mobile-navigation`. It creates a new version and leaves v30.4 and all earlier branches/files unchanged.

## Changes in v30.5
- Corrected Android adaptive launcher icon resources. The v30.4 adaptive icon XML referenced `@mipmap/ic_launcher` as its own foreground, creating a recursive resource reference; v30.5 uses a separate `drawable-nodpi/aitos_eagle_foreground.png`.
- Keeps the eagle emoji alone on a transparent canvas, sized within the Android adaptive-icon safe zone.
- Reduced excessive mobile header top padding while continuing to respect the actual safe-area inset.
- Removed the extra mobile header vertical gap and hid secondary status text on narrow screens to preserve study viewport height.
- Anchored the tools dropdown directly below the arrow as an overlay, so it opens downward without pushing or covering the arrow and primary navigation.
- Removed the narrow-screen two-row navigation override; Home, Study, Library, and the arrow remain on one row.
- Preserved the reading typography, chapter layout, and study content sizing.
- New application source: `AI-tos_Personal_Learning_Studio_v30.5.html`.
- Build workflow produces a new Android debug APK and Windows installer/portable EXE artifacts.

## Build and verification
- Workflow: `.github/workflows/build-v30.5-installers.yml`.
- CI checks JavaScript syntax, Python icon generator syntax, and the non-recursive adaptive icon resource reference.
- Android output is a debug-signed APK for testing, not a production release.
- Windows EXEs are unsigned.
- No visual test on the Xiaomi HyperOS device has yet been performed. The launcher icon and spacing still require your confirmation on the phone after installation.

## Data safety
This is a presentation and launcher-resource update. It does not migrate or merge local data and does not change Dropbox synchronization behavior. The Android wrapper still has a separate local IndexedDB store. Do not sync the empty v30.5 installation over the existing Dropbox dataset. Keep the old working installation and export a JSON backup before any migration or Dropbox reconnection.

The v30.2 data-safety limitations remain: Dropbox is timestamp/last-writer-wins and has not been validated with a disposable multi-device test account. Debug APK signing is not suitable for guaranteed in-place upgrades; a persistent private release keystore is required.
