"""Page unique de l'interface (HTML + CSS + JS embarqués : aucun fichier statique à installer,
aucune ressource externe). Le contenu des mails n'est affiché qu'avec textContent."""

INDEX_HTML = r"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="token" content="__TOKEN__">
<title>mailpilot</title>
<style>
:root{--bg:#fbfaf7;--side:#f2f0ea;--card:#fff;--ink:#22201c;--mute:#78746b;--line:#e2ded3;--accent:#1f4f46;--accent-ink:#fff;--sel:#edeae0;
--p5:#b3261e;--p4:#c2602a;--p3:#a8841f;--p2:#a39e92;--p1:#cfcabd;--ok:#2d6a4f;--bad-bg:#f8e9e6;--ok-bg:#e8f0ea;--info-bg:#f0eee6}
@media (prefers-color-scheme:dark){:root{--bg:#171715;--side:#1d1d1a;--card:#1f1f1c;--ink:#e9e7e1;--mute:#9a968c;--line:#34332e;--accent:#6fb5a6;--accent-ink:#0d1a17;--sel:#272723;
--p5:#f0776d;--p4:#e49060;--p3:#d6b24f;--p2:#77736a;--p1:#4a4840;--ok:#7fc29d;--bad-bg:#3a201d;--ok-bg:#1c2d24;--info-bg:#25241f}}
*{box-sizing:border-box}
[hidden]{display:none!important}
html,body{height:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI Variable","Segoe UI",system-ui,sans-serif;-webkit-font-smoothing:antialiased}
.app{display:grid;grid-template-columns:216px minmax(0,1fr);min-height:100vh}
.app.wizard{grid-template-columns:minmax(0,1fr)}.app.wizard .side{display:none}
.side{background:var(--side);border-right:1px solid var(--line);padding:18px 12px;display:flex;flex-direction:column;gap:18px;position:sticky;top:0;height:100vh}
.brand{font:600 17px/1 Georgia,"Iowan Old Style",serif;letter-spacing:-.01em;padding:0 8px}
.side nav{display:flex;flex-direction:column;gap:1px}
.side nav button{display:flex;justify-content:space-between;align-items:center;text-align:left;border:0;background:none;border-radius:4px;padding:6px 8px;color:var(--mute)}
.side nav button:hover{background:var(--sel);color:var(--ink)}
.side nav button[aria-current=page]{background:var(--sel);color:var(--ink);font-weight:600}
.accts{display:flex;flex-direction:column;gap:1px}
.accts .lbl{font-size:11px;text-transform:uppercase;letter-spacing:.08em;color:var(--mute);padding:0 8px 4px}
.accts button{border:0;background:none;text-align:left;border-radius:4px;padding:4px 8px;color:var(--mute);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.accts button:hover{color:var(--ink)}.accts button[aria-pressed=true]{color:var(--ink);font-weight:600;background:var(--sel)}
.side-foot{margin-top:auto;display:flex;flex-direction:column;gap:8px;padding:0 4px}
.meta{color:var(--mute);font-size:12px;line-height:1.4;white-space:pre-line}
.main{min-width:0;padding:22px 28px 56px;max-width:1180px}
.app.wizard .main{margin:0 auto;width:100%;max-width:700px}
button,select,input,textarea{font:inherit;color:inherit}
button{cursor:pointer;border:1px solid var(--line);background:var(--card);border-radius:4px;padding:5px 12px}
button:hover{border-color:var(--mute)}
button:focus-visible,select:focus-visible,input:focus-visible,textarea:focus-visible,a:focus-visible,.mrow:focus-visible{outline:2px solid var(--accent);outline-offset:1px}
button.primary{background:var(--accent);color:var(--accent-ink);border-color:var(--accent);font-weight:600}
button[disabled]{opacity:.55;cursor:progress}
button.ghost{border-color:transparent;background:transparent;color:var(--mute);padding:3px 7px}
button.ghost:hover{color:var(--ink);border-color:var(--line)}
button.danger{color:var(--p5)}
.progress{border:1px solid var(--line);background:var(--card);border-radius:4px;padding:8px 12px;margin-bottom:16px;font-size:13px;display:none}
.progress.on{display:block}.progress.err{background:var(--bad-bg);border-color:var(--p5)}
.progress pre{margin:6px 0 0;max-height:110px;overflow:auto;white-space:pre-wrap;color:var(--mute);font:12px/1.4 ui-monospace,Menlo,Consolas,monospace}
.pagehead{display:flex;align-items:baseline;gap:14px;flex-wrap:wrap;margin:0 0 16px}
.pagehead h1{font:600 24px/1.2 Georgia,"Iowan Old Style",serif;margin:0;letter-spacing:-.01em}
.pagehead .stats{color:var(--mute)}.pagehead .stats b{color:var(--ink);font-weight:600}.pagehead .stats .bad{color:var(--p5)}
h2{font-size:11px;text-transform:uppercase;letter-spacing:.09em;color:var(--mute);margin:24px 0 8px;display:flex;align-items:center;gap:8px;font-weight:600;border-bottom:1px solid var(--line);padding-bottom:5px}
h2 .count{color:var(--ink)}
h3{margin:0 0 4px;font-size:16px}
.cols{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);gap:32px}
@media (max-width:900px){.app{grid-template-columns:minmax(0,1fr)}.side{position:static;height:auto;flex-direction:row;flex-wrap:wrap;align-items:center;gap:10px}.side nav{flex-direction:row;flex-wrap:wrap}.side-foot{margin:0 0 0 auto}.cols{grid-template-columns:minmax(0,1fr)}.main{padding:16px}}
.row{border-bottom:1px solid var(--line);padding:9px 0;display:flex;gap:12px;align-items:flex-start}
.row.late .when{color:var(--p5)}.row.done{opacity:.5}
.grow{flex:1;min-width:0}
.title{font-weight:600;overflow-wrap:anywhere}
.sub{color:var(--mute);font-size:13px;overflow-wrap:anywhere}
.when{min-width:96px;font-weight:600;font-size:13px}.when.soon{color:var(--p4)}
.actions{display:flex;gap:4px;flex-wrap:wrap;align-items:center}
.chip{display:inline-block;border:1px solid var(--line);border-radius:3px;padding:0 6px;font-size:12px;color:var(--mute);margin:0 4px 4px 0}
.chip.dl{color:var(--p4);border-color:var(--p4)}.chip.todo{color:var(--accent);border-color:var(--accent)}
.filters{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px;align-items:center}
.filters input[type=search]{flex:1;min-width:180px}
input,select,textarea{border:1px solid var(--line);background:var(--card);border-radius:4px;padding:5px 9px}
textarea{width:100%;min-height:92px;resize:vertical}
.empty{color:var(--mute);padding:28px 4px}.empty b{color:var(--ink);display:block;font-size:15px;margin-bottom:4px}
.form{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:14px;align-items:center}.form input[type=text]{flex:1;min-width:200px}
a{color:var(--accent)}
#toast{position:fixed;bottom:18px;left:50%;transform:translateX(-50%);background:var(--ink);color:var(--bg);padding:7px 14px;border-radius:4px;opacity:0;pointer-events:none;transition:opacity .2s;max-width:90vw;z-index:9}
#toast.on{opacity:1}#toast.err{background:var(--p5);color:#fff}
.mail{display:grid;grid-template-columns:minmax(300px,420px) minmax(0,1fr);border:1px solid var(--line);border-radius:4px;background:var(--card);min-height:60vh}
@media (max-width:900px){.mail{grid-template-columns:minmax(0,1fr)}}
.mlist{border-right:1px solid var(--line);max-height:74vh;overflow:auto}
.mrow{padding:9px 14px 9px 12px;border-bottom:1px solid var(--line);border-left:3px solid transparent;cursor:pointer}
.mrow:hover{background:var(--sel)}.mrow.sel{background:var(--sel)}.mrow.done{opacity:.5}
.mrow.p5{border-left-color:var(--p5)}.mrow.p4{border-left-color:var(--p4)}.mrow.p3{border-left-color:var(--p3)}.mrow.p2{border-left-color:var(--p2)}.mrow.p1{border-left-color:var(--p1)}
.mr-top{display:flex;justify-content:space-between;gap:8px}.mr-from{font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.mr-date{color:var(--mute);font-size:12px;white-space:nowrap}
.mr-subj{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.mr-sum{color:var(--mute);font-size:13px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.mdetail{padding:18px 22px;min-width:0}
.mdetail h2.subject{all:unset;display:block;font:600 20px/1.3 Georgia,"Iowan Old Style",serif;margin-bottom:4px;overflow-wrap:anywhere}
.mdetail .summary{margin:14px 0;font-size:15px;line-height:1.55}
.mdetail .tools{display:flex;gap:8px;flex-wrap:wrap;align-items:center;border-top:1px solid var(--line);margin-top:16px;padding-top:12px;font-size:13px;color:var(--mute)}
.panel{border-top:1px solid var(--line);padding:18px 0;margin:0}
.panel p{margin:4px 0 12px;color:var(--mute)}
.panel:first-of-type{border-top:0}
.field{margin:12px 0}.field label{display:block;font-weight:600;margin-bottom:4px}
.field input[type=text],.field input[type=email],.field input[type=password],.field input[type=time],.field input[type=url],.field select{width:100%;max-width:420px}
.hint{color:var(--mute);font-size:13px;margin-top:4px}
.choices{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:8px;margin:8px 0 12px}
.choice{text-align:left;border:1px solid var(--line);border-radius:4px;padding:10px 12px;background:var(--card);cursor:pointer;line-height:1.35}
.choice[aria-pressed=true]{border-color:var(--accent);box-shadow:inset 3px 0 0 var(--accent);background:var(--info-bg)}
.choice b{display:block;font-size:14px;margin-bottom:2px}.choice span{color:var(--mute);font-size:13px}
.box{border-left:3px solid var(--line);background:var(--info-bg);padding:9px 14px;margin:10px 0;font-size:13.5px}
.box.ok{border-left-color:var(--ok);background:var(--ok-bg)}.box.bad{border-left-color:var(--p5);background:var(--bad-bg)}.box.info{border-left-color:var(--accent)}
.box ol{margin:6px 0 6px 20px;padding:0}.box li{margin:3px 0}
.bar{height:6px;background:var(--line);overflow:hidden;margin:8px 0}.bar i{display:block;height:100%;background:var(--accent);transition:width .4s}
.steps{display:flex;gap:6px;margin:4px 0 20px}.steps i{width:30px;height:3px;background:var(--line)}.steps i.on{background:var(--accent)}
.wiz{padding-top:6vh}
.wiznav{display:flex;gap:8px;justify-content:space-between;margin-top:16px;flex-wrap:wrap}
.lang{display:flex;gap:6px}.switch{display:flex;gap:8px;align-items:center}
.acct{border:1px solid var(--line);border-radius:4px;margin:8px 0;background:var(--card)}
.acct-head{display:flex;gap:10px;align-items:center;padding:8px 12px;flex-wrap:wrap}
.acct-body{padding:4px 14px 14px;border-top:1px solid var(--line)}
.plan{display:grid;grid-template-columns:110px minmax(0,1fr);gap:4px 12px;border-bottom:1px solid var(--line);padding:7px 0}
.plan .op{font-weight:600;font-size:13px}.plan .op.trash{color:var(--p5)}
.log{display:flex;gap:12px;align-items:center;border-bottom:1px solid var(--line);padding:7px 0}.log.undone{opacity:.5}
@media (max-width:560px){.row{flex-direction:column}.when{min-width:0}}
</style>
</head>
<body>
<div class="app" id="app">
<aside class="side">
  <div class="brand">mailpilot</div>
  <nav id="tabs" aria-label="Sections" hidden>
    <button data-tab="today"></button>
    <button data-tab="mails"></button>
    <button data-tab="deadlines"></button>
    <button data-tab="activity"></button>
    <button data-tab="settings"></button>
  </nav>
  <div class="accts" id="accts"></div>
  <div class="side-foot">
    <button class="primary" id="run" hidden></button>
    <span class="meta" id="meta"></span>
  </div>
</aside>
<section class="main">
  <div class="progress" id="progress" role="status" aria-live="polite"></div>
  <main id="view"></main>
</section>
</div>
<div id="toast" role="status" aria-live="polite"></div>
<script>
const I18N = {
fr: {
 app_run: "Analyser maintenant", app_running: "Analyse en cours…",
 tab_today: "Aujourd'hui", tab_mails: "Mails", tab_deadlines: "Échéances", tab_settings: "Réglages",
 meta_last: "dernière analyse : {when}", ago_never: "jamais", ago_now: "à l'instant", ago_min: "il y a {n} min", ago_h: "il y a {n} h", ago_d: "il y a {n} j",
 rel_late: "en retard de {n} j", rel_late1: "en retard (hier)", rel_today: "aujourd'hui", rel_tomorrow: "demain", rel_in: "dans {n} j",
 job_wait: "⏳ Lecture et analyse des mails…", job_first: "(en attente du premier mail)", job_open_settings: "Ouvrir les Réglages",
 toast_done: "Analyse terminée", toast_already: "Une analyse est déjà en cours.",
 stat_overdue: "en retard", stat_week: "cette semaine", stat_todo: "mails à traiter", stat_today: "analysés aujourd'hui",
 sec_deadlines: "Échéances", sec_todo: "À traiter", none_14: "Aucune échéance dans les 14 jours", nothing_todo: "Rien à traiter",
 others_later: "{n} autre(s) plus tard — ", see_all: "tout voir",
 empty_title: "Aucun mail analysé pour l'instant", empty_sub: "Lance une analyse : mailpilot lit ta boîte et trie tes mails. Tu peux aussi essayer avec des mails d'exemple.",
 try_demo: "Essayer avec des mails d'exemple", clear_demo: "Supprimer les mails d'exemple", demo_note: "Des mails d'exemple sont affichés.", demo_cleared: "Mails d'exemple supprimés",
 no_subject: "(sans objet)", action_required: "action requise", done_mail: "✓ Traité", reopen: "Rouvrir", gmail: "Gmail ↗", fix_sort: "Corriger le tri :", priority_n: "Priorité {n}", fix_title: "Corriger priorité / catégorie",
 prio_updated: "Priorité mise à jour", cat_updated: "Catégorie mise à jour",
 ph_search: "Rechercher (objet, expéditeur, résumé)…", all_cats: "Toutes catégories", all_prios: "Toutes priorités", p_min: "P{n} et +", p_only5: "P5 seulement",
 d_days: "{n} jours", d_all: "Tout", sort_date: "Plus récents", sort_prio: "Plus prioritaires", f_todo: "À traiter", n_mails: "{n} mail(s)",
 no_match: "Aucun mail ne correspond", no_match_sub: "Élargis la période ou retire un filtre.",
 done_dl: "✓ Fait", snooze1: "Reporter d'un jour", snooze7: "Reporter d'une semaine", del: "Supprimer", del_confirm: "Supprimer cette échéance ?", marked_done: "Marquée comme faite",
 add_ph: "Nouvelle échéance (ex. renouveler l'assurance)", add_btn: "Ajouter", added: "Échéance ajoutée", show_done: "Afficher les terminées", export_ics: "Exporter (.ics) pour ton calendrier",
 grp_late: "En retard", grp_week: "7 prochains jours", grp_later: "Plus tard", grp_done: "Terminées", dl_empty: "Aucune échéance", dl_empty_sub: "Elles apparaissent ici dès qu'un mail en contient une, ou ajoute la tienne ci-dessus.",
 load_fail: "Impossible de charger les données",
 btn_next: "Continuer", btn_back: "Retour", btn_skip: "Je configurerai plus tard", btn_anyway: "Continuer quand même", btn_save: "Enregistrer", saved: "Enregistré ✓", btn_open_page: "Ouvrir la page",
 w_welcome: "Bienvenue dans mailpilot", w_welcome_p: "mailpilot lit tes mails, les trie, les résume et te rappelle les échéances. Il peut aussi ranger ta boîte (dossiers, pubs à la corbeille) : tu gardes le contrôle et tout est annulable.",
 w_privacy: "Tout reste sur ton ordinateur, sauf si tu choisis une IA en ligne (tu verras clairement laquelle). Installation en 3 minutes.", language: "Langue",
 w_mail: "Tes boîtes mail", w_mail_p: "Ajoute une ou plusieurs boîtes. Pour chacune, choisis le fournisseur, puis crée un mot de passe d'application : c'est un code spécial, différent de ton mot de passe habituel, qui donne un accès limité à ta boîte.",
 prov_gmail: "Gmail", prov_icloud: "iCloud", prov_yahoo: "Yahoo", prov_outlook: "Outlook", prov_other: "Autre", experimental: "expérimental",
 mail_address: "Adresse e-mail", mail_host: "Serveur IMAP", mail_port: "Port", mail_pw: "Mot de passe d'application", mail_pw_hint: "Il est rangé dans le coffre sécurisé de ton ordinateur, jamais dans un fichier.",
 mail_pw_saved: "Un mot de passe est déjà enregistré (laisse vide pour le garder).", mail_test: "Tester la connexion", testing: "Test en cours…",
 steps_title: "Comment l'obtenir :",
 gmail_1: "Active la validation en 2 étapes sur ton compte Google (si ce n'est pas déjà fait).", gmail_2: "Ouvre la page « Mots de passe d'application » avec le bouton ci-dessous.", gmail_3: "Donne-lui le nom « mailpilot » puis clique sur Créer.", gmail_4: "Copie les 16 lettres affichées et colle-les ci-dessous.",
 gmail_note: "Si Gmail refuse la connexion, vérifie que IMAP est activé : Paramètres Gmail → Transfert et POP/IMAP.",
 icloud_1: "Ouvre ton compte Apple avec le bouton ci-dessous et connecte-toi.", icloud_2: "Va dans « Connexion et sécurité » puis « Mots de passe d'app ».", icloud_3: "Crée un mot de passe nommé « mailpilot ».", icloud_4: "Copie-le et colle-le ci-dessous. Utilise ton adresse @icloud.com.",
 yahoo_1: "Ouvre la sécurité de ton compte Yahoo avec le bouton ci-dessous.", yahoo_2: "Clique sur « Générer un mot de passe d'application ».", yahoo_3: "Choisis « Autre application » et nomme-la « mailpilot ».", yahoo_4: "Copie le mot de passe et colle-le ci-dessous.",
 outlook_warn: "Microsoft a désactivé les mots de passe pour IMAP sur beaucoup de comptes Outlook / Microsoft 365. Cette option est expérimentale : si le test échoue, la connexion sécurisée (OAuth) est prévue dans une prochaine version.",
 outlook_1: "Active la vérification en 2 étapes sur ton compte Microsoft.", outlook_2: "Crée un mot de passe d'application (bouton ci-dessous) et colle-le ci-dessous.",
 other_1: "Cherche « <ton fournisseur> serveur IMAP » pour trouver l'adresse du serveur, et renseigne-la ci-dessous.", other_2: "Utilise un mot de passe d'application si ton fournisseur en propose, sinon ton mot de passe.",
 w_ai: "Quelle IA pour lire tes mails ?", ai_local: "Privée et gratuite", ai_local_sub: "Tourne sur ton ordinateur avec Ollama. Rien ne quitte ta machine. Demande environ 5 Go et un ordinateur récent.",
 ai_cloud: "Simple et précise", ai_cloud_sub: "Utilise Claude (Anthropic) avec ta clé API. Payant à l'usage (très peu pour trier des mails). Le contenu de tes mails est envoyé à Anthropic.", ai_other: "Avancé : autre service compatible OpenAI",
 ol_missing: "Ollama n'est pas détecté sur ton ordinateur.", ol_1: "Télécharge et installe Ollama avec le bouton ci-dessous.", ol_2: "Ouvre l'application Ollama (une icône apparaît près de l'horloge).", ol_3: "Reviens ici et clique sur « Vérifier à nouveau ».",
 btn_dl_ollama: "Télécharger Ollama", btn_recheck: "Vérifier à nouveau", ol_running: "Ollama fonctionne.", ol_no_model: "Il manque le modèle « {model} » (environ 5 Go, une seule fois).",
 btn_get_model: "Télécharger le modèle", ol_pulling: "Téléchargement du modèle : {pct} %", ol_ready: "Le modèle « {model} » est prêt.", ol_checking: "Recherche d'Ollama…",
 key_anthropic: "Clé API Anthropic", key_other: "Clé API (si nécessaire)", key_hint: "Elle est rangée dans le coffre sécurisé de ton ordinateur.", btn_get_key: "Obtenir une clé", key_saved: "Une clé est déjà enregistrée (laisse vide pour la garder).",
 model: "Modèle", base_url: "Adresse du service", cloud_privacy: "Avec cette option, le contenu de tes mails est envoyé au service choisi pour être analysé.", btn_test_ai: "Tester l'IA",
 w_perso: "Adapte-le à toi", instr_label: "Tes consignes, en français courant", instr_hint: "Dis à l'IA ce qui est important pour toi. Elle les lit pour chaque mail. Clique sur un exemple pour l'ajouter.",
 ex1: "Les mails de mon patron sont toujours urgents.", ex2: "Les newsletters et promotions ne sont jamais urgentes.", ex3: "Tout ce qui concerne l'école de mes enfants est important.", ex4: "Les factures et impôts sont toujours prioritaires.",
 cats_label: "Catégories", cats_hint: "L'IA range chaque mail dans l'une d'elles.", cat_add_ph: "Nouvelle catégorie", cat_reset: "Remettre par défaut",
 win_days: "Analyser les mails des … derniers jours", win_max: "Maximum de mails par analyse",
 w_sched: "Rappel automatique", daily_label: "Analyser mes mails automatiquement chaque jour", daily_time: "Heure", daily_hint: "Ton ordinateur doit être allumé (et Ollama ouvert si tu utilises l'IA locale). Tu reçois une notification des échéances.",
 sched_unsupported: "Indisponible sur ce système.", warn_label: "Me prévenir des échéances qui arrivent dans les … prochains jours",
 w_finish: "Tout est prêt", finish_p: "Tu peux lancer ta première analyse maintenant. Tu retrouveras tous ces choix dans l'onglet Réglages.", btn_analyze_now: "Analyser mes mails", btn_demo: "Essayer avec des mails d'exemple", btn_dashboard: "Ouvrir le tableau de bord",
 set_mail: "Boîtes mail", set_ai: "Intelligence artificielle", set_perso: "Personnalisation", set_sched: "Rappels", set_general: "Général",
 rerun_wizard: "Relancer l'assistant de démarrage", quit_btn: "Quitter mailpilot", quit_done: "mailpilot est arrêté. Tu peux fermer cet onglet.", cfg_path: "Fichier de réglages : {path}", version: "Version {v}",
 pw_missing: "Saisis ton mot de passe d'application.", key_missing: "Colle ta clé API.",
 tab_activity: "Activité", all_accounts: "Toutes les boîtes", sel_none: "Choisis un mail dans la liste.", stat_org: "rangé(s)", org_in: "Rangé par mailpilot dans « {folder} ».",
 acct_add: "Ajouter une boîte mail", acct_remove: "Retirer", acct_edit: "Modifier", acct_name: "Nom (facultatif, ex. Perso, Travail)", acct_pw_ok: "mot de passe enregistré", acct_pw_missing: "mot de passe manquant",
 acct_new: "Nouvelle boîte mail", acct_remove_confirm: "Retirer cette boîte de mailpilot ? Tes mails ne sont pas touchés.",
 w_organize: "Ranger ta boîte", w_organize_p: "mailpilot peut ranger tes mails à ta place : un dossier par catégorie (Famille, Travail…) et les publicités à la corbeille.",
 org_on: "Automatique", org_on_sub: "Après chaque analyse, mailpilot range les mails et met les pubs à la corbeille.", org_off: "Je regarde seulement", org_off_sub: "Rien n'est déplacé. Tu peux voir un aperçu dans l'onglet Activité et ranger quand tu veux.",
 org_safe_title: "Ce qui te protège", org_safe1: "Rien n'est supprimé définitivement : les pubs vont à la Corbeille de ta boîte (récupérables).", org_safe2: "Les mails importants ne bougent jamais : priorité haute, « à traiter », catégories protégées, expéditeurs protégés.",
 org_safe3: "Chaque action est notée dans l'onglet Activité, avec un bouton Annuler.", org_safe4: "Plafond d'actions à chaque analyse.",
 org_promos: "Pubs et spams", org_trash: "Mettre à la corbeille (récupérable)", org_archive: "Archiver", org_keep: "Ne rien faire",
 org_folders: "Ranger les autres mails dans un dossier par catégorie (créé si besoin)", org_keep_cats: "Catégories qui restent toujours dans la boîte de réception (séparées par des virgules)",
 org_keep_prio: "Les mails de priorité … et plus restent dans la boîte de réception", org_never: "Expéditeurs à ne jamais toucher (un par ligne, ex. patron@societe.com)", set_organize: "Rangement",
 act_title: "Rangement", act_p: "mailpilot déplace les mails que tu as déjà analysés selon tes réglages. Regarde d'abord l'aperçu.", act_preview: "Voir ce que mailpilot rangerait", act_apply: "Ranger maintenant",
 act_nothing: "Rien à ranger pour l'instant.", act_plan_n: "{n} mail(s) à ranger", act_journal: "Journal", act_undo: "Annuler", act_undone: "annulé", act_undo_ok: "Remis à sa place",
 act_applied: "{done} rangé(s), {failed} échec(s), {skipped} ignoré(s)", act_empty: "Aucune action pour l'instant.", op_trash: "→ Corbeille", op_archive: "→ Archives", op_folder: "→ {dest}",
 act_off_note: "Le rangement automatique est désactivé (Réglages → Rangement).", act_apply_confirm: "Ranger {n} mail(s) maintenant ? Tu pourras annuler chaque action."
},
en: {
 app_run: "Analyze now", app_running: "Analyzing…",
 tab_today: "Today", tab_mails: "Emails", tab_deadlines: "Deadlines", tab_settings: "Settings",
 meta_last: "last analysis: {when}", ago_never: "never", ago_now: "just now", ago_min: "{n} min ago", ago_h: "{n} h ago", ago_d: "{n} d ago",
 rel_late: "{n} d overdue", rel_late1: "overdue (yesterday)", rel_today: "today", rel_tomorrow: "tomorrow", rel_in: "in {n} d",
 job_wait: "⏳ Reading and analyzing emails…", job_first: "(waiting for the first email)", job_open_settings: "Open Settings",
 toast_done: "Analysis finished", toast_already: "An analysis is already running.",
 stat_overdue: "overdue", stat_week: "this week", stat_todo: "emails to handle", stat_today: "analyzed today",
 sec_deadlines: "Deadlines", sec_todo: "To handle", none_14: "No deadline in the next 14 days", nothing_todo: "Nothing to handle",
 others_later: "{n} more later — ", see_all: "see all",
 empty_title: "No email analyzed yet", empty_sub: "Run an analysis: mailpilot reads your mailbox and sorts your emails. You can also try it with sample emails.",
 try_demo: "Try with sample emails", clear_demo: "Remove sample emails", demo_note: "Sample emails are shown.", demo_cleared: "Sample emails removed",
 no_subject: "(no subject)", action_required: "action required", done_mail: "✓ Handled", reopen: "Reopen", gmail: "Gmail ↗", fix_sort: "Fix the sorting:", priority_n: "Priority {n}", fix_title: "Fix priority / category",
 prio_updated: "Priority updated", cat_updated: "Category updated",
 ph_search: "Search (subject, sender, summary)…", all_cats: "All categories", all_prios: "All priorities", p_min: "P{n} and up", p_only5: "P5 only",
 d_days: "{n} days", d_all: "All time", sort_date: "Most recent", sort_prio: "Highest priority", f_todo: "To handle", n_mails: "{n} email(s)",
 no_match: "No email matches", no_match_sub: "Widen the period or remove a filter.",
 done_dl: "✓ Done", snooze1: "Postpone one day", snooze7: "Postpone one week", del: "Delete", del_confirm: "Delete this deadline?", marked_done: "Marked as done",
 add_ph: "New deadline (e.g. renew insurance)", add_btn: "Add", added: "Deadline added", show_done: "Show completed", export_ics: "Export (.ics) for your calendar",
 grp_late: "Overdue", grp_week: "Next 7 days", grp_later: "Later", grp_done: "Completed", dl_empty: "No deadlines", dl_empty_sub: "They show up here as soon as an email contains one, or add your own above.",
 load_fail: "Couldn't load the data",
 btn_next: "Continue", btn_back: "Back", btn_skip: "I'll set it up later", btn_anyway: "Continue anyway", btn_save: "Save", saved: "Saved ✓", btn_open_page: "Open the page",
 w_welcome: "Welcome to mailpilot", w_welcome_p: "mailpilot reads your emails, sorts them, summarizes them and reminds you of deadlines. It can also tidy your mailbox (folders, ads to the trash): you stay in control and everything can be undone.",
 w_privacy: "Everything stays on your computer, unless you pick an online AI (you'll see exactly which). Setup takes about 3 minutes.", language: "Language",
 w_mail: "Your mailboxes", w_mail_p: "Add one or more mailboxes. For each, pick the provider, then create an app password: a special code, different from your usual password, that gives limited access to your mailbox.",
 prov_gmail: "Gmail", prov_icloud: "iCloud", prov_yahoo: "Yahoo", prov_outlook: "Outlook", prov_other: "Other", experimental: "experimental",
 mail_address: "Email address", mail_host: "IMAP server", mail_port: "Port", mail_pw: "App password", mail_pw_hint: "It is kept in your computer's secure vault, never in a file.",
 mail_pw_saved: "A password is already saved (leave empty to keep it).", mail_test: "Test the connection", testing: "Testing…",
 steps_title: "How to get one:",
 gmail_1: "Turn on 2-Step Verification on your Google account (if not already done).", gmail_2: "Open the “App passwords” page with the button below.", gmail_3: "Name it “mailpilot” and click Create.", gmail_4: "Copy the 16 letters shown and paste them below.",
 gmail_note: "If Gmail refuses the connection, check that IMAP is enabled: Gmail Settings → Forwarding and POP/IMAP.",
 icloud_1: "Open your Apple account with the button below and sign in.", icloud_2: "Go to “Sign-In and Security” then “App-Specific Passwords”.", icloud_3: "Create a password named “mailpilot”.", icloud_4: "Copy it and paste it below. Use your @icloud.com address.",
 yahoo_1: "Open your Yahoo account security page with the button below.", yahoo_2: "Click “Generate app password”.", yahoo_3: "Choose “Other app” and name it “mailpilot”.", yahoo_4: "Copy the password and paste it below.",
 outlook_warn: "Microsoft has disabled passwords for IMAP on many Outlook / Microsoft 365 accounts. This option is experimental: if the test fails, secure sign-in (OAuth) is planned for a future version.",
 outlook_1: "Turn on two-step verification on your Microsoft account.", outlook_2: "Create an app password (button below) and paste it below.",
 other_1: "Search “<your provider> IMAP server” to find the server address, and enter it below.", other_2: "Use an app password if your provider offers them, otherwise your regular password.",
 w_ai: "Which AI should read your emails?", ai_local: "Private and free", ai_local_sub: "Runs on your computer with Ollama. Nothing leaves your machine. Needs about 5 GB and a recent computer.",
 ai_cloud: "Simple and accurate", ai_cloud_sub: "Uses Claude (Anthropic) with your API key. Pay per use (very little for sorting emails). Your emails' content is sent to Anthropic.", ai_other: "Advanced: other OpenAI-compatible service",
 ol_missing: "Ollama wasn't found on your computer.", ol_1: "Download and install Ollama with the button below.", ol_2: "Open the Ollama app (an icon appears near the clock).", ol_3: "Come back here and click “Check again”.",
 btn_dl_ollama: "Download Ollama", btn_recheck: "Check again", ol_running: "Ollama is running.", ol_no_model: "The model “{model}” is missing (about 5 GB, one time only).",
 btn_get_model: "Download the model", ol_pulling: "Downloading the model: {pct}%", ol_ready: "The model “{model}” is ready.", ol_checking: "Looking for Ollama…",
 key_anthropic: "Anthropic API key", key_other: "API key (if needed)", key_hint: "It is kept in your computer's secure vault.", btn_get_key: "Get a key", key_saved: "A key is already saved (leave empty to keep it).",
 model: "Model", base_url: "Service address", cloud_privacy: "With this option, your emails' content is sent to the chosen service to be analyzed.", btn_test_ai: "Test the AI",
 w_perso: "Make it yours", instr_label: "Your instructions, in plain language", instr_hint: "Tell the AI what matters to you. It reads them for every email. Click an example to add it.",
 ex1: "Emails from my boss are always urgent.", ex2: "Newsletters and promotions are never urgent.", ex3: "Anything about my kids' school is important.", ex4: "Invoices and taxes are always a priority.",
 cats_label: "Categories", cats_hint: "The AI files each email under one of them.", cat_add_ph: "New category", cat_reset: "Reset to default",
 win_days: "Analyze emails from the last … days", win_max: "Maximum emails per analysis",
 w_sched: "Automatic reminder", daily_label: "Analyze my emails automatically every day", daily_time: "Time", daily_hint: "Your computer must be on (and Ollama open if you use the local AI). You get a notification about deadlines.",
 sched_unsupported: "Not available on this system.", warn_label: "Warn me about deadlines coming up in the next … days",
 w_finish: "All set", finish_p: "You can run your first analysis now. You'll find all these choices in the Settings tab.", btn_analyze_now: "Analyze my emails", btn_demo: "Try with sample emails", btn_dashboard: "Open the dashboard",
 set_mail: "Mailboxes", set_ai: "Artificial intelligence", set_perso: "Personalization", set_sched: "Reminders", set_general: "General",
 rerun_wizard: "Run the setup assistant again", quit_btn: "Quit mailpilot", quit_done: "mailpilot has stopped. You can close this tab.", cfg_path: "Settings file: {path}", version: "Version {v}",
 pw_missing: "Enter your app password.", key_missing: "Paste your API key.",
 tab_activity: "Activity", all_accounts: "All mailboxes", sel_none: "Pick an email from the list.", stat_org: "filed", org_in: "Filed by mailpilot in “{folder}”.",
 acct_add: "Add a mailbox", acct_remove: "Remove", acct_edit: "Edit", acct_name: "Name (optional, e.g. Personal, Work)", acct_pw_ok: "password saved", acct_pw_missing: "password missing",
 acct_new: "New mailbox", acct_remove_confirm: "Remove this mailbox from mailpilot? Your emails are not touched.",
 w_organize: "Tidy your mailbox", w_organize_p: "mailpilot can file your emails for you: one folder per category (Family, Work…) and advertising to the trash.",
 org_on: "Automatic", org_on_sub: "After each analysis, mailpilot files emails and moves ads to the trash.", org_off: "Just look", org_off_sub: "Nothing is moved. You can preview in the Activity tab and file whenever you want.",
 org_safe_title: "What protects you", org_safe1: "Nothing is permanently deleted: ads go to your mailbox's Trash (recoverable).", org_safe2: "Important emails never move: high priority, “to handle”, protected categories, protected senders.",
 org_safe3: "Every action is logged in the Activity tab, with an Undo button.", org_safe4: "A cap on actions per analysis.",
 org_promos: "Ads and spam", org_trash: "Move to trash (recoverable)", org_archive: "Archive", org_keep: "Do nothing",
 org_folders: "File other emails in one folder per category (created if needed)", org_keep_cats: "Categories that always stay in the inbox (comma-separated)",
 org_keep_prio: "Emails with priority … and up stay in the inbox", org_never: "Senders to never touch (one per line, e.g. boss@company.com)", set_organize: "Filing",
 act_title: "Filing", act_p: "mailpilot moves the emails it has already analyzed according to your settings. Look at the preview first.", act_preview: "Preview what mailpilot would file", act_apply: "File now",
 act_nothing: "Nothing to file right now.", act_plan_n: "{n} email(s) to file", act_journal: "Journal", act_undo: "Undo", act_undone: "undone", act_undo_ok: "Put back",
 act_applied: "{done} filed, {failed} failed, {skipped} skipped", act_empty: "No action yet.", op_trash: "→ Trash", op_archive: "→ Archive", op_folder: "→ {dest}",
 act_off_note: "Automatic filing is off (Settings → Filing).", act_apply_confirm: "File {n} email(s) now? You can undo each action."
}
};
const CAT_EN = {travail: "Work", personnel: "Personal", finance: "Finance", administratif: "Admin", commande: "Orders", newsletter: "Newsletter", notification: "Notification", spam: "Spam", autre: "Other"};

"use strict";
const TOKEN = document.querySelector('meta[name=token]').content;
const state = {tab: "today", st: null, cfg: null, lang: "fr", langSet: false, wizardStep: 0,
  filters: {q: "", category: "", min: 1, days: 30, sort: "date", todo: false}, showDone: false, timers: [], account: "", selected: null};
let pollTimer = null, searchTimer = null;
const STEPS = ["welcome", "mail", "ai", "perso", "organize", "sched", "finish"];

/* ---------- utilitaires ---------- */
function t(key, vars) {
  let s = (I18N[state.lang] && I18N[state.lang][key]) || I18N.fr[key] || key;
  if (vars) for (const [k, v] of Object.entries(vars)) s = s.split("{" + k + "}").join(String(v));
  return s;
}
const locale = () => state.lang === "en" ? "en-US" : "fr-FR";
const catLabel = c => state.lang === "en" && CAT_EN[c] ? CAT_EN[c] : c;
function h(tag, props, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(props || {})) {
    if (v === false || v == null) continue;
    if (k === "class") e.className = v;
    else if (k.startsWith("on")) e.addEventListener(k.slice(2), v);
    else if (k === "value") e.value = v;
    else if (k === "checked") e.checked = !!v;
    else e.setAttribute(k, v === true ? "" : v);
  }
  for (const c of kids.flat(Infinity)) {
    if (c == null || c === false) continue;
    e.append(c.nodeType ? c : document.createTextNode(String(c)));
  }
  return e;
}
async function api(path, body) {
  const opt = {headers: {"X-Lang": state.lang}};
  if (body !== undefined) { opt.method = "POST"; opt.headers["Content-Type"] = "application/json"; opt.headers["X-Mailpilot-Token"] = TOKEN; opt.body = JSON.stringify(body); }
  const r = await fetch(path, opt);
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(j.error || ("Error " + r.status));
  return j;
}
function toast(msg, bad) {
  const el = document.getElementById("toast");
  el.textContent = msg; el.className = "on" + (bad ? " err" : "");
  clearTimeout(toast.t); toast.t = setTimeout(() => el.className = "", bad ? 6000 : 2500);
}
const safe = fn => async (...a) => { try { return await fn(...a); } catch (e) { toast(e.message, true); } };
const dayDiff = iso => Math.round((new Date(iso + "T00:00:00") - new Date(state.st.today + "T00:00:00")) / 864e5);
function relDay(iso) {
  const d = dayDiff(iso);
  if (d < -1) return t("rel_late", {n: -d});
  if (d === -1) return t("rel_late1");
  if (d === 0) return t("rel_today");
  if (d === 1) return t("rel_tomorrow");
  return t("rel_in", {n: d});
}
const fmtDay = iso => new Date(iso + "T00:00:00").toLocaleDateString(locale(), {weekday: "short", day: "numeric", month: "short"});
const fmtMailDate = iso => { if (!iso) return ""; const d = new Date(iso); return isNaN(d) ? "" : d.toLocaleDateString(locale(), {day: "numeric", month: "short"}); };
const cleanSender = s => (s || "").replace(/<[^>]*>/, "").replace(/["']/g, "").trim() || s || "";
function ago(iso) {
  if (!iso) return t("ago_never");
  const m = Math.round((Date.now() - new Date(iso)) / 60000);
  if (m < 1) return t("ago_now"); if (m < 60) return t("ago_min", {n: m});
  if (m < 1440) return t("ago_h", {n: Math.round(m / 60)}); return t("ago_d", {n: Math.round(m / 1440)});
}
const gmailLink = (key, acct) => /^<[^<>\s]+>$/.test(key) ? "https://mail.google.com/mail/?authuser=" + encodeURIComponent(acct || "") + "#search/rfc822msgid%3A" + encodeURIComponent(key.slice(1, -1)) : null;
const ext = (url, label, cls) => h("a", {href: url, target: "_blank", rel: "noopener noreferrer"}, h("button", {type: "button", class: cls || ""}, label));
const fill = (el, ...kids) => el.replaceChildren(...kids.flat(Infinity).filter(c => c != null && c !== false));
const clearTimers = () => { state.timers.forEach(clearInterval); state.timers = []; };

/* ---------- état / en-tête / analyse ---------- */
async function loadStatus() {
  state.st = await api("/api/status");
  if (!state.langSet) { state.lang = state.st.language || "fr"; state.langSet = true; }
  document.documentElement.lang = state.lang;
  renderHeader();
  if (state.st.job.running && !pollTimer) pollTimer = setInterval(safe(pollJob), 1500);
}
async function loadConfig() { state.cfg = await api("/api/config"); }
function renderHeader() {
  const s = state.st, wiz = !s.setup_done;
  document.getElementById("meta").textContent = wiz ? "" : s.provider + " · " + s.model + "\n" + t("meta_last", {when: ago(s.last_run)});
  document.getElementById("tabs").hidden = wiz;
  document.getElementById("app").className = "app" + (wiz ? " wizard" : "");
  const accts = s.accounts || [], acctBox = document.getElementById("accts");
  fill(acctBox, !wiz && accts.length > 1 && [h("div", {class: "lbl"}, t("set_mail")),
    h("button", {type: "button", "aria-pressed": String(!state.account), onclick: () => { state.account = ""; render(); }}, t("all_accounts")),
    accts.map(a => h("button", {type: "button", "aria-pressed": String(state.account === a.username), title: a.username, onclick: () => { state.account = a.username; render(); }}, a.label))]);
  document.querySelectorAll("#tabs button").forEach(b => { b.textContent = t("tab_" + b.dataset.tab); });
  const run = document.getElementById("run");
  run.hidden = wiz; run.disabled = s.job.running; run.textContent = s.job.running ? t("app_running") : t("app_run");
  const box = document.getElementById("progress"), job = s.job;
  box.className = "progress" + (!wiz && (job.running || job.error || job.result) ? " on" : "") + (job.error ? " err" : "");
  box.replaceChildren();
  if (job.running) box.append(t("job_wait"), h("pre", {}, job.log.join("\n") || t("job_first")));
  else if (job.error) box.append("! " + job.error + " ", h("button", {class: "ghost", onclick: () => go("settings")}, t("job_open_settings")));
  else if (job.result) box.append(job.result);
}
async function pollJob() {
  const was = state.st && state.st.job.running;
  await loadStatus();
  if (!state.st.job.running) {
    clearInterval(pollTimer); pollTimer = null;
    if (was) { toast(state.st.job.error || t("toast_done"), !!state.st.job.error); render(); }
  } else if (state.tab === "today" && state.st.setup_done) render(true);
}
async function startRun(demo) {
  const r = await api("/api/run", demo ? {demo: true} : {});
  if (!r.started) toast(t("toast_already"));
  await loadStatus();
}
document.getElementById("run").addEventListener("click", safe(() => startRun(false)));

/* ---------- composants ---------- */
const acctInfo = u => (state.st.accounts || []).find(a => a.username === u);
function deadlineRow(d, reload, opts = {}) {
  const diff = dayDiff(d.due), late = diff < 0 && !d.done, act = [];
  if (d.done) act.push(h("button", {class: "ghost", onclick: safe(async () => { await api("/api/deadlines/done", {id: d.id, done: false}); reload(); })}, t("reopen")));
  else act.push(
    h("button", {onclick: safe(async () => { await api("/api/deadlines/done", {id: d.id, done: true}); toast(t("marked_done")); reload(); })}, t("done_dl")),
    h("button", {class: "ghost", title: t("snooze1"), onclick: safe(async () => { await api("/api/deadlines/snooze", {id: d.id, days: 1}); reload(); })}, "+1"),
    h("button", {class: "ghost", title: t("snooze7"), onclick: safe(async () => { await api("/api/deadlines/snooze", {id: d.id, days: 7}); reload(); })}, "+7"));
  if (opts.deletable) act.push(h("button", {class: "ghost", title: t("del"), "aria-label": t("del"), onclick: safe(async () => { if (confirm(t("del_confirm"))) { await api("/api/deadlines/delete", {id: d.id}); reload(); } })}, "×"));
  return h("div", {class: "row" + (late ? " late" : "") + (d.done ? " done" : "")},
    h("div", {class: "when " + (diff <= 2 && !late ? "soon" : "")}, d.done ? fmtDay(d.due) : relDay(d.due), h("div", {class: "sub"}, fmtDay(d.due))),
    h("div", {class: "grow"}, h("div", {class: "title"}, d.description), h("div", {class: "sub"}, d.subject)),
    h("div", {class: "actions"}, act));
}
function mailRow(e, onpick, selected) {
  return h("div", {class: "mrow p" + e.priority + (selected ? " sel" : "") + (e.handled ? " done" : ""), tabindex: 0, role: "button", onclick: onpick,
    onkeydown: ev => { if (ev.key === "Enter") onpick(); }},
    h("div", {class: "mr-top"}, h("span", {class: "mr-from"}, cleanSender(e.sender)), h("span", {class: "mr-date"}, fmtMailDate(e.date))),
    h("div", {class: "mr-subj"}, e.subject || t("no_subject")),
    h("div", {class: "mr-sum"}, e.summary));
}
function mailDetail(e, reload) {
  if (!e) return h("div", {class: "empty"}, t("sel_none"));
  const a = acctInfo(e.account), link = a && a.gmail ? gmailLink(e.key, e.account) : null, open = e.deadlines.filter(d => !d.done);
  return h("div", {},
    h("h2", {class: "subject"}, e.subject || t("no_subject")),
    h("div", {class: "sub"}, cleanSender(e.sender), e.date ? " · " + fmtMailDate(e.date) : "", e.account && (state.st.accounts || []).length > 1 ? " · " + (a ? a.label : e.account) : ""),
    h("div", {style: "margin-top:8px"}, h("span", {class: "chip"}, catLabel(e.category)), h("span", {class: "chip"}, t("priority_n", {n: e.priority})),
      e.action_required && !e.handled && h("span", {class: "chip todo"}, t("action_required"))),
    h("p", {class: "summary"}, e.summary),
    open.length > 0 && h("div", {}, open.map(d => h("div", {class: "sub"}, fmtDay(d.due) + " — " + d.description))),
    e.organized ? h("div", {class: "box"}, t("org_in", {folder: e.folder})) : null,
    h("div", {class: "tools"},
      e.action_required && h("button", {onclick: safe(async () => { await api("/api/emails/update", {key: e.key, handled: !e.handled}); reload(); })}, e.handled ? t("reopen") : t("done_mail")),
      link && ext(link, t("gmail")),
      t("fix_sort"),
      h("select", {"aria-label": "Priority", onchange: safe(async ev => { await api("/api/emails/update", {key: e.key, priority: +ev.target.value}); toast(t("prio_updated")); reload(); })},
        [5, 4, 3, 2, 1].map(p => h("option", {value: p, selected: p === e.priority}, t("priority_n", {n: p})))),
      h("select", {"aria-label": "Category", onchange: safe(async ev => { await api("/api/emails/update", {key: e.key, category: ev.target.value}); toast(t("cat_updated")); reload(); })},
        (state.st.categories.includes(e.category) ? state.st.categories : [e.category, ...state.st.categories]).map(c => h("option", {value: c, selected: c === e.category}, catLabel(c))))));
}
const section = (title, n, ...kids) => h("section", {}, h("h2", {}, title, n != null && h("span", {class: "count"}, n)), kids);
const emptyBox = (title, sub, ...extra) => h("div", {class: "empty"}, h("b", {}, title), sub, extra);
const field = (label, input, hint) => h("div", {class: "field"}, label && h("label", {}, label), input, hint && h("div", {class: "hint"}, hint));
const resultBox = () => h("div", {class: "box", hidden: true});
function showResult(box, ok, text) { box.className = "box " + (ok ? "ok" : "bad"); box.hidden = false; box.textContent = (ok ? "✓ " : "! ") + text; }
const pageHead = (title, ...extra) => h("div", {class: "pagehead"}, h("h1", {}, title), extra);

/* ---------- vues principales ---------- */
async function viewToday() {
  const acct = state.account ? "&account=" + encodeURIComponent(state.account) : "";
  const [sum, dls, todo] = await Promise.all([api("/api/summary"), api("/api/deadlines"), api("/api/emails?todo=1&days=14&sort=priority" + acct)]);
  const reload = () => render(true), upcoming = dls.deadlines.filter(d => dayDiff(d.due) <= 14);
  const today = new Date(state.st.today + "T00:00:00").toLocaleDateString(locale(), {weekday: "long", day: "numeric", month: "long"});
  const out = [pageHead(today.charAt(0).toUpperCase() + today.slice(1), h("span", {class: "stats"},
    h("b", {class: sum.overdue ? "bad" : ""}, sum.overdue), " " + t("stat_overdue") + " · ", h("b", {}, sum.week), " " + t("stat_week") + " · ",
    h("b", {}, sum.todo), " " + t("stat_todo") + (sum.organized ? " · " : ""), sum.organized > 0 && h("b", {}, sum.organized), sum.organized > 0 && " " + t("stat_org")))];
  if (state.st.demo_count) out.push(h("div", {class: "box info"}, t("demo_note") + " ", h("button", {class: "ghost", onclick: safe(async () => { await api("/api/demo/clear", {}); toast(t("demo_cleared")); await loadStatus(); render(); })}, t("clear_demo"))));
  if (!sum.total) out.push(emptyBox(t("empty_title"), t("empty_sub"), h("div", {style: "margin-top:14px"},
    h("button", {class: "primary", onclick: safe(() => startRun(false))}, t("app_run")), " ", h("button", {onclick: safe(() => startRun(true))}, t("try_demo")))));
  else {
    const left = section(t("sec_todo"), todo.emails.length, todo.emails.length ? h("div", {class: "mail", style: "display:block;min-height:0"}, todo.emails.map(e => mailRow(e, () => { state.selected = e.key; go("mails"); }, false))) : emptyBox(t("nothing_todo")));
    const right = section(t("sec_deadlines"), upcoming.length, upcoming.length ? upcoming.map(d => deadlineRow(d, reload)) : emptyBox(t("none_14")),
      dls.deadlines.length > upcoming.length && h("div", {class: "sub"}, t("others_later", {n: dls.deadlines.length - upcoming.length}), h("a", {href: "#", onclick: ev => { ev.preventDefault(); go("deadlines"); }}, t("see_all"))));
    out.push(h("div", {class: "cols"}, left, right));
  }
  return out;
}
async function viewMails() {
  const f = state.filters, listEl = h("div", {class: "mlist"}), detail = h("div", {class: "mdetail"}), count = h("div", {class: "sub", style: "margin-bottom:8px"});
  let emails = [];
  const drawDetail = () => fill(detail, mailDetail(emails.find(e => e.key === state.selected), load));
  const drawList = () => fill(listEl, emails.length ? emails.map(e => mailRow(e, () => { state.selected = e.key; drawList(); drawDetail(); }, e.key === state.selected)) : emptyBox(t("no_match"), t("no_match_sub")));
  const load = safe(async () => {
    const qs = new URLSearchParams({q: f.q, category: f.category, min_priority: f.min, days: f.days, sort: f.sort, todo: f.todo ? 1 : 0, account: state.account});
    emails = (await api("/api/emails?" + qs)).emails;
    if (!emails.some(e => e.key === state.selected)) state.selected = emails.length ? emails[0].key : null;
    fill(count, t("n_mails", {n: emails.length})); drawList(); drawDetail();
  });
  const sel = (key, opts, cast) => h("select", {onchange: ev => { f[key] = cast ? cast(ev.target.value) : ev.target.value; load(); }},
    opts.map(([v, l]) => h("option", {value: v, selected: String(f[key]) === String(v)}, l)));
  const bar = h("div", {class: "filters"},
    h("input", {type: "search", placeholder: t("ph_search"), "aria-label": t("ph_search"), value: f.q, oninput: ev => { f.q = ev.target.value; clearTimeout(searchTimer); searchTimer = setTimeout(load, 250); }}),
    sel("category", [["", t("all_cats")], ...state.st.categories.map(c => [c, catLabel(c)])]),
    sel("min", [[1, t("all_prios")], [2, t("p_min", {n: 2})], [3, t("p_min", {n: 3})], [4, t("p_min", {n: 4})], [5, t("p_only5")]], Number),
    sel("days", [[3, t("d_days", {n: 3})], [7, t("d_days", {n: 7})], [30, t("d_days", {n: 30})], [90, t("d_days", {n: 90})], [0, t("d_all")]], Number),
    sel("sort", [["date", t("sort_date")], ["priority", t("sort_prio")]]),
    h("label", {class: "sub"}, h("input", {type: "checkbox", checked: f.todo, onchange: ev => { f.todo = ev.target.checked; load(); }}), " " + t("f_todo")));
  await load();
  return [pageHead(t("tab_mails")), bar, count, h("div", {class: "mail"}, listEl, detail)];
}
async function viewDeadlines() {
  const holder = h("div");
  const load = safe(async () => {
    const r = await api("/api/deadlines?done=" + (state.showDone ? 1 : 0));
    const open = r.deadlines.filter(d => !d.done), done = r.deadlines.filter(d => d.done);
    const late = open.filter(d => dayDiff(d.due) < 0), week = open.filter(d => dayDiff(d.due) >= 0 && dayDiff(d.due) <= 7), later = open.filter(d => dayDiff(d.due) > 7);
    const rows = list => list.map(d => deadlineRow(d, load, {deletable: true}));
    fill(holder, !r.deadlines.length && emptyBox(t("dl_empty"), t("dl_empty_sub")),
      late.length > 0 && section(t("grp_late"), late.length, rows(late)), week.length > 0 && section(t("grp_week"), week.length, rows(week)),
      later.length > 0 && section(t("grp_later"), later.length, rows(later)), done.length > 0 && section(t("grp_done"), done.length, rows(done)));
  });
  const due = h("input", {type: "date", "aria-label": "Date", value: new Date(Date.now() + 7 * 864e5).toISOString().slice(0, 10)});
  const desc = h("input", {type: "text", placeholder: t("add_ph"), maxlength: 200, "aria-label": t("add_ph")});
  const add = safe(async () => {
    if (!desc.value.trim()) { desc.focus(); return; }
    await api("/api/deadlines/add", {due: due.value, description: desc.value}); desc.value = ""; toast(t("added")); load();
  });
  desc.addEventListener("keydown", ev => { if (ev.key === "Enter") add(); });
  const bar = h("div", {class: "form"}, due, desc, h("button", {class: "primary", onclick: add}, t("add_btn")),
    h("label", {class: "sub"}, h("input", {type: "checkbox", checked: state.showDone, onchange: ev => { state.showDone = ev.target.checked; load(); }}), " " + t("show_done")),
    h("a", {href: "/api/ics", download: "mailpilot.ics"}, t("export_ics")));
  await load();
  return [pageHead(t("tab_deadlines")), bar, holder];
}
async function viewActivity() {
  const planBox = h("div"), logBox = h("div");
  const loadLog = safe(async () => {
    const r = await api("/api/actions");
    fill(logBox, r.actions.length ? r.actions.map(a => h("div", {class: "log" + (a.undone ? " undone" : "")},
      h("span", {class: "sub", style: "min-width:92px"}, new Date(a.ts).toLocaleString(locale(), {day: "numeric", month: "short", hour: "2-digit", minute: "2-digit"})),
      h("div", {class: "grow"}, h("div", {class: "title"}, a.subject || t("no_subject")), h("div", {class: "sub"}, opLabel(a.op, a.dest) + (a.undone ? " — " + t("act_undone") : ""))),
      !a.undone && h("button", {onclick: safe(async () => { const u = await api("/api/actions/undo", {id: a.id}); if (u.ok) toast(t("act_undo_ok")); else toast(u.message, true); loadLog(); })}, t("act_undo")))) : emptyBox(t("act_empty")));
  });
  const preview = safe(async () => {
    const r = await api("/api/organize/preview", {});
    fill(planBox, r.total ? [h("div", {class: "sub", style: "margin:8px 0"}, t("act_plan_n", {n: r.total})),
      r.plans.map(p => h("div", {class: "plan"}, h("span", {class: "op " + p.op}, opLabel(p.op, p.dest)), h("span", {}, cleanSender(p.sender) + " — " + (p.subject || t("no_subject"))))),
      h("div", {style: "margin-top:12px"}, h("button", {class: "primary", onclick: safe(async () => {
        if (!confirm(t("act_apply_confirm", {n: r.total}))) return;
        const a = await api("/api/organize/apply", {}); toast(t("act_applied", a)); if (a.errors.length) toast(a.errors[0], true); await loadStatus(); preview(); loadLog();
      })}, t("act_apply")))] : emptyBox(t("act_nothing")));
  });
  await loadLog();
  return [pageHead(t("tab_activity")),
    !state.st.organize_enabled && h("div", {class: "box"}, t("act_off_note") + " ", h("button", {class: "ghost", onclick: () => go("settings")}, t("tab_settings"))),
    section(t("act_title"), null, h("p", {class: "sub"}, t("act_p")), h("button", {onclick: preview}, t("act_preview")), planBox),
    section(t("act_journal"), null, logBox)];
}
const opLabel = (op, dest) => op === "trash" ? t("op_trash") : op === "archive" ? t("op_archive") : t("op_folder", {dest});

/* ---------- sections de réglages (partagées par l'assistant et l'onglet Réglages) ---------- */
const blankAccount = () => ({username: "", name: "", preset: "", host: "imap.gmail.com", port: 993, folder: "INBOX", since_days: 7, max_emails: 50, pw: "", has_password: false});

function accountForm(a, ctx) {
  const c = state.cfg;
  const user = h("input", {type: "email", value: a.username, autocomplete: "off", placeholder: "toi@gmail.com", "aria-label": t("mail_address")});
  const name = h("input", {type: "text", value: a.name, maxlength: 60, "aria-label": t("acct_name")});
  const host = h("input", {type: "text", value: a.host, "aria-label": t("mail_host")});
  const port = h("input", {type: "text", value: String(a.port), "aria-label": t("mail_port"), style: "max-width:100px"});
  const pw = h("input", {type: "password", autocomplete: "new-password", "aria-label": t("mail_pw"), placeholder: a.has_password ? "••••••••" : ""});
  const guide = h("div"), hostBox = h("div"), result = resultBox(), choices = h("div", {class: "choices"});
  const sync = () => { a.username = user.value.trim(); a.name = name.value.trim(); a.host = host.value.trim(); a.port = parseInt(port.value, 10) || 993; a.pw = pw.value; };
  const draw = () => {
    choices.replaceChildren(...["gmail", "icloud", "yahoo", "outlook", "other"].map(p => h("button", {type: "button", class: "choice", "aria-pressed": String(a.preset === p),
      onclick: () => { sync(); a.preset = p; const pr = c.presets[p]; if (p !== "other") { a.host = pr.host; a.port = pr.port; host.value = pr.host; port.value = String(pr.port); } draw(); }},
      h("b", {}, t("prov_" + p)), c.presets[p].experimental && h("span", {}, t("experimental")))));
    hostBox.hidden = a.preset !== "other";
    guide.replaceChildren();
    if (!a.preset) return;
    const n = a.preset === "other" || a.preset === "outlook" ? 2 : 4, pr = c.presets[a.preset];
    guide.append(h("div", {class: "box info"}, a.preset === "outlook" && h("p", {}, t("outlook_warn")), h("b", {}, t("steps_title")),
      h("ol", {}, Array.from({length: n}, (_, i) => h("li", {}, t(a.preset + "_" + (i + 1))))), a.preset === "gmail" && h("div", {class: "hint"}, t("gmail_note")),
      pr.url && h("div", {style: "margin-top:8px"}, ext(pr.url, t("btn_open_page") + " ↗"))));
  };
  draw();
  hostBox.append(field(t("mail_host"), host), field(t("mail_port"), port));
  const el = h("div", {}, choices, guide, field(t("mail_address"), user), field(t("acct_name"), name), hostBox,
    field(t("mail_pw"), pw, a.has_password ? t("mail_pw_saved") : t("mail_pw_hint")),
    h("button", {type: "button", onclick: safe(async () => { sync(); showResult(result, true, t("testing")); result.className = "box info"; const r = await ctx.test(a); showResult(result, r.ok, r.message); })}, t("mail_test")), result);
  return {el, sync};
}

function accountsSection() {
  const c = state.cfg;
  const accts = c.accounts.map((a, i) => ({...blankAccount(), ...a, has_password: !!c.accounts_has_password[i]}));
  if (!accts.length) accts.push(blankAccount());
  let open = accts.findIndex(a => !a.username);
  const list = h("div"), forms = [];
  const payload = () => accts.filter(a => a.username).map(a => ({username: a.username, name: a.name, preset: a.preset, host: a.host, port: a.port, folder: a.folder, since_days: a.since_days, max_emails: a.max_emails}));
  const save = async () => {
    forms.forEach(f => f && f.sync());
    const p = payload();
    if (p.length) await api("/api/config/save", {accounts: p});
    for (const a of accts) if (a.username && a.pw.trim()) { await api("/api/secret", {kind: "mail", account: a.username, value: a.pw}); a.pw = ""; a.has_password = true; }
    state.cfg.accounts = p; state.cfg.accounts_has_password = accts.filter(a => a.username).map(a => a.has_password);
    await loadStatus();
  };
  const ctx = {test: async a => { await save(); if (!a.username) return {ok: false, message: t("pw_missing")}; return api("/api/test/mail", {account: a.username}); }};
  const draw = () => {
    forms.length = 0;
    fill(list, accts.map((a, i) => {
      const f = open === i ? accountForm(a, ctx) : null; forms[i] = f;
      return h("div", {class: "acct"}, h("div", {class: "acct-head"},
        h("b", {}, a.name || a.username || t("acct_new")), a.name && h("span", {class: "sub"}, a.username),
        a.username && h("span", {class: "chip " + (a.has_password ? "" : "dl")}, a.has_password ? t("acct_pw_ok") : t("acct_pw_missing")),
        h("span", {class: "grow"}),
        h("button", {type: "button", class: "ghost", onclick: () => { forms.forEach(f2 => f2 && f2.sync()); open = open === i ? -1 : i; draw(); }}, t("acct_edit")),
        h("button", {type: "button", class: "ghost danger", onclick: safe(async () => {
          if (!confirm(t("acct_remove_confirm"))) return;
          accts.splice(i, 1); if (!accts.length) accts.push(blankAccount()); open = -1; await save(); draw();
        })}, t("acct_remove"))),
        f && h("div", {class: "acct-body"}, f.el));
    }), h("button", {type: "button", onclick: () => { forms.forEach(f => f && f.sync()); accts.push(blankAccount()); open = accts.length - 1; draw(); }}, "+ " + t("acct_add")));
  };
  draw();
  return {el: list, save, test: async () => { forms.forEach(f => f && f.sync()); const a = accts[open >= 0 ? open : 0]; const r = await ctx.test(a); return r.ok; }, hasPassword: () => accts.some(a => a.username && (a.has_password || a.pw.trim())) || forms.some(f => f && (f.sync(), accts.some(a => a.username && a.pw.trim())))};
}

function organizeSection(preselectOn) {
  const o = state.cfg.organize, st = {on: preselectOn ? true : o.enabled};
  const choices = h("div", {class: "choices"});
  const promos = h("select", {"aria-label": t("org_promos")}, [["trash", t("org_trash")], ["archive", t("org_archive")], ["keep", t("org_keep")]].map(([v, l]) => h("option", {value: v, selected: o.promos === v}, l)));
  const folders = h("input", {type: "checkbox", checked: o.use_folders});
  const keepCats = h("input", {type: "text", value: o.keep_in_inbox.join(", "), "aria-label": t("org_keep_cats")});
  const keepPrio = h("select", {"aria-label": t("org_keep_prio")}, [3, 4, 5].map(n => h("option", {value: n, selected: o.keep_priority === n}, "P" + n)));
  const never = h("textarea", {"aria-label": t("org_never"), maxlength: 2000});
  never.value = o.never_touch.join("\n");
  const draw = () => choices.replaceChildren(
    h("button", {type: "button", class: "choice", "aria-pressed": String(st.on), onclick: () => { st.on = true; draw(); }}, h("b", {}, t("org_on")), h("span", {}, t("org_on_sub"))),
    h("button", {type: "button", class: "choice", "aria-pressed": String(!st.on), onclick: () => { st.on = false; draw(); }}, h("b", {}, t("org_off")), h("span", {}, t("org_off_sub"))));
  draw();
  const save = async () => api("/api/config/save", {organize: {enabled: st.on, promos: promos.value, use_folders: folders.checked,
    keep_in_inbox: keepCats.value.split(",").map(s => s.trim()).filter(Boolean), keep_priority: +keepPrio.value,
    never_touch: never.value.split("\n").map(s => s.trim()).filter(Boolean)}});
  const el = h("div", {}, h("div", {class: "box"}, h("b", {}, t("org_safe_title")), h("ul", {style: "margin:6px 0 0 18px;padding:0"}, ["org_safe1", "org_safe2", "org_safe3", "org_safe4"].map(k => h("li", {}, t(k))))),
    choices, field(t("org_promos"), promos), h("div", {class: "field"}, h("label", {style: "font-weight:400"}, folders, " " + t("org_folders"))),
    field(t("org_keep_cats"), keepCats), field(t("org_keep_prio"), keepPrio), field(t("org_never"), never));
  return {el, save};
}

function aiSection() {
  const c = state.cfg, dm = c.default_models;
  const mode0 = c.llm.provider === "anthropic" ? "cloud" : c.llm.provider === "openai" ? "other" : "local";
  const a = {mode: mode0, models: {ollama: c.llm.provider === "ollama" ? c.llm.model : dm.ollama, anthropic: c.llm.provider === "anthropic" ? c.llm.model : dm.anthropic, openai: c.llm.provider === "openai" ? c.llm.model : dm.openai}};
  const providerOf = {local: "ollama", cloud: "anthropic", other: "openai"};
  const key = h("input", {type: "password", autocomplete: "new-password", "aria-label": t("key_anthropic")});
  const model = h("input", {type: "text", "aria-label": t("model")});
  const base = h("input", {type: "text", value: c.llm.provider === "openai" ? c.llm.base_url : "", placeholder: "http://localhost:1234/v1", "aria-label": t("base_url")});
  const choices = h("div", {class: "choices"}), panel = h("div"), result = resultBox();
  const olBox = h("div");
  const drawOllama = async () => {
    olBox.replaceChildren(h("div", {class: "hint"}, t("ol_checking")));
    const s = await api("/api/ollama");
    olBox.replaceChildren();
    if (!s.running) olBox.append(h("div", {class: "box bad"}, h("b", {}, t("ol_missing")), h("ol", {}, [1, 2, 3].map(i => h("li", {}, t("ol_" + i)))),
      h("div", {}, ext("https://ollama.com/download", t("btn_dl_ollama") + " ↗"), " ", h("button", {onclick: safe(drawOllama)}, t("btn_recheck")))));
    else if (!s.has_model || s.pull.running) {
      const pull = s.pull, bar = h("i", {style: "width:" + (pull.percent || 0) + "%"});
      olBox.append(h("div", {class: "box info"}, h("div", {}, t("ol_running")), h("div", {}, t("ol_no_model", {model: model.value || a.models.ollama})),
        (pull.running || pull.percent > 0) && h("div", {}, h("div", {class: "bar"}, bar), t("ol_pulling", {pct: pull.percent || 0})),
        pull.error && h("div", {class: "hint"}, "! " + pull.error),
        !pull.running && h("button", {class: "primary", onclick: safe(async () => { await api("/api/config/save", {llm: {provider: "ollama", model: model.value.trim()}}); await api("/api/ollama/pull", {model: model.value.trim()}); watchPull(); })}, t("btn_get_model"))));
      if (pull.running) watchPull();
    } else olBox.append(h("div", {class: "box ok"}, t("ol_ready", {model: s.models.find(x => x === model.value || x === model.value + ":latest") || model.value})));
  };
  const watchPull = () => { if (state.timers.length) return; state.timers.push(setInterval(safe(async () => { const s = await api("/api/ollama"); if (!s.pull.running) { clearTimers(); } drawOllama(); }), 1500)); };
  const draw = () => {
    choices.replaceChildren(...[["local", "ai_local"], ["cloud", "ai_cloud"]].map(([k, tk]) => h("button", {type: "button", class: "choice", "aria-pressed": String(a.mode === k),
      onclick: () => { a.mode = k; model.value = a.models[providerOf[k]]; draw(); }}, h("b", {}, t(tk)), h("span", {}, t(tk + "_sub")))),
      h("button", {type: "button", class: "choice", "aria-pressed": String(a.mode === "other"), onclick: () => { a.mode = "other"; model.value = a.models.openai; draw(); }}, h("b", {}, t("ai_other"))));
    model.value = a.models[providerOf[a.mode]];
    const hasKey = a.mode === "cloud" ? c.has_api_key.anthropic : c.has_api_key.openai;
    key.placeholder = hasKey ? "••••••••" : "";
    panel.replaceChildren();
    if (a.mode === "local") { panel.append(olBox, field(t("model"), model)); drawOllama().catch(() => {}); }
    else if (a.mode === "cloud") panel.append(h("div", {class: "box info"}, t("cloud_privacy")), field(t("key_anthropic"), key, hasKey ? t("key_saved") : t("key_hint")),
      h("div", {style: "margin-bottom:8px"}, ext("https://console.anthropic.com/settings/keys", t("btn_get_key") + " ↗")), field(t("model"), model));
    else panel.append(h("div", {class: "box info"}, t("cloud_privacy")), field(t("base_url"), base), field(t("key_other"), key, hasKey ? t("key_saved") : t("key_hint")), field(t("model"), model));
  };
  draw();
  model.addEventListener("input", () => { a.models[providerOf[a.mode]] = model.value; });
  const save = async () => {
    const provider = providerOf[a.mode];
    await api("/api/config/save", {llm: {provider, model: model.value.trim(), base_url: a.mode === "other" ? base.value.trim() : ""}});
    if (key.value.trim() && a.mode !== "local") { await api("/api/secret", {kind: "llm", value: key.value}); key.value = ""; (a.mode === "cloud" ? c.has_api_key.anthropic = true : c.has_api_key.openai = true); }
  };
  const test = async () => { showResult(result, true, t("testing")); result.className = "box info"; await save(); const r = await api("/api/test/llm", {}); showResult(result, r.ok, r.message); return r.ok; };
  return {el: h("div", {}, choices, panel, h("button", {type: "button", onclick: safe(test)}, t("btn_test_ai")), result), save, test};
}

function persoSection() {
  const c = state.cfg, cats = [...(c.agent.categories || [])];
  const instr = h("textarea", {"aria-label": t("instr_label"), maxlength: 2000}, "");
  instr.value = c.agent.instructions || "";
  const chips = h("div"), catBox = h("div"), newCat = h("input", {type: "text", placeholder: t("cat_add_ph"), maxlength: 40, "aria-label": t("cat_add_ph"), style: "max-width:220px"});
  const drawCats = () => catBox.replaceChildren(...cats.map(x => h("span", {class: "chip"}, catLabel(x), cats.length > 1 && h("button", {type: "button", "aria-label": "×", onclick: () => { cats.splice(cats.indexOf(x), 1); drawCats(); }}, "×"))));
  drawCats();
  chips.append(...["ex1", "ex2", "ex3", "ex4"].map(k => h("button", {type: "button", class: "ghost", onclick: () => { instr.value = (instr.value.trim() ? instr.value.trim() + "\n" : "") + t(k); }}, "+ " + t(k))));
  const addCat = () => { const v = newCat.value.trim().toLowerCase(); if (v && !cats.includes(v)) { cats.push(v); drawCats(); } newCat.value = ""; };
  newCat.addEventListener("keydown", ev => { if (ev.key === "Enter") { ev.preventDefault(); addCat(); } });
  const a0 = c.accounts[0] || {since_days: 7, max_emails: 50};
  const days = h("select", {"aria-label": t("win_days")}, [1, 3, 7, 14, 30].map(n => h("option", {value: n, selected: n === a0.since_days}, n)));
  const max = h("select", {"aria-label": t("win_max")}, [25, 50, 100, 200].map(n => h("option", {value: n, selected: n === a0.max_emails}, n)));
  const save = async () => {
    const accounts = state.cfg.accounts.filter(x => x.username).map(x => ({username: x.username, since_days: +days.value, max_emails: +max.value}));
    await api("/api/config/save", Object.assign({agent: {instructions: instr.value, categories: cats}}, accounts.length ? {accounts} : {}));
    state.cfg.accounts.forEach(x => { x.since_days = +days.value; x.max_emails = +max.value; });
    state.cfg.agent.categories = cats; await loadStatus();
  };
  const el = h("div", {}, field(t("instr_label"), instr, t("instr_hint")), chips,
    field(t("cats_label"), h("div", {}, catBox, newCat, " ", h("button", {type: "button", onclick: addCat}, "+"), " ", h("button", {type: "button", class: "ghost", onclick: () => { cats.splice(0, cats.length, ...c.default_categories); drawCats(); }}, t("cat_reset"))), t("cats_hint")),
    field(t("win_days"), days), field(t("win_max"), max));
  return {el, save};
}

function schedSection() {
  const c = state.cfg, sup = c.schedule.supported;
  const on = h("input", {type: "checkbox", checked: c.reminders.daily_enabled, disabled: !sup});
  const time = h("input", {type: "time", value: c.reminders.daily_time, "aria-label": t("daily_time")});
  const warn = h("select", {"aria-label": t("warn_label")}, [1, 2, 3, 5, 7, 14].map(n => h("option", {value: n, selected: n === c.reminders.default_warn_days}, n)));
  const save = async () => {
    const r = await api("/api/config/save", {reminders: {daily_enabled: on.checked, daily_time: time.value || "08:00", default_warn_days: +warn.value}});
    if (r.schedule_error) { toast(r.schedule_error, true); on.checked = false; }
  };
  return {el: h("div", {}, h("div", {class: "switch"}, h("label", {}, on, " " + t("daily_label"))), !sup && h("div", {class: "hint"}, t("sched_unsupported")),
    field(t("daily_time"), time, t("daily_hint")), field(t("warn_label"), warn)), save};
}

/* ---------- assistant de démarrage ---------- */
function renderWizard() {
  const step = STEPS[state.wizardStep], total = STEPS.length;
  let sec = null, body = [], title = "", nextLabel = t("btn_next"), tested = null;
  const msg = h("div");
  if (step === "welcome") {
    title = t("w_welcome");
    body = [h("p", {}, t("w_welcome_p")), h("p", {class: "hint"}, t("w_privacy")),
      field(t("language"), h("div", {class: "lang"}, ["fr", "en"].map(l => h("button", {type: "button", class: l === state.lang ? "primary" : "", onclick: safe(() => setLang(l))}, l === "fr" ? "Français" : "English"))))];
  } else if (step === "mail") { title = t("w_mail"); sec = accountsSection(); body = [h("p", {}, t("w_mail_p")), sec.el]; }
  else if (step === "ai") { title = t("w_ai"); sec = aiSection(); body = [sec.el]; }
  else if (step === "perso") { title = t("w_perso"); sec = persoSection(); body = [sec.el]; }
  else if (step === "organize") { title = t("w_organize"); sec = organizeSection(true); body = [h("p", {}, t("w_organize_p")), sec.el]; }
  else if (step === "sched") { title = t("w_sched"); sec = schedSection(); body = [sec.el]; }
  else {
    title = t("w_finish");
    body = [h("p", {}, t("finish_p")), h("div", {class: "actions"},
      h("button", {class: "primary", onclick: safe(async () => { await startRun(false); go("today"); })}, t("btn_analyze_now")),
      h("button", {onclick: safe(async () => { await startRun(true); go("today"); })}, t("btn_demo")),
      h("button", {class: "ghost", onclick: () => go("today")}, t("btn_dashboard")))];
  }
  const goStep = n => { clearTimers(); state.wizardStep = Math.max(0, Math.min(total - 1, n)); render(); };
  const next = h("button", {class: "primary", type: "button"}, nextLabel);
  next.addEventListener("click", safe(async () => {
    if (!sec) return goStep(state.wizardStep + 1);
    if (tested === false) { await sec.save().catch(() => {}); return goStep(state.wizardStep + 1); }  // « Continuer quand même »
    next.disabled = true;
    try {
      if (step === "mail" || step === "ai") {
        if (step === "mail" && !sec.hasPassword()) { toast(t("pw_missing"), true); return; }
        tested = await sec.test();
        if (!tested) { next.textContent = t("btn_anyway"); return; }
      } else await sec.save();
      goStep(state.wizardStep + 1);
    } finally { next.disabled = false; }
  }));
  const nav = h("div", {class: "wiznav"}, state.wizardStep > 0 && step !== "finish" ? h("button", {type: "button", onclick: () => goStep(state.wizardStep - 1)}, t("btn_back")) : h("span"),
    step !== "finish" && h("div", {class: "actions"}, next));
  // à l'arrivée sur l'écran final, on marque l'assistant comme terminé
  if (step === "finish") api("/api/config/save", {app: {setup_done: true}}).then(() => { state.st.setup_done = true; }).catch(() => {});
  const skip = h("div", {style: "text-align:center;margin-top:10px"}, step !== "finish" && h("button", {class: "ghost", onclick: safe(async () => { await api("/api/config/save", {app: {setup_done: true}}); await loadStatus(); go("settings"); })}, t("btn_skip")));
  return [h("div", {class: "wiz"}, h("div", {class: "steps"}, STEPS.map((_, i) => h("i", {class: i <= state.wizardStep ? "on" : ""}))),
    h("div", {class: "panel"}, h("h3", {}, title), body, msg), nav, skip)];
}
async function setLang(l) {
  state.lang = l; state.langSet = true;
  await api("/api/config/save", {app: {language: l}, agent: {language: l === "en" ? "English" : "français"}});
  await loadStatus(); await loadConfig(); render();
}

/* ---------- onglet Réglages ---------- */
async function viewSettings() {
  await loadConfig();
  const mk = (title, sec) => {
    const btn = h("button", {class: "primary", type: "button"}, t("btn_save"));
    btn.addEventListener("click", safe(async () => { btn.disabled = true; try { await sec.save(); toast(t("saved")); await loadStatus(); } finally { btn.disabled = false; } }));
    return h("div", {class: "panel"}, h("h3", {}, title), sec.el, h("div", {style: "margin-top:12px"}, btn));
  };
  const lang = h("select", {"aria-label": t("language"), onchange: safe(ev => setLang(ev.target.value))},
    [["fr", "Français"], ["en", "English"]].map(([v, l]) => h("option", {value: v, selected: v === state.lang}, l)));
  const general = h("div", {class: "panel"}, h("h3", {}, t("set_general")), field(t("language"), lang),
    h("div", {class: "actions", style: "margin:10px 0"},
      h("button", {onclick: () => { state.wizardStep = 0; api("/api/config/save", {app: {setup_done: false}}).then(() => loadStatus()).then(() => render()).catch(e => toast(e.message, true)); }}, t("rerun_wizard")),
      state.st.demo_count > 0 && h("button", {onclick: safe(async () => { await api("/api/demo/clear", {}); toast(t("demo_cleared")); await loadStatus(); })}, t("clear_demo")),
      h("button", {class: "danger", onclick: safe(async () => { await api("/api/quit", {}); document.body.replaceChildren(h("p", {style: "text-align:center;margin-top:20vh"}, t("quit_done"))); })}, t("quit_btn"))),
    h("div", {class: "hint"}, t("version", {v: state.st.version}), state.cfg.config_path ? " · " + t("cfg_path", {path: state.cfg.config_path}) : ""));
  return [pageHead(t("tab_settings")), mk(t("set_mail"), accountsSection()), mk(t("set_ai"), aiSection()), mk(t("set_perso"), persoSection()), mk(t("set_organize"), organizeSection(false)), mk(t("set_sched"), schedSection()), general];
}

/* ---------- navigation ---------- */
const views = {today: viewToday, mails: viewMails, deadlines: viewDeadlines, activity: viewActivity, settings: viewSettings};
async function render(quiet) {
  const view = document.getElementById("view");
  clearTimers();
  const y = window.scrollY;
  try {
    if (!state.st) await loadStatus(); else if (!quiet) await loadStatus();
    renderHeader();
    document.querySelectorAll("#tabs button").forEach(b => b.setAttribute("aria-current", b.dataset.tab === state.tab ? "page" : "false"));
    if (!state.st.setup_done) { await loadConfig(); view.replaceChildren(...renderWizard()); return; }
    view.replaceChildren(...await views[state.tab](quiet));
    if (quiet) window.scrollTo(0, y);
  } catch (e) { view.replaceChildren(emptyBox(t("load_fail"), e.message)); }
}
function go(tab) { state.tab = tab; history.replaceState(null, "", "#" + tab); render(); }
document.querySelectorAll("#tabs button").forEach(b => b.addEventListener("click", () => go(b.dataset.tab)));
if (views[location.hash.slice(1)]) state.tab = location.hash.slice(1);
if (window.addEventListener) window.addEventListener("hashchange", () => { const tab = location.hash.slice(1); if (views[tab] && tab !== state.tab) { state.tab = tab; render(); } });
render();
setInterval(() => { if (!document.hidden && state.st && state.st.setup_done && state.tab !== "mails" && state.tab !== "settings" && !document.activeElement.matches("input,select,textarea")) render(true); }, 60000);
</script>
</body>
</html>
"""
