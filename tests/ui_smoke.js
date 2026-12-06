// Exécute le JS de l'interface dans Node avec un faux DOM : vérifie qu'aucune vue ne plante
// et que les textes attendus s'affichent (assistant complet, 4 onglets, FR et EN).
const fs = require("fs"), vm = require("vm");
const [, , scriptFile, fixtureFile] = process.argv;
const fx = JSON.parse(fs.readFileSync(fixtureFile, "utf8"));

class El {
  constructor(tag) { this.tagName = tag.toUpperCase(); this.children = []; this.attrs = {}; this.listeners = {}; this.dataset = {}; this.hidden = false; this.className = ""; this.value = ""; this.checked = false; this.style = {}; this._text = ""; }
  // comme un vrai navigateur : tout ce qui n'est pas un noeud est converti en TEXTE ("false", "[object Object]"...)
  append(...k) { for (const c of k) this.children.push(c instanceof El || c instanceof Txt ? c : new Txt(String(c))); }
  replaceChildren(...k) { this.children = []; this.append(...k); }
  setAttribute(k, v) { this.attrs[k] = v; if (k === "hidden") this.hidden = true; if (k === "data-tab") this.dataset.tab = v; }
  getAttribute(k) { return this.attrs[k]; }
  addEventListener(ev, fn) { (this.listeners[ev] = this.listeners[ev] || []).push(fn); }
  matches() { return false; }
  set textContent(v) { this.children = [new Txt(String(v))]; }
  get textContent() { return this.children.map(c => c.textContent).join(""); }
  async click() { for (const fn of this.listeners.click || []) await fn({target: this, preventDefault() {}}); await tick(); }
}
class Txt { constructor(t) { this.textContent = t; this.nodeType = 3; } }
El.prototype.nodeType = 1;
const tick = () => new Promise(r => setTimeout(r, 30));
const visible = e => e.nodeType === 3 ? e.textContent : (e.hidden ? "" : (e.tagName === "OPTION" ? "" : e.children.map(visible).join(" ")));
const all = (e, f, out = []) => { if (e.nodeType === 1) { if (f(e)) out.push(e); e.children.forEach(c => all(c, f, out)); } return out; };

const ids = {}; for (const id of ["meta", "tabs", "run", "progress", "view", "toast", "accts", "app"]) ids[id] = new El(id === "tabs" ? "nav" : "div");
const tabButtons = ["today", "mails", "deadlines", "activity", "settings"].map(t => { const b = new El("button"); b.dataset.tab = t; return b; });
ids.tabs.children = tabButtons;
const document = {
  querySelector: s => s.includes("meta") ? {content: "tok"} : null,
  getElementById: id => ids[id],
  querySelectorAll: s => s === "#tabs button" ? tabButtons : [],
  createElement: t => new El(t), createTextNode: t => new Txt(t),
  documentElement: new El("html"), body: new El("body"), hidden: false, activeElement: {matches: () => false},
};
const posts = [];
const fetchStub = async (url, opt) => {
  const path = String(url).split("?")[0];
  if (opt && opt.method === "POST") { posts.push([path, opt.body]);
    if (path === "/api/config/save" && opt.body.includes('"setup_done"')) fx["/api/status"].setup_done = opt.body.includes('"setup_done":true'); return {ok: true, status: 200, json: async () => ({ok: true, started: true, id: 1, message: "OK", changed: [], schedule_error: "", removed: 0, plans: [], total: 0, done: 0, failed: 0, skipped: 0, errors: []})}; }
  if (!(path in fx)) return {ok: false, status: 404, json: async () => ({error: "no fixture " + path})};
  return {ok: true, status: 200, json: async () => fx[path]};
};
const sandbox = {document, window: {scrollY: 0, scrollTo() {}}, history: {replaceState() {}}, location: {hash: ""}, fetch: fetchStub,
  setInterval: () => 0, clearInterval() {}, setTimeout, clearTimeout, confirm: () => true, URL, URLSearchParams, Date, console, Promise, Object, Array, Math, JSON, String, Number, parseInt, isNaN, encodeURIComponent};
sandbox.globalThis = sandbox;
const code = fs.readFileSync(scriptFile, "utf8") + "\n;globalThis.__t = {state, render, go, I18N, t};";
vm.createContext(sandbox);
const errors = [];
process.on("unhandledRejection", e => errors.push("unhandled: " + e));
const ok = (cond, msg) => { if (!cond) { errors.push(msg); console.log("✗", msg); } else console.log("✓", msg); };
const text = () => visible(ids.view);
const byText = (txt, tag = "button") => all(ids.view, e => e.tagName === tag.toUpperCase() && visible(e).includes(txt))[0];

(async () => {
  vm.runInContext(code, sandbox); await tick();
  const T = sandbox.__t;
  ok(Object.keys(T.I18N.fr).sort().join() === Object.keys(T.I18N.en).sort().join(), "FR et EN ont exactement les mêmes clés");
  // --- assistant (setup_done = false)
  ok(text().includes("Bienvenue dans mailpilot"), "assistant : écran de bienvenue");
  ok(ids.tabs.hidden && ids.run.hidden, "assistant : onglets et bouton Analyser masqués");
  for (const [step, expected] of [["mail", "Tes boîtes mail"], ["ai", "Quelle IA"], ["perso", "Adapte-le à toi"], ["organize", "Ranger ta boîte"], ["sched", "Rappel automatique"], ["finish", "Tout est prêt"]]) {
    await byText("Continuer").click(); await tick();
    ok(text().includes(expected), "assistant : étape " + step);
  }
  ok(posts.some(p => p[0] === "/api/test/mail") && posts.some(p => p[0] === "/api/test/llm"), "assistant : teste la boîte mail et l'IA");
  ok(posts.some(p => p[0] === "/api/config/save" && p[1].includes("setup_done")), "assistant : marque la fin de l'installation");
  // --- anglais dans l'assistant
  fx["/api/status"].setup_done = false; T.state.wizardStep = 0; T.state.lang = "en"; await T.render(); ok(text().includes("Welcome to mailpilot"), "EN : bienvenue");
  // --- application (setup_done = true)
  fx["/api/status"] = fx.__statusDone; T.state.lang = "fr"; T.state.st = null;
  for (const [tab, expected] of [["today", "à traiter"], ["mails", "mail(s)"], ["deadlines", "Exporter"], ["activity", "Journal"], ["settings", "Boîtes mail"]]) {
    T.state.tab = tab; await T.render(); await tick();
    ok(text().includes(expected), "FR onglet " + tab);
    ok(!/\[object|\bundefined\b|\bnull\b|\bfalse\b|\bNaN\b/.test(text()), "FR onglet " + tab + " : pas de texte parasite");
  }
  T.state.tab = "activity"; await T.render(); await tick();
  ok(text().includes("Un mail rangé") && text().includes("Famille"), "activité : le journal s'affiche");
  await byText("Voir ce que mailpilot rangerait").click(); await tick();
  ok(posts.some(p => p[0] === "/api/organize/preview") && text().includes("Rien à ranger"), "activité : aperçu du rangement");
  T.state.tab = "settings"; await T.render(); await tick();
  ok(text().includes("Intelligence artificielle") && text().includes("Personnalisation") && text().includes("Rangement") && text().includes("Quitter mailpilot"), "réglages : toutes les sections");
  T.state.lang = "en";
  for (const [tab, expected] of [["today", "to handle"], ["mails", "email(s)"], ["deadlines", "Export"], ["activity", "Journal"], ["settings", "Mailboxes"]]) {
    T.state.tab = tab; await T.render(); await tick();
    ok(text().includes(expected), "EN onglet " + tab);
    ok(!/\[object|\bundefined\b|\bnull\b|\bfalse\b|\bNaN\b/.test(text()), "EN onglet " + tab + " : pas de texte parasite");
  }
  ok(!/\b(btn_|ph_|w_)[a-z_]+/.test(text()), "aucune clé de traduction brute affichée");
  const bad = errors.filter(Boolean);
  console.log(bad.length ? "ÉCHEC" : "OK"); process.exit(bad.length ? 1 : 0);
})().catch(e => { console.log("CRASH", e.stack); process.exit(2); });
