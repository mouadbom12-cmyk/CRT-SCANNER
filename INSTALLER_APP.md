# CRT Scanner YTRRR — installer l'app (PC + téléphone)

L'app = le site + un serveur en ligne qui récupère les données (Yahoo / Binance, sans clé API).
Une seule adresse en ligne -> tu installes l'app sur Android ET sur Windows.

## 1. Mettre le serveur en ligne (gratuit, ~10 min, une seule fois)
1. Crée un compte sur https://github.com puis un dépôt **privé** `crt-scanner`.
2. « Add file » → « Upload files » → glisse TOUT le contenu de ce dossier (server.py, web/, render.yaml…) → Commit.
3. Crée un compte sur https://render.com (connexion avec GitHub).
4. « New + » → « Blueprint » → choisis le dépôt `crt-scanner` → « Apply ».
   (render.yaml configure tout : Python, commande de démarrage, plan gratuit.)
5. Après 2-3 min tu as une adresse du type `https://crt-scanner-ytrrr.onrender.com`.

Note plan gratuit Render : le serveur s'endort après 15 min sans visite ; la 1re ouverture prend alors ~40 s.

## 2. Installer sur le téléphone (Android)
1. Ouvre l'adresse Render dans **Chrome**.
2. Menu ⋮ → « Installer l'application » (ou « Ajouter à l'écran d'accueil »).
3. L'icône CRT Scan apparaît : l'app s'ouvre en plein écran comme une vraie app.
   iPhone : Safari → Partager → « Sur l'écran d'accueil ».

## 3. Installer sur le PC (Windows)
1. Ouvre la même adresse dans Chrome ou Edge.
2. Clique sur le bouton **⤓ Installer** en haut (ou l'icône d'installation dans la barre d'adresse).
3. L'app a sa fenêtre, son icône sur le bureau et dans la barre des tâches.

Option sans internet-serveur : double-clic sur START.bat (serveur local), puis bouton « ⤓ Installer » sur http://localhost:8765.

## Alertes
Bouton 🔔 → autoriser les notifications. Son + notification quand un nouveau A+++ apparaît
(l'app doit être ouverte ; sur téléphone, garde-la en arrière-plan).
