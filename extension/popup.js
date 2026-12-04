// The toolbar menu: one row per team (what's on, and a way straight into a
// live game), and a shortcut to SEG+. No scores here, ever.
(() => {
  const api = globalThis.browser || globalThis.chrome;
  const HOME = "https://www.segplus.com/";
  const open = (url) => {
    try { api.tabs.create({ url }); } catch (e) { window.open(url, "_blank"); }
    window.close();
  };
  const teams = {
    mammoth: { sport: "hockey/nhl", abbr: "UTA", live: false },
    jazz: { sport: "basketball/nba", abbr: "UTAH", live: false },
  };
  document.getElementById("home").addEventListener("click", () => open(HOME));
  for (const key of Object.keys(teams)) {
    const btn = document.getElementById(key);
    // Live: SEG+ opens and the extension takes it from there. Otherwise just SEG+.
    btn.addEventListener("click", () => open(teams[key].live ? HOME + "#segfix-live-" + key : HOME));
    status(key, btn.querySelector(".tx span"));
  }
  async function status(key, line) {
    const t = teams[key];
    try {
      const r = await fetch(`https://site.api.espn.com/apis/site/v2/sports/${t.sport}/teams/${t.abbr}/schedule`);
      const j = await r.json();
      const now = Date.now();
      let live = null, next = null;
      for (const ev of j.events || []) {
        const comp = ev.competitions && ev.competitions[0];
        const state = comp && comp.status && comp.status.type && comp.status.type.state;
        const at = Date.parse(ev.date);
        if (state === "in") live = ev;
        else if (state === "pre" && at > now - 3 * 3600e3 && (!next || at < Date.parse(next.date))) next = ev;
      }
      const vs = (ev) => {
        const cs = ev.competitions[0].competitors;
        const us = cs.find((c) => c.team.abbreviation === t.abbr) || cs[0];
        const them = cs.find((c) => c !== us);
        return (us.homeAway === "home" ? "vs " : "at ") + (them.team.shortDisplayName || them.team.displayName);
      };
      if (live) {
        t.live = true;
        line.className = "live";
        line.textContent = "Live now " + vs(live) + ". Watch";
      } else if (next) {
        const d = new Date(next.date);
        const day = d.toDateString() === new Date().toDateString() ? "Today" : d.toLocaleDateString([], { weekday: "short", month: "short", day: "numeric" });
        line.textContent = `${day}, ${d.toLocaleTimeString([], { hour: "numeric", minute: "2-digit" })} ${vs(next)}`;
      } else {
        line.textContent = "Nothing scheduled";
      }
    } catch (e) {
      line.textContent = "Open SEG+";
    }
  }
})();
