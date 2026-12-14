# AI-tos v30.33

HTML-only update based on v30.32 (itself based on the working v30.29 line). No APK or shell replacement.

## Changes
- Chapter generation is split into sequential topic/objective batches, each with a smaller output budget.
- Each completed batch is saved locally. If a later batch or quiz fails, pressing Create lesson again resumes from the next unfinished batch rather than discarding earlier chunks.
- Quiz generation is a separate request after all theory chunks are assembled.
- Dropbox OAuth, download and upload requests retry transient network/429/5xx failures with backoff; permanent 4xx/501 errors are not blindly retried.
- Dropbox failures now report HTTP context while retaining the local save.
- Retains v30.32's mobile save status, medicalMode conflict protection and Gemini 501 diagnosis.

The workflow validates inline JavaScript and publishes the SHA-256 HTML update manifest to main for the in-app updater.
