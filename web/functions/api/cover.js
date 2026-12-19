// GET /api/cover → redirects to the current cover photo (used as the preview image
// when the site link is shared on WhatsApp / Facebook).
import { cfg, listFolder, publicUrl } from "../_supabase.js";

export async function onRequestGet({ env }) {
  try {
    const c = cfg(env);
    const site = await listFolder(c, "site");
    const f = site.find((x) => x.name === "cover.jpg");
    if (f) return Response.redirect(publicUrl(c, "site/cover.jpg") + "?v=" + encodeURIComponent(f.updated_at || ""), 302);
  } catch (e) { /* fall through */ }
  return new Response("No cover image", { status: 404 });
}
