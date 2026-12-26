"""Offline transports. No server, DNS, external key, or network connection."""
import http.client
import io
import json
import os
import runpy
import socket
import sys
from pathlib import Path

env = os.environ


def offline(*args, **kwargs):
    raise AssertionError("Sockets disabled in offline tests")


def record(url, auth, body):
    assert auth == "Bearer offline-test-only"
    data = {"url": url, "body": json.loads(body) if body else None}
    with open(env["TRACE"], "a", encoding="utf-8") as f:
        print(json.dumps(data), file=f)


def response(chunked=False):
    status = env["STATUS"]
    body = env["REPLY"].encode("utf-8")
    headers = f"HTTP/1.1 {status} Test\r\n"
    if status.startswith("3"):
        headers += "Location: https://invalid.example/\r\n"
    if chunked:
        # One byte per HTTP chunk, including partial UTF-8 and CRLF sequences.
        headers += "Transfer-Encoding: chunked\r\n"
        body = b"".join(b"1\r\n" + bytes([b]) + b"\r\n" for b in body) + b"0\r\n\r\n"
    return (headers + "\r\n").encode("ascii") + body


class Connection:
    def __init__(self, host, timeout):
        assert timeout > 0
        self.host = host

    def request(self, method, path, body=None, headers=None):
        assert method == ("POST" if body else "GET")
        record("https://" + self.host + path, headers["Authorization"], body)

    def makefile(self, *_):
        return io.BufferedReader(io.BytesIO(response(chunked=True)))

    def getresponse(self):
        res = http.client.HTTPResponse(self)
        res.begin()
        return res

    def close(self):
        pass


def mock_curl(args):
    assert args[0] == "-q" and "--location" not in args and "-L" not in args
    assert "--max-time" in args and "--include" in args and "--no-buffer" in args
    assert "offline-test-only" not in " ".join(args)
    assert "AIVAULT_API_KEY" not in env
    assert "@/dev/fd/3" in args
    with os.fdopen(3) as f:
        header = f.read().strip()
    assert header.startswith("Authorization: ")
    body = sys.stdin.read() if "--data-binary" in args else None
    record(args[-1], header.split(": ", 1)[1], body)
    sys.stdout.buffer.write(response())


if __name__ == "__main__":
    socket.socket.connect = socket.socket.connect_ex = socket.getaddrinfo = offline
    if sys.argv[1] == "curl":
        mock_curl(sys.argv[2:])
    else:
        http.client.HTTPSConnection = Connection
        sys.argv = sys.argv[1:]
        runpy.run_path(str(Path(sys.argv[0])), run_name="__main__")
