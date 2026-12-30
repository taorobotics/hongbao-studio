"""Exercise the local studio with temporary files and a loopback-only image service."""
import base64
from contextlib import redirect_stderr
import http.client
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import io
import json
from pathlib import Path
import sys
import tempfile
from threading import Thread
import unittest
from unittest.mock import patch


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import local_studio as studio


KEY = "fake-local-test-key"
PAYLOAD = dict(model="gpt-image-2", prompt="仅用于本机测试的羊年画稿", size="1024x1536", n=1)
PHOTO = base64.b64encode(b"local fixture").decode()


class FakeProvider(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"]))
        self.server.calls.append((self.path, self.headers, json.loads(body)))
        self.send_response(self.server.status)
        if self.server.status == 307:
            self.send_header("Location", self.server.base + "/redirected")
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(self.server.result).encode())


class LocalStudioTest(unittest.TestCase):
    def start(self, server):
        thread = Thread(target=server.serve_forever, args=(0.01,), daemon=True)
        thread.start()
        self.addCleanup(server.server_close)
        self.addCleanup(thread.join)
        self.addCleanup(server.shutdown)
        return server

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        (self.root / "index.html").write_text("<body>岁笺</body>", encoding="utf-8")
        self.up = self.start(ThreadingHTTPServer(("127.0.0.1", 0), FakeProvider))
        self.up.base = f"http://127.0.0.1:{self.up.server_port}/test/v1/"
        self.up.calls = []
        self.up.status = 200
        self.up.result = {"data": [{"b64_json": PHOTO, "revised_prompt": "private"}], "other": KEY}
        self.app = self.start(studio.StudioServer(key=KEY, base_url=self.up.base, root=self.root, port=0))

    def request(self, status, method="POST", path=studio.ENDPOINT, body=PAYLOAD, headers=None):
        client = http.client.HTTPConnection("127.0.0.1", self.app.server_port, timeout=3)
        values = {}
        if method == "POST":
            values = {"Origin": self.app.origin, "Content-Type": "application/json; charset=utf-8"}
        values.update(headers or {})
        values = {name: value for name, value in values.items() if value is not None}
        if method != "POST":
            body = None
        elif not isinstance(body, bytes):
            body = json.dumps(body, ensure_ascii=False).encode()
        try:
            client.request(method, path, body, values)
            response = client.getresponse()
            data = response.read()
            self.assertEqual(response.status, status)
            self.assertIsNone(response.getheader("Access-Control-Allow-Origin"))
            self.assertNotIn(KEY.encode(), data)
            self.assertNotIn(PAYLOAD["prompt"].encode(), data)
            if status >= 400:
                self.assertTrue(json.loads(data)["error"]["message"])
            return data
        finally:
            client.close()

    def test_pages_and_optional_package(self):
        self.assertEqual(self.app.server_address[0], "127.0.0.1")
        page = self.request(200, "GET", "/")
        self.assertIn(b'<body data-local-api data-service-host="127.0.0.1">', page)
        self.assertEqual(page, self.request(200, "GET", "/index.html"))
        for path in ("/tools/local_studio.py", "/../index.html", "/hongbao-studio-skill.zip", studio.ENDPOINT):
            self.request(404, "GET", path)
        package = self.root / "output" / studio.PACKAGE
        package.parent.mkdir()
        package.write_bytes(b"mock zip")
        self.assertIn(b"data-skill-package", self.request(200, "GET", "/"))
        self.assertEqual(self.request(200, "GET", "/" + studio.PACKAGE), b"mock zip")
        self.assertFalse(self.up.calls)

    def test_only_same_origin_and_fixed_route(self):
        for headers in ({"Host": "example.org"}, {"Origin": None}, {"Origin": "null"},
                        {"Origin": self.app.origin + ".invalid"}, {"Origin": "https://example.org"},
                        {"Authorization": "Bearer ignored"}, {"X-Base-URL": "https://example.org"}):
            self.request(403, headers=headers)
        self.request(403, "GET", "/", headers={"Host": "localhost"})
        self.request(501, "OPTIONS", headers={"Origin": "https://example.org"})
        self.request(404, path=studio.ENDPOINT + "?base_url=other")
        self.request(404, path="/v1/chat/completions")
        self.assertFalse(self.up.calls)

    def test_strict_json_and_limits(self):
        self.request(415, headers={"Content-Type": "text/plain"})
        self.request(400, headers={"Content-Encoding": "gzip"})
        self.request(400, headers={"Transfer-Encoding": "chunked"})
        self.request(413, body=b"{}", headers={"Content-Length": str(studio.MAX_REQUEST + 1)})
        self.request(400, body=b'{"n":1,"n":1,' + json.dumps(PAYLOAD).encode()[1:])
        for value in (b"invalid", None, [], {}, dict(PAYLOAD, n=2), dict(PAYLOAD, n=True),
                      dict(PAYLOAD, size="auto"), dict(PAYLOAD, model=""), dict(PAYLOAD, model="sk-test"),
                      dict(PAYLOAD, prompt="   "), dict(PAYLOAD, prompt="p" * 16001),
                      dict(PAYLOAD, base_url="https://example.org"), dict(PAYLOAD, other=42)):
            self.request(400, body=value)
        self.app.key = ""
        self.request(503)
        self.assertFalse(self.up.calls)

    def test_only_image_data_returned(self):
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            for size in studio.SIZES:
                request = dict(PAYLOAD, size=size)
                data = self.request(200, body=request, headers={"Cookie": "omit", "X-Other": "omit"})
                self.assertEqual(json.loads(data), {"data": [{"b64_json": PHOTO}]})
                path, headers, forwarded = self.up.calls[-1]
                self.assertEqual(path, "/test/v1/images/generations")
                self.assertEqual(headers["Authorization"], "Bearer " + KEY)
                self.assertNotIn("Cookie", headers)
                self.assertNotIn("X-Other", headers)
                self.assertEqual(forwarded, request)
            link = "https://images.example.invalid/a.png?sig=123"
            self.up.result = {"data": [{"url": link, "secret": KEY}, {"url": "https://example.org"}]}
            self.assertEqual(json.loads(self.request(200)), {"data": [{"url": link}]})
            self.app.upstream = studio.checked_url(self.up.base + "images/generations", upstream=True)
            self.up.result = {"data": [{"b64_json": "data:image/jpeg;base64," + PHOTO}]}
            self.assertEqual(json.loads(self.request(200)), {"data": [{"b64_json": PHOTO}]})
            self.assertEqual(self.up.calls[-1][0], "/test/v1/images/generations")
        self.assertEqual(stderr.getvalue(), "")

    def test_redaction_no_redirects_and_bounded_results(self):
        self.up.result = {"error": {"message": KEY + PAYLOAD["prompt"]}}
        for status, expected in ((307, 502), (403, 403), (429, 429), (500, 502)):
            self.up.status = status
            self.request(expected)
        self.assertEqual(len(self.up.calls), 4)
        self.up.status = 200
        for item in ({}, {"url": "http://127.0.0.1/private"}, {"url": "file:///secret"},
                     {"url": "https://example.org/" + KEY}, {"url": "https://example.org/\udfff"},
                     {"b64_json": "not base64"}):
            self.up.result = {"data": [item]}
            self.request(502)
        self.up.result = {"data": [{"b64_json": PHOTO}]}
        with patch.object(studio, "MAX_RESPONSE", 10):
            self.request(502)
        with patch.object(studio, "MAX_IMAGE", 1):
            self.request(502)

    def test_upstream_url_policy(self):
        self.assertEqual(studio.checked_url(studio.DEFAULT_BASE, upstream=True).hostname, "linoroute.com")
        for url in ("http://example.org/v1", "http://127.0.0.1.example.org/v1", "file:///test",
                    "https://a:b@example.org/v1", "https://example.org/v1?x=y", "https://example.org/#frag"):
            with self.assertRaises(ValueError):
                studio.checked_url(url, upstream=True)


if __name__ == "__main__":
    unittest.main(verbosity=2)
