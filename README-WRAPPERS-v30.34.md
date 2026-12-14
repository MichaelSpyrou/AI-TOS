# AI-tos v30.34

HTML-only update based on v30.33. Restores the original single-pass chapter-generation workflow (one complete Gemini request for the entire chapter), while retaining v30.32/v30.33 sync and Dropbox improvements.

- Chapter generation output budget: 32,000 tokens.
- Gemini 3.5 Flash-Lite documented maximum output: 65,536 tokens.
- Full chapter and quiz are validated before saving; prior saved chapter content remains intact if generation fails.
- No multi-part chapter batching or resume-by-batch workflow.
- HTML updater manifest is published by the dedicated GitHub Actions workflow.
