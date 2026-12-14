# AI-tos v30.32

HTML-only update based on the working v30.29 branch. It does not change the Android shell or require APK replacement.

## Changes
- Keeps an explicitly selected local "6ο έτος" preference from being silently overwritten by a conflicting Dropbox preference.
- If Dropbox has a conflicting value, the existing remote file is backed up and the explicit local preference is reconciled back to Dropbox.
- Makes the local-save / Dropbox-sync status visible on narrow screens.
- Distinguishes HTTP 501 Not Implemented from temporary Gemini availability errors and exposes the API detail.
- Gives a clearer error when chapter JSON remains incomplete after the retry.

## Publishing
The workflow validates the HTML and inline JavaScript, then publishes the SHA-256 manifest to `main` for the in-app HTML updater. Minimum shell version remains 30.8, compatible with the installed updater in v30.29.
