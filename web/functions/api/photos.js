// GET /api/photos → { villa: [url], cottage: [url], logo, cover }
// Reads the same Supabase bucket the admin panel uploads to, so new photos appear automatically.
import { cfg, listFolder, publicUrl, json, cached, IMAGE_RE } from "../_supabase.js";

export async function onRequestGet(context) {
  return cached(context, 120, async () => {
    try {
      const c = cfg(context.env);
      const [villa, cottage, site] = await Promise.all(
        ["villa", "cottage", "site"].map((p) => listFolder(c, p).catch(() => []))
      );

      const photos = (items, folder) =>
        items
          .filter((f) => f.id !== null && IMAGE_RE.test(f.name || ""))
          .sort((a, b) => a.name.localeCompare(b.name))
          .map((f) => publicUrl(c, `${folder}/${f.name}`) + "?v=" + encodeURIComponent(f.updated_at || ""));

      const siteImage = (name) => {
        const f = site.find((x) => x.name === name);
        return f ? publicUrl(c, `site/${name}`) + "?v=" + encodeURIComponent(f.updated_at || f.created_at || "") : null;
      };

      return json({
        villa: photos(villa, "villa"),
        cottage: photos(cottage, "cottage"),
        logo: siteImage("logo.png"),
        cover: siteImage("cover.jpg"),
      });
    } catch (e) {
      return json({ error: String(e.message || e) }, 500);
    }
  });
}
