# ✉️ mailpilot

**Un assistant IA qui lit tes mails, les trie, les résume et te rappelle les échéances.**
Privé par défaut (l'IA tourne sur ton ordinateur), plusieurs boîtes mail à la fois, et sans terminal.

🇬🇧 [Read in English](README.md)

📖 **Nouveau ? Lis le [guide pas à pas](GUIDE.fr.md).**

<!-- Ajoute des captures ici : docs/today.png, docs/setup.png -->

## Ce qu'il fait

- **Trie** chaque mail : catégorie, priorité 1 à 5, « action requise ou non »
- **Résume** en 1 à 2 phrases
- **Repère les échéances** (« à payer avant le 15 », « à rendre vendredi ») et les transforme en vraies dates
- **Te rappelle** : notification quotidienne, liste d'échéances à cocher ou reporter, export vers ton calendrier (`.ics`)
- **Range ta boîte** (optionnel) : classe les mails dans des dossiers (Famille, Travail…) et envoie les pubs à la corbeille. Les mails importants ne bougent jamais, rien n'est supprimé définitivement, chaque action est annulable
- **Plusieurs boîtes mail** (Gmail, iCloud, Yahoo…) au même endroit
- **Adaptable** : dis-lui en mots simples ce qui compte pour toi (« mon patron est toujours urgent »)

## Installation — sans terminal

| | |
|---|---|
| 🍎 **Mac** (Apple silicon) | Télécharge `mailpilot-macos.dmg` depuis la [dernière version](https://github.com/Ethan187-afk/mailpilot/releases/latest), glisse **mailpilot** dans *Applications*. **Premier lancement :** clic droit sur l'app → **Ouvrir** → **Ouvrir** (l'app n'est pas signée avec un certificat Apple payant, macOS le demande une fois). |
| 🪟 **Windows** | Télécharge `mailpilot-windows.zip`, clic droit → *Extraire tout*, ouvre le dossier et double-clique **mailpilot.exe**. Si Windows affiche un écran bleu : **Informations complémentaires → Exécuter quand même** (l'app n'est pas signée avec un certificat payant). |

Ton navigateur s'ouvre sur un **assistant de démarrage** (environ 3 minutes) :

1. **Langue** : Français ou English.
2. **Ta boîte mail** : choisis Gmail, iCloud ou Yahoo. L'assistant te donne les étapes exactes (et le bon lien) pour créer un **mot de passe d'application** : un code spécial qui donne un accès limité à ta boîte. Le bouton *Tester la connexion* te dit tout de suite si ça marche.
3. **Ton IA** : *Privée et gratuite* (tourne sur ton ordinateur avec [Ollama](https://ollama.com) ; l'assistant télécharge le modèle pour toi, environ 5 Go) ou *Simple et précise* (Claude avec ta clé API : le texte de tes mails est envoyé à Anthropic).
4. **Adapte-le à toi** : consignes en langage courant, catégories, période analysée.
5. **Rappel quotidien** : choisis une heure, reçois une notification de tes échéances.

Tout se modifie ensuite dans l'onglet **Réglages**. Aucun fichier à éditer.

## Confidentialité

| | |
|---|---|
| Où est l'IA ? | **Locale (Ollama)** : sur ton ordinateur, rien n'en sort. **Claude / OpenAI** : le texte de chaque mail est envoyé à ce service. L'assistant le dit clairement. |
| Peut-il modifier ma boîte ? | Seulement si tu actives le *Rangement*, et uniquement pour déplacer des mails (dossiers, corbeille). Jamais de suppression définitive ni d'envoi. Chaque action est dans l'onglet Activité avec un bouton Annuler. |
| Où est mon mot de passe ? | Dans le coffre sécurisé du système (Trousseau macOS, fichier protégé par DPAPI sous Windows). Jamais dans un fichier de réglages, jamais réaffiché dans l'interface. |
| L'interface est-elle exposée sur le réseau ? | Non. Elle n'écoute que sur `127.0.0.1` (ton ordinateur), vérifie l'hôte de chaque requête et exige un jeton aléatoire pour toute modification. |
| Un mail piégé peut-il tromper l'IA ? | Le texte d'un mail est traité comme une donnée, jamais comme une instruction, et une promo ne peut pas relever sa propre priorité (garanti par le code, pas seulement par le prompt). Essaie : les *mails d'exemple* en contiennent un. |

## FAQ

**C'est quoi un mot de passe d'application, et pourquoi pas le mien ?**
Google, Apple et Yahoo n'autorisent pas d'autres programmes à utiliser ton vrai mot de passe. Un mot de passe d'application est un code à part, que tu peux révoquer à tout moment sans toucher à ton vrai mot de passe.

**Quelle IA choisir ?**
Commence par *Privée et gratuite* si ton ordinateur a moins de 5 ans environ. Si les résultats sont imprécis (les petits modèles locaux se trompent sur les dates et les alertes de sécurité) ou si c'est lent, passe à *Simple et précise* dans les Réglages.

**Rien ne se passe à l'heure prévue.**
L'ordinateur doit être allumé, et Ollama ouvert si tu utilises l'IA locale. Regarde le journal (`~/Library/Logs/mailpilot.log` sur Mac, `%LOCALAPPDATA%\mailpilot\mailpilot.log` sous Windows).

**Outlook / Microsoft 365 ?**
Microsoft a désactivé les mots de passe d'application pour IMAP sur beaucoup de comptes : c'est *expérimental*. La connexion sécurisée (OAuth) est prévue.

**Comment quitter ?**
Réglages → *Quitter mailpilot*.

## Pour les développeurs

Python ≥ 3.11, **zéro dépendance** (bibliothèque standard).

```bash
pip install -e .
mailpilot            # ouvre l'interface
mailpilot run        # analyser les nouveaux mails en ligne de commande
mailpilot --help     # digest, deadlines, ics, notify, daily, schedule, set-password...
```

Les réglages sont dans `config.toml` (macOS : `~/Library/Application Support/mailpilot`, Windows : `%APPDATA%\mailpilot`, Linux : `~/.config/mailpilot`), voir [`config.example.toml`](config.example.toml). Un `./mailpilot.toml` est prioritaire.

```bash
python -m unittest discover -s tests -v     # Node est optionnel : il lance un test de l'interface (faux DOM)
```

Ajouter une langue : traduire l'objet `I18N` dans `web_ui.py` (un test vérifie que chaque clé existe dans chaque langue). Ajouter un fournisseur d'IA : ~15 lignes dans `llm.py`.
Les versions sont construites par GitHub Actions quand tu pousses un tag (`git tag v0.3.0 && git push --tags`).

## Feuille de route

- [ ] Connexion avec Google / Microsoft (sans mot de passe d'application)
- [ ] Installeurs signés et notarisés ; vrai installeur Windows
- [ ] Brouillons de réponse (jamais envoyés automatiquement)
- [ ] Paquet Linux, davantage de langues

## Licence

MIT
