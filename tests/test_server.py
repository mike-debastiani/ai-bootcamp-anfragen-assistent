"""Integrationstest des Servers inkl. Freigabepfad (A5). Startet einen Server auf freiem Port."""
import http.client
import json
import os
import tempfile
import threading
import unittest

os.environ["ANFRAGEN_DATA_DIR"] = tempfile.mkdtemp()  # vor dem Import setzen
from app import server  # noqa: E402


class TestServer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = server.ThreadingHTTPServer(("127.0.0.1", 0), server.Handler)
        cls.port = cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def req(self, methode, pfad, body=None, headers=None):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        daten = json.dumps(body).encode() if body is not None else None
        c.request(methode, pfad, body=daten, headers=headers or {"Content-Type": "application/json"})
        r = c.getresponse()
        return r.status, json.loads(r.read() or b"null")

    def test_entwurf_freigeben_mit_bearbeitung(self):
        code, rec = self.req("POST", "/api/anfragen", {"text": "Bis wann kann ich mich für das Modul anmelden?"})
        self.assertEqual((code, rec["status"]), (201, "entwurf"))
        code, rec = self.req("POST", f"/api/anfragen/{rec['id']}/freigeben", {"entwurf": "Geprüfter Text"})
        self.assertEqual((code, rec["status"], rec["entwurf"]), (200, "freigegeben", "Geprüfter Text"))
        code, _ = self.req("POST", f"/api/anfragen/{rec['id']}/verwerfen", {})
        self.assertEqual(code, 400)  # Freigabe ist endgültig

    def test_faq_wird_ausgeliefert(self):
        code, faq = self.req("GET", "/api/faq")
        self.assertEqual(code, 200)
        self.assertTrue(all({"id", "titel", "text"} <= set(f) for f in faq))

    def test_kennzahlen_endpunkt(self):
        code, k = self.req("GET", "/api/kennzahlen")
        self.assertEqual(code, 200)
        self.assertIn("anteil_angepasst", k)

    def test_fehlerfaelle(self):
        self.assertEqual(self.req("POST", "/api/anfragen/unbekannt/freigeben", {})[0], 404)
        self.assertEqual(self.req("POST", "/api/anfragen", {"text": ""})[0], 400)
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        c.putrequest("POST", "/api/anfragen")
        c.putheader("Content-Length", "abc")
        c.endheaders()
        self.assertEqual(c.getresponse().status, 400)


if __name__ == "__main__":
    unittest.main()
