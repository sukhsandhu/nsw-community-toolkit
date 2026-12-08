import json
import threading
import tempfile
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

from device_desk import Demo, Entity, HomeAssistant, base_url, device_pages


class FakeServer(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, status, data):
        raw = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if self.headers.get("Authorization") != "Bearer demo-fixture":
            return self.reply(401, {})
        if self.server.redirect:
            self.send_response(302)
            self.send_header("Location", "/unexpected")
            self.end_headers()
            return
        if self.path != "/api/states":
            return self.reply(404, {})
        self.reply(200, [{"entity_id": "light.room", "state": self.server.state,
                          "attributes": {"friendly_name": "Welcome room"}}])

    def do_POST(self):
        if self.headers.get("Authorization") != "Bearer demo-fixture":
            return self.reply(401, {})
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if self.path not in ("/api/services/light/turn_on", "/api/services/light/turn_off") or body != {"entity_id": "light.room"}:
            return self.reply(400, {})
        self.server.state = self.path.rsplit("_", 1)[1]
        self.reply(200, [])


class DeviceTests(unittest.TestCase):
    def test_fictional_welcome_room_door_sensor(self):
        sample = [{"entity_id": "binary_sensor.welcome_door", "state": "on",
                   "attributes": {"friendly_name": "Welcome room door"}}]
        api = HomeAssistant("https://venue.example.invalid", "offline-fixture")
        with patch.object(api, "_request", return_value=sample) as request:
            rows = api.states()
        request.assert_called_once_with("states")
        self.assertEqual(rows, [Entity("binary_sensor.welcome_door", "Welcome room door", "on")])
        self.assertFalse(rows[0].can_switch)

    def test_public_directory_template(self):
        directory = device_pages(Path(__file__).with_name("device-pages.example.json"))
        self.assertEqual(len(directory), 2)
        self.assertTrue(all(url.endswith(".invalid/") for url in directory.values()))

    def test_directory_rejects_duplicate_names_and_embedded_credentials(self):
        row = {"name": "Printer", "url": "https://printer.example.invalid/"}
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / "pages.json"
            for entries in ([row, row], [dict(row, url="https://user:password@localhost")]):
                file.write_text(json.dumps(entries), encoding="utf-8")
                with self.assertRaises(ValueError):
                    device_pages(file)

    def test_demo_is_mutable_and_separate(self):
        a, b = Demo(), Demo()
        fan = a.states()[0]
        a.power(fan, "on")
        self.assertEqual(a.states()[0].state, "on")
        self.assertEqual(b.states()[0].state, "off")

    def test_supported_domains(self):
        for domain in ("light", "fan", "switch"):
            self.assertTrue(Entity(domain + ".entry", "Entry", "on").can_switch)

    def test_noncontrollable_rows(self):
        for name, state in (("sensor.temp", "21"), ("fan.hall", "unavailable"), ("switch.point", "unknown")):
            with self.subTest(name=name), self.assertRaises(ValueError):
                Demo().power(Entity(name, name, state), "on")

    def test_local_http_opt_in(self):
        self.assertEqual(base_url("http://localhost:8123/", False), "http://localhost:8123")
        for address in ("http://192.168.1.2:8123", "http://hall.local:8123", "http://[fd12::1]:8123"):
            with self.subTest(address=address):
                with self.assertRaises(ValueError):
                    base_url(address, False)
                self.assertEqual(base_url(address, True), address)

    def test_rejects_invalid_addresses(self):
        for address in ("http://example.com", "ftp://localhost", "https://x/path", "https://user:pass@x"):
            with self.subTest(address=address), self.assertRaises(ValueError):
                base_url(address, True)

    def test_unknown_action_rejected(self):
        with self.assertRaises(ValueError):
            Demo().power(Demo().states()[0], "start")

    def test_authenticated_rest_round_trip_and_failures(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), FakeServer)
        server.state = "off"
        server.redirect = False
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            address = "http://127.0.0.1:" + str(server.server_port)
            api = HomeAssistant(address, "demo-fixture")
            row, = api.states()
            self.assertEqual((row.name, row.state), ("Welcome room", "off"))
            api.power(row, "on")
            self.assertEqual(api.states()[0].state, "on")
            api.power(row, "off")
            self.assertEqual(api.states()[0].state, "off")
            with self.assertRaisesRegex(ValueError, "401"):
                HomeAssistant(address, "invalid-fixture").states()
            server.redirect = True
            with self.assertRaisesRegex(ValueError, "302"):
                api.states()
        finally:
            server.shutdown()
            thread.join()
            server.server_close()
