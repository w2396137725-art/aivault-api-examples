"""Run from the example directory with python3 -m unittest discover -s tests -v."""
import base64
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GLOBAL = "https://api.aivessio.com/v1"
RUSSIA = "https://ru-api.aivessio.com/v1"
# The shell function replaces curl. Only the request construction and response
# handling run in this suite, never a transfer to a real host.
SH = 'curl() { "$PY" -B tests/mock_http.py curl "$@"; }; source ./curl.sh'
CLIENTS = {
    "python": [sys.executable, "-B", "tests/mock_http.py", "client.py"],
    "node": ["node", "--require", "./tests/mock_fetch.cjs", "client.mjs"],
    "curl": ["bash", "-c", SH, "curl.sh"],
}
ANSWER = '{"choices":[{"message":{"content":"OK"}}]}'
SSE = (': keepalive\r\n\r\n'
       'data: {"choices":[{"delta":{"role":"assistant"}}]}\r\n\r\n'
       'data: {"choices":\r\ndata: [{"delta":{"content":"你好"}}]}\r\n\r\n'
       'data: {"choices":[{"delta":{"content":"🌏"}}]}\n\n'
       'data: {"choices":[]}\n\ndata: [DONE]\r\n\r\n')


class Examples(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)

    def call(self, client, *args, reply=ANSWER, status=200, fail=False, **settings):
        trace = self.folder / "trace"
        trace.write_text("")
        # Do not inherit actual credentials, proxies, .curlrc or runtime hooks.
        env = dict(PATH=os.environ["PATH"], PY=sys.executable, PYTHONUTF8="1",
                   HOME=str(self.folder), TRACE=str(trace), REPLY=reply, STATUS=str(status),
                   AIVAULT_API_KEY="offline-test-only", AIVAULT_MODEL="test-a",
                   AIVAULT_MODEL_2="test-b")
        env.update(settings)
        run = subprocess.run(CLIENTS[client] + list(args), cwd=ROOT, env=env,
                             capture_output=True, timeout=10)
        result = (run.stdout + run.stderr).decode("utf-8")
        self.assertNotIn("offline-test-only", result)
        self.assertEqual(run.returncode != 0, fail, result)
        return run.stdout.decode(), [json.loads(x) for x in trace.read_text().splitlines()]

    def test_models_without_model_and_russian_url(self):
        for client in CLIENTS:
            with self.subTest(client=client):
                out, calls = self.call(client, "models", reply='{"data":[{"id":"test-c"}]}',
                                       AIVAULT_BASE_URL=RUSSIA, AIVAULT_MODEL="")
                self.assertIn("test-c", out)
                self.assertEqual(calls, [{"url": RUSSIA + "/models", "body": None}])

    def test_chat_and_compare(self):
        for client in CLIENTS:
            for mode, ids in (("chat", ["test-a"]), ("compare", ["test-a", "test-b"])):
                with self.subTest(client=client, mode=mode):
                    out, calls = self.call(client, mode)
                    self.assertEqual(out.count("OK"), len(ids))
                    self.assertEqual([c["body"]["model"] for c in calls], ids)
                    for c in calls:
                        self.assertEqual(c["url"], GLOBAL + "/chat/completions")
                        self.assertFalse(c["body"]["stream"])
                        self.assertEqual(c["body"]["messages"], calls[0]["body"]["messages"])

    def test_fragmented_unicode_sse_with_crlf(self):
        for client in CLIENTS:
            with self.subTest(client=client):
                out, calls = self.call(client, "stream", reply=SSE)
                self.assertEqual(out, SSE if client == "curl" else "你好🌏\n")
                self.assertTrue(calls[0]["body"]["stream"])

    def test_truncated_and_failed_stream(self):
        for client in ("python", "node"):
            for event in (SSE.split("data: [DONE]")[0], 'data: {"error":"offline-test-only"}\n\n'):
                with self.subTest(client=client):
                    self.call(client, "stream", reply=event, fail=True)

    def test_local_image_encoding(self):
        # Minimal binary fixtures exercise signature selection, not image decoding.
        for mime, data in (("png", b"\x89PNG\r\n\x1a\nabc"), ("jpeg", b"\xff\xd8\xffxyz")):
            img = self.folder / "image with spaces"
            img.write_bytes(data)
            for client in CLIENTS:
                with self.subTest(client=client, mime=mime):
                    _, calls = self.call(client, "vision", str(img))
                    parts = calls[0]["body"]["messages"][0]["content"]
                    expected = "data:image/" + mime + ";base64," + base64.b64encode(data).decode()
                    self.assertEqual(parts[1]["image_url"]["url"], expected)

    def test_invalid_or_large_image_never_sent(self):
        for data in (b"not an image", b"\xff\xd8\xff" + b"x" * 1048576):
            img = self.folder / "bad.jpg"
            img.write_bytes(data)
            for client in CLIENTS:
                with self.subTest(client=client):
                    _, calls = self.call(client, "vision", str(img), fail=True)
                    self.assertEqual(calls, [])

    def test_redirect_and_error_bodies_suppressed(self):
        for client in CLIENTS:
            for status in (307, 401, 429):
                with self.subTest(client=client, status=status):
                    _, calls = self.call(client, "chat", reply="offline-test-only",
                                         status=status, fail=True)
                    self.assertEqual(len(calls), 1)

    def test_reject_before_request(self):
        for client in CLIENTS:
            for settings in ({"AIVAULT_BASE_URL": GLOBAL + "/"},
                             {"AIVAULT_BASE_URL": "https://api.aivessio.com.invalid/v1"},
                             {"AIVAULT_BASE_URL": "http://api.aivessio.com/v1"},
                             {"AIVAULT_API_KEY": ""}, {"AIVAULT_API_KEY": "abc\r\nInjected: 1"},
                             {"AIVAULT_MODEL": 'x"y'}, {"AIVAULT_MODEL_2": "test-a"},
                             {"AIVAULT_MODEL_2": ""}):
                with self.subTest(client=client, case=settings):
                    _, calls = self.call(client, "compare", fail=True, **settings)
                    self.assertEqual(calls, [])
