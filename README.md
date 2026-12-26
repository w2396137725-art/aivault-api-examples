# AIVault API examples

English · [Русский](README.ru.md) · [简体中文](README.zh-CN.md)

Run the same request with Python, Node.js, or cURL. Start by listing models available to your key, switch models without changing the client, then try streaming or send a local image. Each client uses the OpenAI-compatible Chat Completions endpoint.

| Portal | API base URL | Public prices |
| --- | --- | --- |
| [Global](https://hub.aivessio.com) | `https://api.aivessio.com/v1` | [USD pricing](https://hub.aivessio.com/pricing) |
| [Russia](https://ru.aivessio.com) | `https://ru-api.aivessio.com/v1` | [Цены](https://ru.aivessio.com/pricing) |

## First request

Use a terminal with Bash or zsh. Choose Python 3.9+, Node.js 18+, or Bash 3.2+ with curl 7.55+ and standard Unix utilities. No third-party packages are required. Use a supported runtime with current security updates.

1. Create a dedicated key with a small spending limit in the portal. Inject it as `AIVAULT_API_KEY` through your secret manager, or enter it locally in a private terminal with tracing disabled. The scripts read the environment directly. [.env.example](.env.example) documents the variables.
2. Run the following from the project root. To use the Russian endpoint, change just the base URL. Skip the first three lines if your key is already set.

```sh
set +x
read -r -s AIVAULT_API_KEY
export AIVAULT_API_KEY
export AIVAULT_BASE_URL=https://api.aivessio.com/v1
python3 client.py models
```

3. Pick a text model from that authenticated `GET /v1/models` result. Check capabilities and prices in the public catalog. This example ID was listed on December 26, 2026. Replace it if it isn't available to your key.

```sh
export AIVAULT_MODEL=deepseek-v4.1-flash-1214
python3 client.py chat
```

The prompt asks for a one-sentence explanation of HTTP 429. The client sends `POST /v1/chat/completions` with an output cap of 256 tokens. Inference is billed by usage. Your final cost can include input, output, and cache charges. Check the usage record in the portal. Choose **one** column per operation to avoid duplicate charges.

## Recipes

| Operation | Python | Node.js | cURL |
| --- | --- | --- | --- |
| Discover IDs | `python3 client.py models` | `node client.mjs models` | `bash curl.sh models` |
| Chat | `python3 client.py chat` | `node client.mjs chat` | `bash curl.sh chat` |
| Stream SSE | `python3 client.py stream` | `node client.mjs stream` | `bash curl.sh stream` |
| Two models | `python3 client.py compare` | `node client.mjs compare` | `bash curl.sh compare` |
| One image | `python3 client.py vision chart.png` | `node client.mjs vision chart.png` | `bash curl.sh vision chart.png` |

- **Compare** uses the same prompt twice, sequentially. Set a second, distinct text model with `export AIVAULT_MODEL_2=qwen4-max` after checking the catalog. Each completed request has its own usage. A failure on the second request leaves the first one intact.
- **Stream** prints incremental text in Python and Node. Both clients buffer fragmented UTF-8, parse SSE records across read boundaries and require a final `[DONE]`. The shell script exposes the raw JSON or SSE payload. Check the last event yourself when using cURL.
- **Vision** requires a model with image input and text output. The script reads a PNG or JPEG up to 1 MiB and sends its bytes as a data URL. Only use an image you have permission to share. The size cap is local to these examples.

## Adapters and troubleshooting

- [Claude Code](docs/claude-code.md) uses the origin without `/v1`. See the tested compatibility settings.
- [Cline](docs/cline.md) uses the OpenAI-compatible URL with `/v1`.
- [Moving from OpenRouter](docs/openrouter.md) covers model IDs, key replacement and provider-specific options.
- [Error guide](docs/troubleshooting.md) covers authentication, unsupported models and interrupted streams.

## Test without an account

Run `python3 -B -m unittest discover -s tests -v` with all three runtimes present. The suite substitutes local fixtures for the network. No live key is needed. Tests cover request bodies, multimodal payloads, fragmented events, error handling and rejected destinations. A successful test run does not certify live model availability.

Keep the key on the server. Do not paste it into code, logs, screenshots or issues. When finished, run `unset AIVAULT_API_KEY AIVAULT_MODEL AIVAULT_MODEL_2 AIVAULT_BASE_URL` and revoke disposable keys in the portal.

## License

[MIT](LICENSE) applies to the client examples, tests and documentation in this repository only. The hosted service, other repositories, model weights, logos and trademarks are outside its scope. Service usage is subject to the [AIVault terms](https://hub.aivessio.com/terms).
