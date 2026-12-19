// GET /api/availability?stay=villa|cottage → { blocked: ["2026-12-24", ...], ical_failed: 0 }
// Manual days come from the Supabase table blocked_dates (set in the admin panel),
// platform days from the Booking.com / Airbnb iCal links. Same rules as the old Streamlit app.
import { cfg, headers, json, cached } from "../_supabase.js";

const STAYS = { villa: "ICAL_VILLA", cottage: "ICAL_COTTAGE" };

function icalDays(text, fromIso) {
  const lines = text.replace(/\r?\n[ \t]/g, "").split(/\r?\n/); // unfold folded lines
  const days = new Set();
  let start = null, end = null, inEvent = false;
  const toDate = (v) => {
    const m = /(\d{4})(\d{2})(\d{2})/.exec(v);
    return m ? new Date(Date.UTC(+m[1], +m[2] - 1, +m[3])) : null;
  };
  for (const line of lines) {
    if (line.startsWith("BEGIN:VEVENT")) { inEvent = true; start = end = null; }
    else if (inEvent && line.startsWith("DTSTART")) start = toDate(line.split(":").pop());
    else if (inEvent && line.startsWith("DTEND")) end = toDate(line.split(":").pop());
    else if (line.startsWith("END:VEVENT")) {
      inEvent = false;
      if (!start) continue;
      const last = end || new Date(start.getTime() + 86400000);
      // DTEND is exclusive: the check-out day stays available.
      for (let d = new Date(start), n = 0; d < last && n < 800; d.setUTCDate(d.getUTCDate() + 1), n++) {
        const iso = d.toISOString().slice(0, 10);
        if (iso >= fromIso) days.add(iso);
      }
    }
  }
  return days;
}

export async function onRequestGet(context) {
  const stay = new URL(context.request.url).searchParams.get("stay");
  if (!STAYS[stay]) return json({ error: "stay must be villa or cottage" }, 400);

  return cached(context, 600, async () => {
    let c;
    try { c = cfg(context.env); } catch (e) { return json({ error: e.message }, 500); }
    const fromIso = new Date(Date.now() - 86400000).toISOString().slice(0, 10);

    const manual = fetch(
      `${c.url}/rest/v1/blocked_dates?select=blocked_date&accommodation=eq.${stay}&blocked_date=gte.${fromIso}`,
      { headers: headers(c.key) }
    ).then(async (r) => {
      if (!r.ok) throw new Error("blocked_dates " + r.status);
      return (await r.json()).map((x) => String(x.blocked_date).slice(0, 10));
    });

    const links = (context.env[STAYS[stay]] || "").split(/[\s,]+/).filter(Boolean);
    const platform = links.map((u) =>
      fetch(u, { signal: AbortSignal.timeout(8000), cf: { cacheTtl: 900 } })
        .then((r) => { if (!r.ok) throw new Error(r.status); return r.text(); })
        .then((t) => icalDays(t, fromIso))
    );

    let manualDays;
    try { manualDays = await manual; } catch (e) { return json({ error: String(e.message || e) }, 502); }

    const results = await Promise.allSettled(platform);
    const blocked = new Set(manualDays);
    let failed = 0;
    for (const r of results) {
      if (r.status === "fulfilled") r.value.forEach((d) => blocked.add(d));
      else failed++;
    }
    return json({ blocked: [...blocked].sort(), ical_failed: failed }, 200, 600);
  });
}

