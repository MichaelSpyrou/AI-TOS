# AI-TOS Cloudflare image generator

This Worker connects the AI-TOS PWA to Cloudflare Workers AI using FLUX.1 Schnell for text-to-image and FLUX 3.1 Image when a character reference sheet is supplied.

## Privacy and data flow

- The PWA first creates a chapter-grounded visual brief using its existing Gemini workflow.
- Prompts are limited to 2,048 characters before inference.
- Comics first create a character reference sheet with FLUX.1 Schnell, then send that sheet as a visual reference to each scene using FLUX 3.1 Image. The Worker accepts up to 3 base64 image references per request.
- The Worker forwards the prompt (and optional image references) to Workers AI and returns the generated JPEG as a data URI.
- This Worker does not write prompts or images to KV, R2, D1, Durable Objects, logs, or AI Gateway.
- The Worker does not retain the prompt or image after returning the response.
- The generated image is then saved by AI-TOS using its existing local/Dropbox asset workflow.

Cloudflare's Workers AI privacy and retention terms apply to inference. Operational metadata
may still be processed by Cloudflare. Do not enable request-body logging or content caching.

## Dashboard setup (no terminal required)

1. Create/sign in to a Cloudflare account: https://dash.cloudflare.com/
2. Open **Workers & Pages** and create a Worker (a basic Hello World Worker is sufficient).
3. Open the Worker and choose **Edit code**. Replace the starter code with the complete contents
   of `src/index.js`, then deploy.
4. In the Worker settings, open **Bindings** and add a **Workers AI** binding named exactly
   `AI`. Save and deploy again.
5. In **Settings → Variables and Secrets**, add a secret:
   - Name: `AITOS_ACCESS_KEY`
   - Value: a long random key (at least 32 characters). Generate one in the AI-TOS image panel
     or use another password manager. Never publish it in GitHub.
6. Optionally add a plain-text variable `AITOS_ALLOWED_ORIGIN` if your AI-TOS site uses a
   different origin. The default allowed origin is `https://michaelspyrou.github.io`.
   Use only the origin (scheme + host), with no path.
7. Deploy the Worker. Copy its HTTPS `workers.dev` URL.
8. In AI-TOS → Learning tools → AI image, paste the Worker URL and the exact same access key,
   then choose **Save connection on this device**.

If you regenerate the access key in AI-TOS, update the Cloudflare Worker secret to the same
value and redeploy. The key is stored in this browser's localStorage and is not committed to
the repository.

## Wrangler alternative

From this directory:

```bash
npm install --save-dev wrangler
npx wrangler login
npx wrangler secret put AITOS_ACCESS_KEY
npx wrangler deploy
```

The `wrangler.toml` file already declares the Workers AI binding named `AI`.
For a custom origin, add `AITOS_ALLOWED_ORIGIN` as a Worker variable before deployment.

## Limits

Workers AI's current Free allocation is 10,000 Neurons per day, shared across Workers AI
usage on the account. Requests fail after the daily free allocation is exhausted. Check the
Cloudflare dashboard for current usage and pricing. FLUX 3.1 reference-image inference may use different Workers AI allocation and billing from FLUX.1 Schnell. Check the Cloudflare dashboard before repeated comic runs. This endpoint does not request custom aspect ratios.
