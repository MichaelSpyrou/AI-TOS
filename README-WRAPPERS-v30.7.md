# AI-tos v30.7

- Adds verified HTML-only updates from the stable manifest at `main/updates/stable.json`.
- Downloads HTML only from the repository's raw GitHub host, validates SHA-256 and version metadata, stages the update in app-local storage, and applies it on explicit restart.
- Retains the same Capacitor `https://localhost` origin and does not migrate or clear IndexedDB/localStorage study data.
- Keeps the previous staged HTML for rollback. On the first HTML-only update, rollback returns to the bundled v30.7 HTML.
- Mobile tools popover now sits above the medical toggle, palette controls and page content without expanding the header.
- Launcher icon uses the circular AI-TOS Academy eagle crest with the requested Academy motto and an ivory/gold premium tile.
- Android test package suffix is `.v307test`; it cannot replace the earlier v30.4/v30.5/v30.6 test packages.

## Update channel maintenance

The build workflow publishes the manifest to `main/updates/stable.json` only after all v30.7 build jobs pass. The manifest contains the HTML version, raw GitHub URL, minimum shell version and SHA-256 digest. Future HTML-only releases must keep the same cache-loader contract and must not change the Capacitor origin.

## Safety

Export a JSON backup before major changes. Do not reconnect a blank test app to Dropbox. The updater does not touch Dropbox or study data. It stages updates first; applying requires a user action and reload.
