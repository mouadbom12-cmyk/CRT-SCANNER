#!/usr/bin/env python3
"""CRT Scanner YTRRR - serveur local (aucune cle API, aucune dependance a installer).

Recupere les bougies sur les sources publiques :
  - Yahoo Finance (forex, or, argent, indices, petrole, DXY, taux, VIX)
  - Binance (crypto)
puis les sert au site avec un cache, pour que le navigateur ne lag pas.

Lancer :  python server.py   ->  http://localhost:8765
"""
import gzip, json, os, sys, time, threading, urllib.request, urllib.parse, webbrowser
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

PORT = int(os.environ.get("PORT", "8765"))
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "web")
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36",
      "Accept": "application/json,text/plain,*/*"}
TTL = {"1m": 5, "5m": 8, "15m": 10, "1h": 45, "1d": 300, "1wk": 900, "1mo": 1800}
CACHE, LOCKS, GLOCK = {}, {}, threading.Lock()


def http_json(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode("utf-8"))


def yahoo(tk, tf, days):
    now = int(time.time())
    p1 = now - int(days) * 86400
    last = None
    for host in ("query1", "query2"):
        try:
            u = (f"https://{host}.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(tk)}"
                 f"?interval={tf}&period1={p1}&period2={now + 120}&includePrePost=false&events=")
            res = http_json(u)["chart"]["result"][0]
            ts = res.get("timestamp") or []
            q = res["indicators"]["quote"][0]
            out = {"t": [], "o": [], "h": [], "l": [], "c": []}
            for i, t in enumerate(ts):
                o, h, l, c = q["open"][i], q["high"][i], q["low"][i], q["close"][i]
                if o is None or h is None or l is None or c is None:
                    continue
                out["t"].append(t * 1000); out["o"].append(o); out["h"].append(h); out["l"].append(l); out["c"].append(c)
            return out
        except Exception as e:  # essaie l'autre serveur Yahoo
            last = e
    raise last


BIN_IV = {"1m": "1m", "5m": "5m", "15m": "15m", "1h": "1h", "1d": "1d", "1wk": "1w", "1mo": "1M"}


def binance(tk, tf, n):
    n = max(1, min(int(n), 25000))
    rows, end, last = [], None, None
    for host in ("https://api.binance.com", "https://data-api.binance.vision"):
        try:
            rows, end = [], None
            while len(rows) < n:
                lim = min(1000, n - len(rows))
                u = f"{host}/api/v3/klines?symbol={urllib.parse.quote(tk)}&interval={BIN_IV[tf]}&limit={lim}" + (f"&endTime={end}" if end else "")
                part = http_json(u)
                if not part:
                    break
                rows = part + rows
                end = part[0][0] - 1
                if len(part) < lim:
                    break
            break
        except Exception as e:
            last = e
            rows = []
    if not rows and last:
        raise last
    out = {"t": [], "o": [], "h": [], "l": [], "c": []}
    for r in rows:
        out["t"].append(r[0]); out["o"].append(float(r[1])); out["h"].append(float(r[2]))
        out["l"].append(float(r[3])); out["c"].append(float(r[4]))
    return out


def fetch(src, tk, tf, arg):
    key = (src, tk, tf, arg)
    with GLOCK:
        lk = LOCKS.setdefault(key, threading.Lock())
    with lk:  # une seule requete reelle par cle, les autres attendent le cache
        hit = CACHE.get(key)
        if hit and time.time() - hit[0] < TTL.get(tf, 30):
            return hit[1]
        try:
            data = binance(tk, tf, arg) if src == "binance" else yahoo(tk, tf, arg)
            CACHE[key] = (time.time(), data)
            return data
        except Exception:
            if hit:  # donnees un peu anciennes plutot que rien
                return hit[1]
            raise


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=ROOT, **k)

    def log_message(self, *a):
        pass

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def send_json(self, obj, code=200):
        b = json.dumps(obj, separators=(",", ":")).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        if len(b) > 1024 and "gzip" in self.headers.get("Accept-Encoding", ""):
            b = gzip.compress(b, 5)
            self.send_header("Content-Encoding", "gzip")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        if u.path == "/api/bars":
            q = {k: v[0] for k, v in urllib.parse.parse_qs(u.query).items()}
            src, tk, tf = q.get("src", "yahoo"), q.get("tk", ""), q.get("tf", "15m")
            arg = q.get("n") if src == "binance" else q.get("days", "5")
            if not tk or tf not in TTL:
                return self.send_json({"error": "parametres invalides"}, 400)
            try:
                return self.send_json(fetch(src, tk, tf, arg))
            except Exception as e:
                return self.send_json({"error": f"{tk}: {e}"}, 502)
        if u.path == "/api/ping":
            return self.send_json({"ok": True, "t": time.time()})
        return super().do_GET()


if __name__ == "__main__":
    online = "PORT" in os.environ  # Render / Koyeb / VPS fournissent PORT
    host = os.environ.get("HOST", "0.0.0.0" if online else "127.0.0.1")
    srv = ThreadingHTTPServer((host, PORT), Handler)
    url = f"http://localhost:{PORT}"
    print(f"CRT Scanner YTRRR  ->  {url}   (Ctrl+C pour arreter)", flush=True)
    if "--no-browser" not in sys.argv and not online:
        threading.Timer(1.0, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
