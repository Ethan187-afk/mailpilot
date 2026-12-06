# mailpilot — Guide d'utilisation

🇬🇧 [Read in English](GUIDE.md)

Aucune connaissance technique requise. Choisis ton ordinateur ci-dessous.

## 1. Installer

### 🍎 Mac (puce Apple : M1, M2, M3, M4…)
1. Ouvre la [page des versions](https://github.com/Ethan187-afk/mailpilot/releases/latest) et télécharge **mailpilot-macos.dmg**.
2. Ouvre le fichier et glisse **mailpilot** dans **Applications**.
3. **Au premier lancement seulement :** ouvre *Applications*, **clic droit** sur mailpilot → **Ouvrir** → **Ouvrir**.
   (macOS prévient pour les apps sans certificat Apple payant. C'est normal.)

### 🪟 Windows
1. Télécharge **mailpilot-windows.zip** depuis la [page des versions](https://github.com/Ethan187-afk/mailpilot/releases/latest).
2. Clic droit sur le fichier → **Extraire tout**.
3. Ouvre le nouveau dossier et double-clique **mailpilot.exe**.
4. Si une fenêtre bleue « Windows a protégé votre ordinateur » apparaît : **Informations complémentaires → Exécuter quand même**.

### 🐧 Linux, ou Mac Intel
Pas d'installeur pour l'instant. Il faut [Python 3.11+](https://www.python.org/downloads/), puis dans un terminal :
```bash
git clone https://github.com/Ethan187-afk/mailpilot.git
cd mailpilot
python3 -m venv .venv && source .venv/bin/activate
pip install -e .
mailpilot
```
La fois suivante : `cd mailpilot && source .venv/bin/activate && mailpilot`.

## 2. Premier lancement : l'assistant (environ 3 minutes)

Ton navigateur s'ouvre tout seul sur une page qui te guide. Elle tourne **uniquement sur ton ordinateur** ; rien n'est mis en ligne.

1. **Langue** — Français ou English.
2. **Boîte mail** — choisis Gmail, iCloud ou Yahoo et suis les étapes pour créer un **mot de passe d'application**
   (un code séparé qui donne à mailpilot un accès limité et révocable ; ton vrai mot de passe n'est jamais utilisé).
   Clique **Tester la connexion**.
3. **IA** — deux choix :
   - **Privée et gratuite** : tourne sur ton ordinateur avec [Ollama](https://ollama.com). Installe d'abord Ollama, puis l'assistant télécharge le modèle (environ 5 Go, une seule fois). Rien ne quitte ton ordinateur.
   - **Simple et précise** : Claude. Colle une clé API de [console.anthropic.com](https://console.anthropic.com). Le texte de tes mails est envoyé à Anthropic.
   Tu hésites ? Commence par *Privée et gratuite*, tu pourras changer plus tard.
4. **Adapte-le à toi** — écris en mots simples ce qui compte (« mon patron est toujours urgent », « ignore les promos »), ajuste les catégories, choisis combien de jours regarder en arrière.
5. **Rappel quotidien** — choisis une heure. Tu reçois une notification avec tes échéances.

L'assistant te demande aussi si mailpilot peut **ranger ta boîte** (un dossier par catégorie, pubs à la corbeille). Les mails importants ne bougent jamais, rien n'est supprimé définitivement et chaque déplacement s'annule depuis l'onglet **Activité**.

Tu peux ajouter **plusieurs boîtes mail** (étape 2, *Ajouter une boîte mail*).

À la fin, clique **Analyser mes mails** (ou **Essayer avec des mails d'exemple** pour voir le résultat sans toucher à ta boîte).

## 3. Au quotidien

- **Aujourd'hui** : ce qui demande ton attention en premier.
- **Mails** : tout est trié et consultable ; corrige un mauvais tri avec *Corriger le tri*.
- **Activité** : aperçu de ce qui serait rangé, application, et **annulation** de chaque action.
- **Échéances** : coche comme faite, reporte, ajoute les tiennes, exporte vers ton calendrier.
- **Réglages** : modifie tout ce que l'assistant a demandé. Aucun fichier à éditer.

Pour fermer mailpilot : **Réglages → Quitter mailpilot**. Le rappel quotidien continue de fonctionner app fermée.
Pour le rouvrir : lance l'app comme n'importe quelle autre.

## 4. Un souci ?

| Problème | Solution |
|---|---|
| « Mot de passe incorrect » | Utilise le **mot de passe d'application**, pas le normal. Vérifie qu'IMAP est activé (Gmail : Paramètres → Transfert et POP/IMAP). |
| « IA injoignable » | Ouvre l'app Ollama, ou passe à Claude dans les Réglages. |
| « Modèle non téléchargé » | Réglages → IA → **Télécharger le modèle**. |
| Pas de rappel à l'heure prévue | L'ordinateur doit être allumé. Avec Ollama, il doit tourner. |
| Résultats imprécis | Les petits modèles locaux se trompent sur les dates. Passe à Claude dans les Réglages. |
| Outlook / Microsoft 365 | Expérimental : Microsoft bloque les mots de passe d'application sur beaucoup de comptes. |
| Autre chose | Regarde le journal (Mac : `~/Library/Logs/mailpilot.log`, Windows : `%LOCALAPPDATA%\mailpilot\mailpilot.log`) et [ouvre un ticket](https://github.com/Ethan187-afk/mailpilot/issues). Ne colle jamais tes mots de passe ni tes mails. |

## 5. Désinstaller
Supprime l'app. Pour effacer aussi tes données : Mac `~/Library/Application Support/mailpilot`, Windows `%APPDATA%\mailpilot` et `%LOCALAPPDATA%\mailpilot`. Désactive d'abord le rappel dans **Réglages → Rappel automatique**.
