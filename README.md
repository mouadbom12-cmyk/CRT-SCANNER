# CRT Scanner YTRRR — site web

Version web du script Pine « CRT-SCAN » : graphique style TradingView, tableau Top N, watchlist, alertes A+++.

## Lancer
1. Installer Python 3 (https://python.org — cocher « Add to PATH »). Aucune librairie à installer.
2. Double-clic sur **START.bat** (Windows) ou `./start.sh` (Mac/Linux).
3. Le navigateur s'ouvre sur http://localhost:8765

## Données (sans clé API)
- Yahoo Finance : forex (EURUSD=X, JPY=X…), or GC=F, argent SI=F, Nasdaq NQ=F, S&P ES=F, Dow YM=F, DAX ^GDAXI, pétrole CL=F / BZ=F, DXY, US10Y, US02Y, VIX
- Binance : crypto (BTCUSDT, ETHUSDT…)
- Historique : 1H sur ~2 ans (pour 4H / D / W / MN) + 15m sur 59 jours (ou 5m en mode rapide)
- Mise à jour toutes les 20 s (réglable). Les métaux / indices utilisent les futures CME, donc les prix diffèrent un peu des CFD OANDA.

## Fichiers
- `server.py` : récupère et met en cache les bougies
- `web/engine.js` : logique CRT (port fidèle du Pine : CRT, key levels HP, confirmation iFVG/SMT/sweep, exécution, notation, bias)
- `web/worker.js` : calcul en arrière-plan (l'interface ne lag pas)
- `web/app.js` : interface

Paramètres (⚙) : tous les inputs du Pine + la liste des instruments (NOM | yahoo/binance | ticker | paire SMT | inverse).
Flèches ↑ ↓ : changer d'instrument.
