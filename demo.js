// Example account for the preview. All figures, series and values are invented.
const query = new URLSearchParams(location.search), lang = query.get("lang") || "de", HOUR = 3600e3, DAY = 24 * HOUR;
const hash = (n) => { const x = Math.sin(n * 127.1 + 11.7) * 43758.5453; return x - Math.floor(x); };
const uri = (svg) => `data:image/svg+xml,${encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">${svg}</svg>`)}`;
const EARS = [`<path d="M30 30L26 8L46 20zM70 30L74 8L54 20z"/>`, `<circle cx="30" cy="20" r="9"/><circle cx="70" cy="20" r="9"/>`, `<ellipse cx="40" cy="12" rx="6" ry="14"/><ellipse cx="60" cy="12" rx="6" ry="14"/>`, `<path d="M50 2l5 10h-10z"/>`];
const figure = (hue, ear, dark = 45) => uri(`<ellipse cx="50" cy="93" rx="30" ry="6" fill="hsl(${hue} 30% 30%)" opacity=".35"/><path d="M26 90c0-22 9-34 24-34s24 12 24 34z" fill="hsl(${hue} 60% ${dark - 8}%)"/><g fill="hsl(${hue} 62% ${dark}%)">${EARS[ear % 4]}<circle cx="50" cy="38" r="24"/></g><ellipse cx="50" cy="45" rx="13" ry="10" fill="hsl(${hue} 60% 88%)"/><circle cx="41" cy="34" r="3.2" fill="#1b2328"/><circle cx="59" cy="34" r="3.2" fill="#1b2328"/><path d="M45 47q5 5 10 0" fill="none" stroke="#1b2328" stroke-width="2" stroke-linecap="round"/>`);
const player = (hue) => uri(`<ellipse cx="50" cy="92" rx="38" ry="5" fill="#000" opacity=".15"/><rect x="12" y="20" width="76" height="70" rx="16" fill="hsl(${hue} 58% 50%)"/><rect x="12" y="20" width="76" height="22" rx="14" fill="hsl(${hue} 58% 57%)"/><circle cx="50" cy="66" r="14" fill="hsl(${hue} 55% 38%)"/><circle cx="50" cy="66" r="5" fill="hsl(${hue} 55% 28%)"/>`);

const SERIES = [["Fuchs Fridolin", 24, 0, ["Das Waldfest", "Der verlorene Schlüssel", "Winter im Bau", "Die Nachtwanderung"]], ["Mondschaf Mira", 230, 1, ["Gute-Nacht-Lieder", "Sternenreise", "Die Wolkeninsel"]], ["Kapitän Klabuster", 200, 3, ["Schatz der Pinguine", "Sturm auf hoher See"]], ["Hase Hoppel", 320, 2, ["Der große Garten", "Hoppel zieht um", "Ein Freund fürs Leben"]], ["Wissen für Kleine", 145, 1, ["Dinosaurier", "Weltall", "Feuerwehr", "Unter Wasser", "Vulkane"]], ["Rasselbande", 45, 0, ["Mitsinglieder", "Bewegungslieder"]], ["Drache Donnerdaumen", 95, 3, ["Feuer und Flamme"]]];
let n = 0;
const collection = SERIES.flatMap(([series, hue, ear, titles], s) => titles.map((title, i) => {
  const chapters = Array.from({ length: 4 + Math.floor(hash(++n) * 9) }, (_, k) => ({ title: `Kapitel ${k + 1}`, seconds: Math.round(150 + hash(n * 31 + k) * 420) }));
  return { id: `T${n}`, household: "H", title, series, image: figure(hue + i * 9, ear, 40 + i * 5), locked: n % 7 === 0, language: "Deutsch", tune: null, seconds: chapters.reduce((a, c) => a + c.seconds, 0), chapters, seen: s === 6 ? new Date(Date.now() - 3 * DAY).toISOString() : s === 2 ? new Date(Date.now() - 70 * DAY).toISOString() : null };
}));

const states = {}, box = (id, name, hue, o) => {
  const e = (key, domain, state, a = {}) => { const entity_id = `${domain}.${id}_${key}`; states[entity_id] = { entity_id, state: String(state), attributes: { friendly_name: `${name} ${key}`, ...a }, last_updated: new Date().toISOString() }; return [key, entity_id]; };
  return { id, device: `d-${id}`, name, household: "H", image: player(hue), pending: o.pending, generation: "classic", tracker: "device_tracker.x", entities: Object.fromEntries([
    e("awake", "binary_sensor", o.awake ? "on" : "off"), e("awake_today", "sensor", o.today), e("last_awake", "sensor", new Date(Date.now() - o.ago * HOUR).toISOString()), e("max_volume", "select", o.volume), e("max_headphone_volume", "select", 25), e("led", "select", "on"), e("tap_direction", "select", "left"), e("tap_and_tilt", "switch", "on"),
    e("schedule", "switch", o.night ? "on" : "off"), e("schedule_headphones", "switch", "off"), e("night_start", "time", "19:00:00"), e("day_start", "time", "07:00:00"), e("night_volume", "select", 25), e("day_volume", "select", 50), e("night_led", "select", "dimmed"), e("day_led", "select", "on")]) };
};
const box2 = () => {
  const id = "neu", name = "Toniebox 2 Wohnzimmer", f = collection[4], e = (key, domain, state, a = {}) => { const entity_id = `${domain}.${id}_${key}`; states[entity_id] = { entity_id, state: String(state), attributes: { friendly_name: `${name} ${key}`, ...a }, last_updated: new Date().toISOString() }; return [key, entity_id]; }, pct = { min: 0, max: 100, step: 1 };
  return { id, device: "d-neu", name, household: "H", image: player(150), pending: false, generation: "tng", tracker: null, live: true, figure: { id: f.id, title: f.title, series: f.series, image: f.image, chapters: f.chapters }, bedtimes: [{ id: "a", name: "Schultage", sleep: "19:15", wake: "06:45", days: [] }], entities: Object.fromEntries([
    e("player", "media_player", "playing", { media_title: "Kapitel 3", media_artist: f.title, media_track: 3, media_duration: f.chapters[2].seconds, media_position: 74, media_position_updated_at: new Date().toISOString(), volume_level: 0.5 }),
    e("awake", "binary_sensor", "on"), e("awake_today", "sensor", 96), e("played_today", "sensor", 82), e("last_awake", "sensor", new Date().toISOString()), e("battery", "sensor", 68), e("charging", "binary_sensor", "off"), e("sleep_timer", "sensor", "unknown", { alarm: false }), e("sleep", "button", "unknown"),
    e("max_volume", "number", 60, pct), e("max_headphone_volume", "number", 45, pct), e("light", "number", 80, pct), e("bedtime_volume", "number", 25, pct), e("bedtime_headphone_volume", "number", 25, pct), e("bedtime_light", "number", 10, pct), e("skipping", "switch", "on"), e("scrubbing", "switch", "on"), e("bedtime_a", "switch", "on"),
    e("schedule", "switch", "off"), e("schedule_headphones", "switch", "off"), e("night_start", "time", "19:00:00"), e("day_start", "time", "07:00:00"), e("night_volume", "select", 25), e("day_volume", "select", 50)]) };
};
const tonie = (id, name, hue, ear, chapters, o = {}) => { const seconds = chapters.reduce((a, c) => a + c[1], 0), sw = (k) => { const entity_id = `switch.${id}_${k}`; states[entity_id] = { entity_id, state: "off", attributes: {} }; return [k, entity_id]; }; return { id, device: `d-${id}`, name, household: "H", image: figure(hue, ear), seconds, left: 5400 - seconds, converting: false, errors: [], tune: null, live: false, private: false, chapters: chapters.map(([title, s], i) => ({ id: `${id}${i}`, title, seconds: s, converting: false })), entities: Object.fromEntries([sw("live"), sw("private")]), ...o }; };
const data = { ok: true, configured: true, loaded: true, households: [{ id: "H", name: "Zuhause", collection_ok: true, entities: {} }], messages: [],
  boxes: [box("kiz", "Toniebox Kinderzimmer", 8, { awake: true, today: 74, ago: 0, volume: 50, night: true, pending: false }), box("reise", "Toniebox Unterwegs", 205, { awake: false, today: 0, ago: 26, volume: 25, night: false, pending: true })],
  played: query.has("v2") ? { T5: 21900, T2: 15300, oma: 9800, T9: 6100, T14: 2400 } : {}, creatives: [tonie("oma", "Omas Geschichten", 280, 1, [["Der kleine Igel", 612], ["Als Oma ein Kind war", 845], ["Gute Nacht, Mond", 498], ["Die Reise nach Büsum", 1130]]), tonie("lied", "Unsere Lieder", 170, 2, [["Aufnahme vom 24. Dezember", 192], ["Schlaflied", 205], ["Geburtstagslied", 71]]), tonie("pod", "Podcast-Pirat", 0, 3, [["Folge 212: Warum ist der Himmel blau?", 1625], ["Folge 211: Wie schlafen Wale?", 1744], ["Folge 210: Woher kommt der Wind?", 1810]]), tonie("leer", "Grüner Tonie", 120, 0, [])] };

if (query.has("v2")) data.boxes = [box2(), data.boxes[0]];

const history = (id) => { const rows = [], now = Date.now(), s = id.includes("reise") ? 5 : 1; for (let t = Math.floor((now - 731 * DAY) / HOUR) * HOUR; t < now - HOUR; t += HOUR) { const d = new Date(t), h = d.getHours(), we = d.getDay() % 6 === 0, p = s === 1 ? { 6: .25, 7: .45, 9: we ? .6 : 0, 10: we ? .5 : 0, 15: .3, 16: .5, 17: .45, 18: .6, 19: .8, 20: .35 }[h] || .02 : { 8: we ? .3 : 0, 9: we ? .35 : 0, 14: .12, 15: .15 }[h] || 0, r = hash(t / HOUR + s); rows.push({ start: t, end: t + HOUR, change: r < p ? Math.round(12 + hash(t / HOUR * 3 + s) * 46) : 0 }); } return rows; };

export function createDemo(card, dark) {
  let send = () => {}; const push = () => { card.hass = make(); send({ data: structuredClone(data) }); };
  const make = () => ({ language: lang, locale: { language: lang, time_format: "language" }, themes: { darkMode: dark() }, config: { time_zone: "Europe/Berlin" }, user: { is_admin: true }, states: { ...states }, connection,
    auth: { expired: false, data: { access_token: "" } }, hassUrl: (x) => x,
    callWS: async (m) => ({ [m.statistic_ids[0]]: history(m.statistic_ids[0]).filter((r) => r.start >= Date.parse(m.start_time)) }),
    callService: async (domain, service, d) => {
      const s = d.entity_id && states[d.entity_id], c = data.creatives.find((x) => x.device === d.device_id);
      if (s) states[d.entity_id] = { ...s, state: domain === "media_player" ? { media_pause: "paused", media_play: "playing" }[service] || s.state : domain === "switch" ? (service === "turn_on" ? "on" : "off") : domain === "time" ? d.time : domain === "number" ? String(d.value) : domain === "button" ? "x" : d.option };
      if (service === "volume_set") states[d.entity_id].attributes = { ...s.attributes, volume_level: d.volume_level };
      if (service === "sleep_timer") states["sensor.neu_sleep_timer"] = { ...states["sensor.neu_sleep_timer"], state: d.minutes ? new Date(Date.now() + d.minutes * 60e3).toISOString() : "unknown" };
      if (service === "edit_chapters") { c.chapters = c.chapters.filter((x) => !d.remove.includes(x.id)).sort((a, b) => d.order.indexOf(a.id) - d.order.indexOf(b.id)).map((x) => ({ ...x, title: d.titles[x.id] || x.title })); }
      if (service === "sort_chapters") c.chapters = [...c.chapters].sort((a, b) => (d.order === "title" ? a.title.localeCompare(b.title) : Math.random() - 0.5));
      if (service === "clear") c.chapters = [];
      if (c) { c.seconds = c.chapters.reduce((a, x) => a + x.seconds, 0); c.left = 5400 - c.seconds; }
      if (service === "set_lock") { const x = collection.find((y) => y.id === d.tonie_id); x.locked = d.locked; send({ collection: structuredClone(collection) }); }
      push();
    } });
  const connection = { subscribeMessage: async (f) => { send = f; f({ data: structuredClone(data), collection: structuredClone(collection) }); return () => {}; } };
  card.hass = make(); return () => { card.hass = make(); };
}
