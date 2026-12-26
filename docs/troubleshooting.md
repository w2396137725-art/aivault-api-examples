# Diagnose an AIVault request

Start with the [repository setup](../README.md). From the repository root, run `python3 client.py models` or `node client.mjs models`. This checks discovery for the current key without requesting a model completion. A listed ID alone cannot verify tool support, available capacity or a successful billable request.

## Check the endpoint first

| Client | Global | Russia | Path appended by client |
| --- | --- | --- | --- |
| Repository examples and Cline | `https://api.aivessio.com/v1` | `https://ru-api.aivessio.com/v1` | `/models` for repository discovery or `/chat/completions` for chat |
| Claude Code | `https://api.aivessio.com` | `https://ru-api.aivessio.com` | `/v1/messages` |

The examples accept exactly the two `/v1` base URLs. Omit trailing slashes, query strings and endpoint suffixes. Keep TLS verification enabled. Stop on a redirect and check the configured address before sending credentials again.

The Python client honors HTTPS_PROXY pointing to an HTTP CONNECT proxy without embedded credentials and honors NO_PROXY. Node and cURL use the proxy settings supported by their runtimes. Never disable certificate verification to work around a failed connection.

## Match the symptom to a check

| Symptom | What to check |
| --- | --- |
| Unsupported base URL or invalid key | Check the environment in the same shell. The examples do not load `.env` automatically. Never print the key. |
| HTTP 400 | Review the payload and supported options. For the tested Claude Code profile, disable experimental betas, extended thinking and prompt caching. For vision, choose an image-capable model. |
| HTTP 401 or 403 | Check key status, model access and the intended region. If the response came from an access-control page, record its request ID for support. |
| HTTP 404 or `model_not_found` | Confirm the exact URL and model ID returned for this key. Avoid copying a provider-specific model name from another catalog. |
| HTTP 429 | Check the key’s limits and any documented retry delay. Pause further requests until the limit clears. |
| HTTP 503 or `model_unavailable` | Capacity may be temporarily unavailable. Check any service-reported reset time. Verify the first request’s outcome before trying another model. |
| Interrupted stream or timeout | Save the timestamp and any request ID. Check the usage log before deciding whether to retry. Partial output may already have been generated. |
| Vision fails before sending | Use a local PNG or JPEG up to 1 MiB. The examples inspect file signatures. A valid image and model support are still required. |
| Cline shows zero cost | Look up requests by key in AIVault. One task can generate several billable calls, and the client may lack a local price for custom providers. |

## Inspect a stream safely

Python and Node.js decode UTF-8 across network chunks and parse SSE events separated by blank lines. Role-only and usage-only events may contain no text. A missing `[DONE]` causes an incomplete-stream error. The shell example prints raw SSE, so check the terminal event yourself. A transport-level success does not confirm that the model finished.

The examples suppress HTTP error bodies. If you need help, send only the time with time zone, client version, region, model ID, endpoint path, HTTP status and a request ID if available. Redact authorization headers, private prompts, images and account details. Avoid verbose HTTP traces and shell tracing when credentials are present.

## Check the examples offline

```sh
python3 -B -m unittest discover -s tests -v
```

The suite uses fake credentials and local transport substitutes for Python, Node.js and Bash. It exercises request construction, fragmented SSE, input validation and error handling. Live service availability and real billing require separate checks.

[AIVault API documentation](https://hub.aivessio.com/#/apikey-lookup?tab=apiDocs) · [FAQ](https://hub.aivessio.com/faq) · [Support](https://hub.aivessio.com/contact)
