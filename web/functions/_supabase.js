// Shared helpers for the /api functions. Not a route (exports no onRequest).
// Settings come from Cloudflare Pages → Settings → Variables and Secrets:
//   SUPABASE_URL   e.g. https://abcd1234.supabase.co
//   SUPABASE_KEY   the anon (public) key; the service_role key also works, store it as a Secret
//   BUCKET         optional, defaults to vejini-photos
//   ICAL_VILLA     optional, Booking/Airbnb iCal links for the villa (space or comma separated)
//   ICAL_COTTAGE   optional, the same for the wood cabin

export const IMAGE_RE = /\.(jpe?g|png|webp)$/i;

export function cfg(env) {
  const url = (env.SUPABASE_URL || "").replace(/\/+$/, "");
  const key = env.SUPABASE_KEY || env.SUPABASE_ANON_KEY || "";
  if (!url || !key) throw new Error("SUPABASE_URL / SUPABASE_KEY are not set");
  return { url, key, bucket: env.BUCKET || "vejini-photos" };
}

export function headers(key) {
  return { apikey: key, Authorization: "Bearer " + key, "Content-Type": "application/json" };
}

export async function listFolder(c, prefix) {
  const r = await fetch(`${c.url}/storage/v1/object/list/${c.bucket}`, {
    method: "POST",
    headers: headers(c.key),
    body: JSON.stringify({ prefix, limit: 1000, offset: 0, sortBy: { column: "name", order: "asc" } }),
  });
  if (!r.ok) throw new Error(`storage list ${prefix}: ${r.status}`);
  return r.json();
}

export const publicUrl = (c, path) =>
  `${c.url}/storage/v1/object/public/${c.bucket}/${path.split("/").map(encodeURIComponent).join("/")}`;

export function json(data, status = 200, maxAge = 120) {
  return new Response(JSON.stringify(data), {
    status,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Cache-Control": status === 200 ? `public, max-age=${maxAge}` : "no-store",
    },
  });
}

// Serve from Cloudflare's edge cache when possible, so most visitors never wait for Supabase.
export async function cached(context, ttl, build) {
  const cache = caches.default;
  const key = new Request(new URL(context.request.url).toString(), { method: "GET" });
  const hit = await cache.match(key);
  if (hit) return hit;
  const res = await build();
  if (res.status === 200) {
    const copy = new Response(res.body, res);
    copy.headers.set("Cache-Control", `public, max-age=${ttl}`);
    context.waitUntil(cache.put(key, copy.clone()));
    return copy;
  }
  return res;
}
