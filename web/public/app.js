/* Villa Vejini — public site.
   Photos and calendar come from Supabase through /api/* functions (see /functions).
   If those are not reachable (e.g. local preview), the page falls back to demo pictures. */
(function () {
  "use strict";

  // ------------------------------------------------------------
  // SETTINGS — change these for another property
  // ------------------------------------------------------------
  const CONFIG = {
    name: "Villa Vejini",
    whatsapp: "995599986445",
    map: { lat: 41.847355, lng: 44.846813 },
    stays: {
      villa: {
        storage: "villa", faq: "villa", waName: "Villa", hue: 150,
        booking: "https://www.booking.com/hotel/ge/villa-vejini-mamkoda1.en-gb.html?aid=1263239",
        airbnb: "https://www.airbnb.com/rooms/878094584673757643",
      },
      cabin: {
        storage: "cottage", faq: "cabin", waName: "Wood Cabin", hue: 28,
        booking: "https://www.booking.com/hotel/ge/villa-vejini-cabin-mamkoda1.en-gb.html?aid=1263239",
        airbnb: "https://www.airbnb.com/rooms/878994525346748095",
      },
    },
  };

  const TEXT = {
    GE: {
      subtitle: "სიმშვიდე, ბუნება და დაუვიწყარი დასვენება",
      place: "მამკოდა, ვეჯინი · თბილისის ეროვნული პარკის მახლობლად",
      villa: "ვილა", cabin: "ხის კოტეჯი",
      villa_desc: "კომფორტული დასვენება ოჯახისა და მეგობრებისთვის",
      cabin_desc: "მყუდრო გარემო წყვილებისთვის",
      villa_facts: ["6–7 სტუმარი", "3 საძინებელი", "აუზი", "ჯაკუზი", "საუნა", "ბუხარი"],
      cabin_facts: ["2 სტუმარი", "შიდა და გარე ჯაკუზი", "საუნა", "ბუხარი", "კერძო ეზო"],
      choose: "აირჩიეთ საცხოვრებელი",
      choose_lead: "ორი სრულად იზოლირებული საცხოვრებელი, თითოეულს საკუთარი ეზოთი.",
      explore: "დეტალურად →",
      book_now: "დაჯავშნა",
      see_stays: "საცხოვრებლები",
      gallery: "ფოტოები", photos: "ფოტო",
      calendar: "თავისუფალი თარიღები",
      cal_note: "კალენდარი საინფორმაციოა. ზუსტი ხელმისაწვდომობა დაადასტურეთ დაჯავშნისას.",
      cal_error: "კალენდარი დროებით მიუწვდომელია — თარიღები შეამოწმეთ Booking-ზე ან მოგვწერეთ WhatsApp-ზე.",
      cal_demo: "სადემონსტრაციო რეჟიმი: დაკავებული დღეები საიტზე განთავსების შემდეგ გამოჩნდება.",
      free: "თავისუფალი", busy: "დაკავებული",
      ask: "გაქვთ კითხვა?",
      ask_lead: "დაწერეთ თქვენი სიტყვებით — პასუხს მყისიერად მიიღებთ.",
      ask_ph: "მაგ.: ძაღლი შეიძლება?",
      send: "კითხვა",
      hello: "გამარჯობა! რისი გაგება გსურთ? დაწერეთ კითხვა ან აირჩიეთ ქვემოთ.",
      also: "შეიძლება გაინტერესებთ:",
      unsure: "ზუსტი პასუხი ვერ ვიპოვე. მოგვწერეთ WhatsApp-ზე და მფლობელი სწრაფად გიპასუხებთ.",
      all_q: "ყველა კითხვა და პასუხი",
      reserve: "დაჯავშნა",
      reserve_lead: "დაგვიკავშირდით პირდაპირ ან დაჯავშნეთ სასურველი პლატფორმით.",
      wa: "WhatsApp", booking: "Booking.com", airbnb: "Airbnb",
      location: "როგორ მოგვაგნოთ",
      location_lead: "თბილისიდან, გლდანის გასასვლელიდან დაახლოებით 3 კმ.",
      directions: "მარშრუტი Google Maps-ში",
      home: "← მთავარი",
      wa_msg: "გამარჯობა! მსურს Villa Vejini-ში დაჯავშნა. საცხოვრებელი: {stay}",
      months: ["იანვარი","თებერვალი","მარტი","აპრილი","მაისი","ივნისი","ივლისი","აგვისტო","სექტემბერი","ოქტომბერი","ნოემბერი","დეკემბერი"],
      wd: ["ორ","სა","ოთ","ხუ","პა","შა","კვ"],
    },
    EN: {
      subtitle: "Peace, nature and an unforgettable stay",
      place: "Mamkoda, Vejini · next to Tbilisi National Park",
      villa: "Villa", cabin: "Wood Cabin",
      villa_desc: "A comfortable stay for families and friends",
      cabin_desc: "A cozy escape for couples",
      villa_facts: ["6–7 guests", "3 bedrooms", "Pool", "Jacuzzi", "Sauna", "Fireplace"],
      cabin_facts: ["2 guests", "Indoor & outdoor jacuzzi", "Sauna", "Fireplace", "Private yard"],
      choose: "Choose your stay",
      choose_lead: "Two fully separate places to stay, each with its own private yard.",
      explore: "View details →",
      book_now: "Book now",
      see_stays: "Our stays",
      gallery: "Photos", photos: "photos",
      calendar: "Availability",
      cal_note: "The calendar is for guidance. Final availability is confirmed when you book.",
      cal_error: "The calendar is temporarily unavailable — please check Booking.com or message us on WhatsApp.",
      cal_demo: "Demo mode: booked days will appear once the site is deployed.",
      free: "Available", busy: "Booked",
      ask: "Have a question?",
      ask_lead: "Type it in your own words — get an instant answer.",
      ask_ph: "e.g. Can we bring a dog?",
      send: "Ask",
      hello: "Hello! What would you like to know about the {stay}? Type a question or pick one below.",
      also: "You might also ask:",
      unsure: "I couldn't find an exact answer. Message us on WhatsApp and the owner will reply quickly.",
      all_q: "All questions and answers",
      reserve: "Book your stay",
      reserve_lead: "Contact us directly or book on your favourite platform.",
      wa: "WhatsApp", booking: "Booking.com", airbnb: "Airbnb",
      location: "Find us",
      location_lead: "About 3 km from the Tbilisi exit on the Gldani side.",
      directions: "Directions in Google Maps",
      home: "← Home",
      wa_msg: "Hello! I would like to make a reservation at Villa Vejini. Accommodation: {stay}",
      months: ["January","February","March","April","May","June","July","August","September","October","November","December"],
      wd: ["Mo","Tu","We","Th","Fr","Sa","Su"],
    },
  };

  const ICON = {
    wa: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm5.8 14.1c-.2.7-1.4 1.3-2 1.4-.5.1-1.2.1-1.9-.1a17 17 0 0 1-1.7-.6 13.4 13.4 0 0 1-5.2-4.6c-.6-.8-1-1.8-1-2.8 0-1 .5-1.6.8-1.9.2-.2.5-.3.7-.3h.5c.2 0 .4 0 .6.5l.8 2c.1.2.1.4 0 .5l-.3.5-.4.4c-.1.1-.3.3-.1.6.2.3.7 1.2 1.6 2 1.1 1 2 1.3 2.3 1.4.3.1.5.1.6-.1l.9-1c.2-.3.4-.2.6-.1l1.9.9c.3.1.5.2.5.3.1.2.1.7-.2 1.4Z"/></svg>',
    cal: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/></svg>',
  };

  // ------------------------------------------------------------
  // STATE
  // ------------------------------------------------------------
  const store = {
    get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
    set(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* storage unavailable */ } },
  };
  const urlLang = new URLSearchParams(location.search).get("lang");
  let lang = (urlLang || store.get("vv_lang") || "GE").toUpperCase();
  if (!TEXT[lang]) lang = "GE";
  let T = TEXT[lang];

  const state = {
    photos: null,     // {villa:[url], cottage:[url], logo, cover}
    demo: false,
    faq: null,
    avail: {},        // storage -> {blocked:Set} | "error"
    monthOffset: 0,
  };

  const $ = (s, r = document) => r.querySelector(s);
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const fill = (s, o) => s.replace(/\{(\w+)\}/g, (_, k) => o[k] ?? "");

  // ------------------------------------------------------------
  // DATA
  // ------------------------------------------------------------
  async function getJSON(url, ms = 8000) {
    const ctl = new AbortController();
    const timer = setTimeout(() => ctl.abort(), ms);
    try {
      const r = await fetch(url, { signal: ctl.signal });
      if (!r.ok) throw new Error(r.status);
      return await r.json();
    } finally { clearTimeout(timer); }
  }

  const photosReady = getJSON("/api/photos").then((d) => { state.photos = d; })
    .catch(() => { state.demo = true; state.photos = { villa: [], cottage: [] }; });

  const faqReady = getJSON("faq.json").then((d) => { state.faq = d; }).catch(() => { state.faq = { villa: {}, cabin: {} }; });

  function loadAvailability(storage) {
    if (state.avail[storage]) return Promise.resolve();
    return getJSON("/api/availability?stay=" + storage)
      .then((d) => { state.avail[storage] = { blocked: new Set(d.blocked || []) }; })
      .catch(() => { state.avail[storage] = state.demo ? "demo" : "error"; });
  }

  // ------------------------------------------------------------
  // PLACEHOLDER ART (shown until real photos exist)
  // ------------------------------------------------------------
  function art(hue, seed = 0) {
    const s = (n) => ((Math.sin(seed * 9.13 + n) + 1) / 2);
    const sky = `hsl(${hue + 180 * 0 + 10 * s(1)},35%,${78 + 8 * s(2)}%)`;
    const far = `hsl(${hue},22%,${52 + 8 * s(3)}%)`;
    const near = `hsl(${hue},30%,${30 + 6 * s(4)}%)`;
    const y1 = 120 + 30 * s(5), y2 = 170 + 25 * s(6);
    return `<svg class="ph-art" viewBox="0 0 400 300" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
      <rect width="400" height="300" fill="${sky}"/>
      <circle cx="${80 + 240 * s(7)}" cy="${60 + 20 * s(8)}" r="22" fill="#fff6e4" opacity=".85"/>
      <path d="M0 ${y1} L${90 + 40 * s(9)} ${y1 - 60} L${200} ${y1 - 10} L${290 + 30 * s(10)} ${y1 - 70} L400 ${y1 - 5} V300 H0Z" fill="${far}"/>
      <path d="M0 ${y2} Q120 ${y2 - 40} 220 ${y2 - 5} T400 ${y2 - 15} V300 H0Z" fill="${near}"/>
      <g fill="#fffaf2" opacity=".9"><rect x="${150 + 60 * s(11)}" y="${y2 - 38}" width="70" height="34" rx="2"/><path d="M${144 + 60 * s(11)} ${y2 - 36} l41 -26 l41 26z"/></g>
    </svg>`;
  }

  function img(url, alt, hue, seed, eager) {
    return url
      ? `<img src="${esc(url)}" alt="${esc(alt)}" ${eager ? 'fetchpriority="high"' : 'loading="lazy"'} decoding="async">`
      : art(hue, seed);
  }

  // ------------------------------------------------------------
  // WHATSAPP / BOOKING
  // ------------------------------------------------------------
  const waLink = (stayKey) => "https://wa.me/" + CONFIG.whatsapp + "?text=" +
    encodeURIComponent(fill(T.wa_msg, { stay: stayKey ? CONFIG.stays[stayKey].waName : "Villa / Wood Cabin" }));

  function bookingButtons(key) {
    const s = CONFIG.stays[key];
    return `<div class="book">
      <a class="btn btn-wa" href="${waLink(key)}" target="_blank" rel="noopener">${ICON.wa}${T.wa}</a>
      ${s.booking ? `<a class="btn btn-booking" href="${s.booking}" target="_blank" rel="noopener">${T.booking}</a>` : ""}
      ${s.airbnb ? `<a class="btn btn-airbnb" href="${s.airbnb}" target="_blank" rel="noopener">${T.airbnb}</a>` : ""}
    </div>`;
  }

  // ------------------------------------------------------------
  // VIEWS
  // ------------------------------------------------------------
  function viewHome() {
    const p = state.photos || {};
    const card = (key) => {
      const s = CONFIG.stays[key];
      const first = (p[s.storage] || [])[0];
      return `<a class="card" href="#/${key}">
        <div class="ph">${img(first, T[key], s.hue, key === "villa" ? 1 : 2)}</div>
        <div class="body">
          <h3>${T[key]}</h3>
          <p>${T[key + "_desc"]}</p>
          <ul class="facts">${T[key + "_facts"].map((f) => `<li>${f}</li>`).join("")}</ul>
          <span class="more">${T.explore}</span>
        </div></a>`;
    };
    return `<div class="view">
      <section class="hero">
        ${p.cover ? `<img class="bg" src="${esc(p.cover)}" alt="" fetchpriority="high">` : `<div class="bg">${art(150, 3)}</div>`}
        <div class="wrap">
          <h1>${CONFIG.name}</h1>
          <p>${T.subtitle}</p>
          <div class="cta">
            <a class="btn btn-main" href="#stays">${T.see_stays}</a>
            <a class="btn btn-light" href="${waLink()}" target="_blank" rel="noopener">${ICON.wa}${T.book_now}</a>
          </div>
        </div>
      </section>
      <section id="stays"><div class="wrap">
        <h2>${T.choose}</h2><p class="lead">${T.choose_lead}</p>
        <div class="cards">${card("villa")}${card("cabin")}</div>
      </div></section>
      ${locationBlock()}
    </div>`;
  }

  function locationBlock() {
    const { lat, lng } = CONFIG.map;
    return `<section class="sand"><div class="wrap">
      <h2>${T.location}</h2><p class="lead">${T.place}. ${T.location_lead}</p>
      <iframe class="map" title="Map" loading="lazy" src="https://www.google.com/maps?q=${lat},${lng}&output=embed"></iframe>
      <p><a class="btn btn-main" style="margin-top:16px" target="_blank" rel="noopener" href="https://www.google.com/maps/dir/?api=1&destination=${lat},${lng}">${T.directions}</a></p>
    </div></section>`;
  }

  function viewStay(key) {
    const s = CONFIG.stays[key];
    const photos = (state.photos && state.photos[s.storage]) || [];
    const shown = photos.length ? photos : Array.from({ length: 5 }, () => null);
    const tiles = shown.slice(0, 5).map((u, i) =>
      `<button type="button" data-photo="${i}" aria-label="${T.gallery} ${i + 1}">${img(u, T[key] + " " + (i + 1), s.hue, i + 4, i === 0)}</button>`).join("");
    return `<div class="view">
      <div class="wrap phead">
        <a class="back" href="#/">${T.home}</a>
        <h1>${key === "villa" ? T.villa + " Vejini" : T.cabin}</h1>
        <p>${T[key + "_desc"]} · ${T.place}</p>
        <ul class="facts">${T[key + "_facts"].map((f) => `<li>${f}</li>`).join("")}</ul>
      </div>
      <div class="wrap">
        <div class="gallery" id="gallery">${tiles}</div>
        ${photos.length > 5 ? `<div class="count"><button type="button" class="btn btn-main" data-photo="0" style="padding:9px 16px;margin-top:6px">${photos.length} ${T.photos} →</button></div>` : ""}
      </div>
      <section><div class="wrap">
        <h2>${T.calendar}</h2>
        <div id="calendar"></div>
      </div></section>
      <section class="sand"><div class="wrap">
        <h2>${T.ask}</h2><p class="lead">${T.ask_lead}</p>
        <div id="assistant"></div>
      </div></section>
      <section id="book"><div class="wrap">
        <h2>${T.reserve}</h2><p class="lead">${T.reserve_lead}</p>
        ${bookingButtons(key)}
      </div></section>
    </div>`;
  }

  // ------------------------------------------------------------
  // CALENDAR
  // ------------------------------------------------------------
  function iso(d) { return d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0"); }

  function renderCalendar(key) {
    const box = $("#calendar");
    if (!box) return;
    const storage = CONFIG.stays[key].storage;
    const a = state.avail[storage];
    if (!a) { box.innerHTML = `<p class="note">…</p>`; return; }
    const blocked = a && a.blocked ? a.blocked : new Set();
    const today = new Date(); today.setHours(0, 0, 0, 0);
    const base = new Date(today.getFullYear(), today.getMonth() + state.monthOffset, 1);
    const month = (m0) => {
      const first = new Date(base.getFullYear(), base.getMonth() + m0, 1);
      const days = new Date(first.getFullYear(), first.getMonth() + 1, 0).getDate();
      const lead = (first.getDay() + 6) % 7;
      let cells = T.wd.map((w) => `<div class="wd">${w}</div>`).join("") + "<div></div>".repeat(lead);
      for (let d = 1; d <= days; d++) {
        const dt = new Date(first.getFullYear(), first.getMonth(), d);
        const k = iso(dt);
        const cls = dt < today ? "past" : blocked.has(k) ? "busy" : "free";
        cells += `<div class="d ${cls}${+dt === +today ? " today" : ""}" title="${cls === "busy" ? T.busy : cls === "free" ? T.free : ""}">${d}</div>`;
      }
      return `<div class="month"><h4>${T.months[first.getMonth()]} ${first.getFullYear()}</h4><div class="grid7">${cells}</div></div>`;
    };
    const msg = a === "error" ? `<p class="note">${T.cal_error}</p>` : a === "demo" ? `<p class="note">${T.cal_demo}</p>` : `<p class="note">${T.cal_note}</p>`;
    box.innerHTML = `<div class="cal-head">
        <button type="button" data-cal="-1" aria-label="Previous" ${state.monthOffset <= 0 ? "disabled" : ""}>‹</button>
        <button type="button" data-cal="1" aria-label="Next" ${state.monthOffset >= 22 ? "disabled" : ""}>›</button>
      </div>
      <div class="months">${month(0)}${month(1)}</div>
      <div class="legend"><span class="l-free">${T.free}</span><span class="l-busy">${T.busy}</span></div>${msg}`;
  }

  // ------------------------------------------------------------
  // SMART FAQ ASSISTANT (no AI, no cost: fuzzy matching + synonyms)
  // ------------------------------------------------------------
  const CONCEPTS = [
    ["pets", "pet dog dogs cat cats animal ცხოველ ძაღლ კატა კატებ dzagh"],
    ["pool", "pool swim swimming აუზ ცურვ auz"],
    ["jacuzzi", "jacuzzi hot tub hottub ჯაკუზ jakuz"],
    ["sauna", "sauna საუნ"],
    ["fire", "fireplace fire ბუხარ ბუხრ buxar"],
    ["bbq", "bbq barbecue grill mtsvadi მწვად მაყალ mwvad mtsvad"],
    ["wifi", "wifi wi-fi internet ინტერნეტ ვაიფაი"],
    ["food", "breakfast food meal meals eat dinner საუზმ კვებ საჭმ ვახშ sauzm"],
    ["rest", "restaurant restaurants cafe shop რესტორან კაფე მაღაზ"],
    ["time", "check-in checkin check-out checkout arrive arrival leave time შესვლ გასვლ მოსვლ საათ ჩექ"],
    ["price", "price prices cost costs much rate ფას ღირ fasi"],
    ["where", "where location located address map სად მდებარე მისამართ"],
    ["far", "far distance km tbilisi drive შორს თბილის კმ მანძილ"],
    ["guests", "guest guests people persons capacity accommodate სტუმ ადამიან კაცი იტევ ვეტევ"],
    ["beds", "bedroom bedrooms room rooms bed beds bathroom საძინებ ოთახ საწოლ სააბაზ"],
    ["event", "event party birthday celebration wedding ღონისძ დაბადებ წვეულ ქორწ"],
    ["book", "book booking reserve reservation available availability dates free ჯავშ დაჯავშ თავისუფ თარიღ"],
    ["separate", "separate separated private privacy isolated shared together იზოლირ ცალკე გაზიარ ერთად"],
    ["yard", "yard garden outdoor outside terrace ეზო ბაღ გარე"],
    ["small", "couple small fewer 2 two three four წყვილ ორი სამი ოთხი პატარა"],
    ["more", "more extra additional third მეტი დამატებ მესამე"],
    ["who", "suitable family families friends kids children ოჯახ მეგობრ ბავშვ შესაფერ"],
  ].map(([id, words]) => [id, words.split(/\s+/)]);

  const STOP = new Set("the a an is are there do does can we i to of in at for and or any you your it this be with how what შეიძლება არის თუ არა აქვს გაქვთ რა როგორ რამდენი ჩვენ მე და ან ხომ".split(" "));

  const norm = (s) => s.toLowerCase().replace(/[^\p{L}\p{N}\s-]/gu, " ").replace(/\s+/g, " ").trim();
  const toks = (s) => norm(s).split(" ").filter((w) => w && !STOP.has(w));
  const stemEq = (a, b) => {
    if (a === b) return true;
    const n = Math.min(a.length, b.length);
    if (n < 3) return false;
    const need = Math.min(n, Math.max(4, Math.ceil(Math.min(a.length, b.length) * 0.7)));
    let i = 0; while (i < need && a[i] === b[i]) i++;
    return i >= need;
  };
  const concepts = (text) => {
    const t = norm(text);
    const words = t.split(" ");
    const found = new Set();
    for (const [id, keys] of CONCEPTS) {
      if (keys.some((k) => k.includes(" ") ? t.includes(k) : words.some((w) => w.startsWith(k) || stemEq(w, k)))) found.add(id);
    }
    return found;
  };

  function rank(query, list) {
    const qt = toks(query);
    const qc = concepts(query);
    return list.map(([q, a], i) => {
      const qq = toks(q), aa = toks(a);
      let score = 0;
      for (const w of qt) {
        if (qq.some((x) => stemEq(w, x))) score += 1;
        else if (aa.some((x) => stemEq(w, x))) score += 0.35;
      }
      const ec = concepts(q);
      for (const c of qc) if (ec.has(c)) score += 2;
      for (const c of concepts(a)) if (qc.has(c) && !ec.has(c)) score += 0.4;
      return { i, score };
    }).sort((x, y) => y.score - x.score);
  }

  function renderAssistant(key) {
    const box = $("#assistant");
    if (!box) return;
    const list = (state.faq && state.faq[CONFIG.stays[key].faq] && state.faq[CONFIG.stays[key].faq][lang]) || [];
    const quick = list.slice(1, 9);
    box.innerHTML = `<div class="ask">
        <div class="chat" id="chat" aria-live="polite"></div>
        <div class="chips">${quick.map(([q]) => `<button type="button" data-q="${esc(q)}">${esc(q)}</button>`).join("")}</div>
        <form id="askform"><label class="sr" for="askin">${T.ask}</label>
          <input id="askin" autocomplete="off" placeholder="${esc(T.ask_ph)}" maxlength="200">
          <button type="submit">${T.send}</button></form>
      </div>
      <details class="allq"><summary>${T.all_q}</summary><dl>${list.map(([q, a]) => `<dt>${esc(q)}</dt><dd>${esc(a)}</dd>`).join("")}</dl></details>`;
    const chat = $("#chat");
    const say = (html, who) => {
      const m = document.createElement("div");
      m.className = "msg " + who; m.innerHTML = html; chat.appendChild(m);
      chat.scrollTop = chat.scrollHeight;
    };
    say(esc(fill(T.hello, { stay: T[key] })), "bot");

    const answer = (text) => {
      say(esc(text), "me");
      const r = rank(text, list);
      const best = r[0];
      if (!best || best.score < 1) {
        say(`${esc(T.unsure)}<div style="margin-top:10px"><a class="btn btn-wa" style="padding:8px 14px" target="_blank" rel="noopener" href="${waLink(key)}">${ICON.wa}${T.wa}</a></div>`, "bot");
        return;
      }
      const alts = r.slice(1, 3).filter((x) => x.score >= Math.max(1, best.score * 0.6));
      say(esc(list[best.i][1]) + (alts.length ? `<div class="also">${T.also}<br>${alts.map((x) => `<button type="button" data-q="${esc(list[x.i][0])}">${esc(list[x.i][0])}</button>`).join("<br>")}</div>` : ""), "bot");
    };
    box.addEventListener("click", (e) => {
      const b = e.target.closest("[data-q]");
      if (b) answer(b.dataset.q);
    });
    $("#askform").addEventListener("submit", (e) => {
      e.preventDefault();
      const v = $("#askin").value.trim();
      if (v) { answer(v); $("#askin").value = ""; }
    });
  }

  // ------------------------------------------------------------
  // LIGHTBOX
  // ------------------------------------------------------------
  const lb = { el: $("#lightbox"), list: [], i: 0 };
  function lbShow(i) {
    if (!lb.list.length) return;
    lb.i = (i + lb.list.length) % lb.list.length;
    $("img", lb.el).src = lb.list[lb.i];
    $(".n", lb.el).textContent = (lb.i + 1) + " / " + lb.list.length;
    lb.el.classList.add("open");
  }
  const lbClose = () => lb.el.classList.remove("open");
  lb.el.addEventListener("click", (e) => {
    if (e.target.closest(".next")) lbShow(lb.i + 1);
    else if (e.target.closest(".prev")) lbShow(lb.i - 1);
    else if (e.target === lb.el || e.target.closest(".x")) lbClose();
  });
  document.addEventListener("keydown", (e) => {
    if (!lb.el.classList.contains("open")) return;
    if (e.key === "Escape") lbClose();
    if (e.key === "ArrowRight") lbShow(lb.i + 1);
    if (e.key === "ArrowLeft") lbShow(lb.i - 1);
  });
  let tx = 0;
  lb.el.addEventListener("touchstart", (e) => { tx = e.touches[0].clientX; }, { passive: true });
  lb.el.addEventListener("touchend", (e) => {
    const dx = e.changedTouches[0].clientX - tx;
    if (Math.abs(dx) > 40) lbShow(lb.i + (dx < 0 ? 1 : -1));
  });

  // ------------------------------------------------------------
  // ROUTER
  // ------------------------------------------------------------
  function route() {
    const h = location.hash.replace(/^#\/?/, "");
    return CONFIG.stays[h] ? h : "home";
  }

  function chrome(page) {
    document.documentElement.lang = lang === "GE" ? "ka" : "en";
    document.querySelectorAll("[data-lang]").forEach((b) => b.classList.toggle("on", b.dataset.lang === lang));
    document.querySelectorAll("[data-nav]").forEach((a) => {
      a.textContent = T[a.dataset.nav];
      a.classList.toggle("on", a.dataset.nav === page);
    });
    const p = state.photos || {};
    const brand = $("#brand");
    brand.querySelector("img")?.remove();
    if (p.logo) brand.insertAdjacentHTML("afterbegin", `<img src="${esc(p.logo)}" alt="">`);
    $("#foot-place").textContent = T.place;
    $("#foot-links").innerHTML = `<a class="btn btn-wa" href="${waLink(page === "home" ? null : page)}" target="_blank" rel="noopener">${ICON.wa}+995 599 98 64 45</a>`;
    const sticky = $("#sticky");
    if (page === "home") { sticky.classList.remove("show"); sticky.innerHTML = ""; }
    else {
      sticky.innerHTML = `<a class="btn btn-main" href="#book" data-jump="book">${ICON.cal}${T.book_now}</a><a class="btn btn-wa" href="${waLink(page)}" target="_blank" rel="noopener">${ICON.wa}${T.wa}</a>`;
      sticky.classList.add("show");
    }
    document.title = page === "home" ? "Villa Vejini — " + T.subtitle : (page === "villa" ? T.villa + " Vejini" : T.cabin) + " · Villa Vejini";
  }

  function render(scrollTop) {
    const page = route();
    chrome(page);
    $("#app").innerHTML = page === "home" ? viewHome() : viewStay(page);
    if (page !== "home") {
      const storage = CONFIG.stays[page].storage;
      lb.list = (state.photos && state.photos[storage]) || [];
      renderCalendar(page);
      photosReady.then(() => loadAvailability(storage)).then(() => { if (route() === page) renderCalendar(page); });
      renderAssistant(page);
    }
    if (scrollTop) window.scrollTo(0, 0);
  }

  document.addEventListener("click", (e) => {
    const l = e.target.closest("[data-lang]");
    if (l) { lang = l.dataset.lang; T = TEXT[lang]; store.set("vv_lang", lang); render(false); return; }
    const c = e.target.closest("[data-cal]");
    if (c) { state.monthOffset = Math.max(0, state.monthOffset + +c.dataset.cal); renderCalendar(route()); return; }
    const ph = e.target.closest("[data-photo]");
    if (ph && lb.list.length) { lbShow(+ph.dataset.photo); return; }
    const a = e.target.closest('a[href^="#"]:not([href^="#/"])');
    if (a) {
      e.preventDefault();
      const t = document.getElementById(a.getAttribute("href").slice(1));
      if (t) t.scrollIntoView({ behavior: "smooth" });
    }
  });

  window.addEventListener("hashchange", () => { state.monthOffset = 0; render(true); });

  render(false);
  Promise.all([photosReady, faqReady]).then(() => render(false));
})();
