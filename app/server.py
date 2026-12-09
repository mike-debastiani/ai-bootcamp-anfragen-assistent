"""Lokaler Webserver (nur Python-Standardbibliothek).

Start:  python3 -m app.server   ->  http://localhost:8000
"""
from __future__ import annotations

import json
import logging
import os
import threading
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from app import core

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.environ.get("ANFRAGEN_DATA_DIR", ROOT / "data"))
STORE = DATA_DIR / "anfragen.json"
STATIC = Path(__file__).with_name("static")
PORT = int(os.environ.get("PORT", "8000"))

DATA_DIR.mkdir(parents=True, exist_ok=True)
logging.basicConfig(filename=DATA_DIR / "app.log", level=logging.INFO,
                    format="%(asctime)s %(message)s")
LOG = logging.getLogger("anfragen")
_lock = threading.Lock()


def lade() -> dict:
    return json.loads(STORE.read_text(encoding="utf-8")) if STORE.exists() else {}


def speichere(daten: dict) -> None:
    STORE.write_text(json.dumps(daten, ensure_ascii=False, indent=2), encoding="utf-8")


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):  # Standard-Zugriffslog unterdrücken
        pass

    def _json(self, code: int, payload) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _body(self) -> dict:
        try:
            n = int(self.headers.get("Content-Length", 0))
        except ValueError:
            raise core.EingabeFehler("Ungültiger Content-Length.") from None
        if n < 0 or n > 10_000:
            raise core.EingabeFehler("Anfrage zu gross.")
        return json.loads(self.rfile.read(n) or b"{}")

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            body = (STATIC / "index.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path == "/api/faq":
            self._json(200, core.lade_faq())
        elif self.path == "/api/kennzahlen":
            with _lock:
                self._json(200, core.kennzahlen(list(lade().values())))
        elif self.path == "/api/anfragen":
            with _lock:
                self._json(200, list(lade().values())[::-1])
        else:
            self._json(404, {"fehler": "Nicht gefunden"})

    def do_POST(self):
        try:
            teile = self.path.strip("/").split("/")
            if teile == ["api", "anfragen"]:
                rec = core.verarbeite(self._body().get("text"))
                rec["erstellt"] = datetime.now().isoformat(timespec="seconds")
                with _lock:
                    daten = lade()
                    daten[rec["id"]] = rec
                    speichere(daten)
                LOG.info(json.dumps(core.log_zeile(rec)))
                return self._json(201, rec)
            if len(teile) == 4 and teile[:2] == ["api", "anfragen"] and teile[3] in ("freigeben", "verwerfen"):
                ziel = "freigegeben" if teile[3] == "freigeben" else "verworfen"
                body = self._body()
                with _lock:
                    daten = lade()
                    if teile[2] not in daten:
                        return self._json(404, {"fehler": "Anfrage unbekannt"})
                    rec = core.setze_status(daten[teile[2]], ziel, body.get("entwurf"), body.get("pruefdauer_s"))
                    speichere(daten)
                LOG.info(json.dumps(core.log_zeile(rec)))
                return self._json(200, rec)
            return self._json(404, {"fehler": "Nicht gefunden"})
        except (core.EingabeFehler, ValueError) as exc:  # JSONDecodeError ist ein ValueError
            LOG.info(json.dumps({"fehlertyp": "eingabe"}))
            return self._json(400, {"fehler": str(exc)})


def main() -> None:
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print(f"Anfragen-Assistent läuft auf http://localhost:{PORT}  (Beenden: Ctrl+C)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nBeendet.")


if __name__ == "__main__":
    main()
