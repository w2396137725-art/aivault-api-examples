"""Python 3.9+ · python3 client.py models|chat|stream|compare|vision [image]"""

import base64
import http.client
import json
import os
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import getproxies_environment, proxy_bypass_environment

GLOBAL = "https://api.aivessio.com/v1"
RUSSIA = "https://ru-api.aivessio.com/v1"
LIMIT = 1024 * 1024
PROMPT = "Explain HTTP 429 in one sentence."


class ExampleError(Exception):
    """Only messages safe to show on the terminal."""


def image_content(path):
    if not path.is_file() or path.stat().st_size > LIMIT:
        raise ExampleError("Choose a local PNG or JPEG up to 1 MiB.")
    with path.open("rb") as image:
        data = image.read(LIMIT + 1)
    if len(data) > LIMIT:
        raise ExampleError("Image exceeds 1 MiB.")
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        mime = "image/png"
    elif data.startswith(b"\xff\xd8\xff"):
        mime = "image/jpeg"
    else:
        raise ExampleError("Expected PNG or JPEG bytes.")
    url = f"data:{mime};base64," + base64.b64encode(data).decode("ascii")
    return [
        {"type": "text", "text": "Describe this image in one sentence."},
        {"type": "image_url", "image_url": {"url": url}},
    ]


def stream_text(response):
    # HTTPResponse.readline buffers fragmented UTF-8 bytes up to a whole line.
    fields = []
    for wire in response:
        line = wire.decode("utf-8").rstrip("\r\n")
        if line.startswith("data:"):
            fields.append(line[5:].lstrip(" "))
        elif not line and fields:
            payload = "\n".join(fields)
            fields.clear()
            if payload.strip() == "[DONE]":
                return
            event = json.loads(payload)
            if "error" in event:
                raise ExampleError("Stream reported an error.")
            if event.get("choices"):
                delta = event["choices"][0].get("delta", {})
                if isinstance(delta.get("content"), str):
                    yield delta["content"]
    raise ExampleError("Incomplete stream. Missing [DONE].")


def request(base, key, model=None, content=None, stream=False):
    # End-to-end TLS, including through an optional HTTP CONNECT proxy.
    # http.client never follows redirects.
    if base not in (GLOBAL, RUSSIA):
        raise ExampleError("Unsupported AIVAULT_BASE_URL.")
    target = urlsplit(base)
    proxies = getproxies_environment()
    if proxies.get("https") and not proxy_bypass_environment(target.hostname, proxies):
        proxy = urlsplit(proxies["https"])
        if (proxy.scheme != "http" or not proxy.hostname or proxy.username is not None
                or proxy.path not in ("", "/") or proxy.query or proxy.fragment):
            raise ExampleError("Use an HTTP CONNECT proxy without embedded credentials.")
        conn = http.client.HTTPSConnection(proxy.hostname, proxy.port or 80, timeout=45)
        conn.set_tunnel(target.hostname, 443)
    else:
        conn = http.client.HTTPSConnection(target.hostname, timeout=45)
    headers = {"Authorization": "Bearer " + key}
    try:
        if model is None:
            conn.request("GET", target.path + "/models", headers=headers)
        else:
            payload = {"model": model, "messages": [{"role": "user", "content": content}],
                       "max_tokens": 256, "stream": stream}
            headers["Content-Type"] = "application/json"
            conn.request("POST", target.path + "/chat/completions", json.dumps(payload), headers)
        with conn.getresponse() as response:
            if not 200 <= response.status < 300:
                raise ExampleError(f"HTTP {response.status}. Response body omitted.")
            if stream:
                for text in stream_text(response):
                    print(text, end="", flush=True)
                print()
            else:
                result = json.load(response)
                if model is None:
                    for item in result["data"]:
                        print(item["id"])
                else:
                    text = result["choices"][0]["message"]["content"]
                    if not isinstance(text, str):
                        raise ExampleError("Expected a text response.")
                    print(text)
    finally:
        conn.close()


def main(args):
    mode = args[0] if args else None
    if not ((mode in ("models", "chat", "stream", "compare") and len(args) == 1)
            or (mode == "vision" and len(args) == 2)):
        raise ExampleError(__doc__)
    base = os.getenv("AIVAULT_BASE_URL", GLOBAL)
    if base not in (GLOBAL, RUSSIA):
        raise ExampleError("Unsupported AIVAULT_BASE_URL.")
    key = os.getenv("AIVAULT_API_KEY", "")
    if not re.fullmatch(r"[!-~]+", key):
        raise ExampleError("Set a valid AIVAULT_API_KEY.")
    if mode == "models":
        return request(base, key)

    models = [os.getenv("AIVAULT_MODEL", "")]
    if mode == "compare":
        models.append(os.getenv("AIVAULT_MODEL_2", ""))
    if any(not re.fullmatch(r"[A-Za-z0-9_./:@+-]+", m) for m in models):
        raise ExampleError("Set AIVAULT_MODEL and, for compare, AIVAULT_MODEL_2.")
    if len(models) != len(set(models)):
        raise ExampleError("Use two different model IDs.")
    content = image_content(Path(args[1])) if mode == "vision" else PROMPT
    for model in models:
        if mode == "compare":
            print(f"[{model}]")
        request(base, key, model, content, stream=mode == "stream")


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except ExampleError as exc:
        sys.exit(str(exc))
    except Exception:
        sys.exit("Request, image read, or response decoding failed. Details omitted.")
