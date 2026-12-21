/**
 * AI-TOS Cloudflare Workers AI image endpoint.
 * Does not persist prompts or generated images. No logging, KV, R2, AI Gateway,
 * or other storage is used by this Worker.
 */
const MODEL = "@cf/black-forest-labs/flux-1-schnell";
const REFERENCE_MODEL = "black-forest-labs/flux-3.1-image";
const DEFAULT_ORIGIN = "https://michaelspyrou.github.io";

function corsHeaders(origin, allowedOrigin) {
  return {
    "Access-Control-Allow-Origin": origin === allowedOrigin ? origin : "null",
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type, X-AITOS-Key",
    "Access-Control-Max-Age": "86400",
    "Vary": "Origin"
  };
}

export default {
  async fetch(request, env) {
    const origin = request.headers.get("Origin") || "";
    const configuredOrigin = env.AITOS_ALLOWED_ORIGIN || DEFAULT_ORIGIN;
    const allowedOrigin = configuredOrigin.endsWith("/") ? configuredOrigin.slice(0, -1) : configuredOrigin;
    const cors = corsHeaders(origin, allowedOrigin);
    const respond = (data, status = 200) => new Response(JSON.stringify(data), {
      status,
      headers: { ...cors, "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store" }
    });

    if (request.method === "OPTIONS") {
      if (origin !== allowedOrigin) return respond({ error: "Origin not allowed." }, 403);
      return new Response(null, { status: 204, headers: cors });
    }
    if (request.method !== "POST") return respond({ error: "Method not allowed." }, 405);
    if (origin !== allowedOrigin) return respond({ error: "Origin not allowed." }, 403);
    if (!env.AI) return respond({ error: "Workers AI binding (AI) is not configured." }, 503);
    if (!env.AITOS_ACCESS_KEY) return respond({ error: "Worker access secret is not configured." }, 503);

    const suppliedKey = request.headers.get("X-AITOS-Key") || "";
    if (suppliedKey.length !== env.AITOS_ACCESS_KEY.length ||
        !timingSafeEqual(suppliedKey, env.AITOS_ACCESS_KEY)) {
      return respond({ error: "Invalid Worker access key." }, 401);
    }

    const contentLength = Number(request.headers.get("Content-Length") || 0);
    if (contentLength > 8000000) return respond({ error: "Request too large." }, 413);

    let body;
    try { body = await request.json(); }
    catch { return respond({ error: "Invalid JSON request." }, 400); }

    const prompt = typeof body.prompt === "string" ? body.prompt.trim() : "";
    if (!prompt || prompt.length > 2048) {
      return respond({ error: "Prompt must contain 1–2048 characters." }, 400);
    }

    const suppliedReferences = Array.isArray(body.referenceImages) ? body.referenceImages : [];
    if (suppliedReferences.length > 3) return respond({ error: "A maximum of 3 reference images is allowed." }, 400);
    const referenceImages = [];
    let totalReferenceLength = 0;
    for (const item of suppliedReferences) {
      if (typeof item !== "string" || !item.startsWith("data:image/") || !item.includes(";base64,")) return respond({ error: "Reference images must be base64 image data URIs." }, 400);
      const encoded = item.slice(item.indexOf(",") + 1);
      if (!/^[A-Za-z0-9+/=]+$/.test(encoded) || encoded.length > 3000000) return respond({ error: "Invalid or oversized reference image." }, 400);
      totalReferenceLength += encoded.length;
      referenceImages.push(encoded);
    }
    if (totalReferenceLength > 6500000) return respond({ error: "Reference images exceed the total size limit." }, 413);

    try {
      const result = referenceImages.length
        ? await env.AI.run(REFERENCE_MODEL, { prompt, images: referenceImages })
        : await env.AI.run(MODEL, { prompt, steps: 4 });
      if (!result || typeof result.image !== "string" || !result.image) {
        return respond({ error: "The image model returned no image." }, 502);
      }
      return respond({ dataURI: "data:image/jpeg;base64," + result.image, mimeType: "image/jpeg" });
    } catch (error) {
      return respond({ error: "Image generation failed: " + String(error?.message || error).slice(0, 240) }, 502);
    }
  }
};

function timingSafeEqual(a, b) {
  let diff = 0;
  for (let i = 0; i < a.length; i++) diff |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return diff === 0;
}
