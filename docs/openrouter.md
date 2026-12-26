# Move one OpenRouter text request to AIVault

Start with a small Chat Completions request and keep the original integration available for comparison. Choose a prompt that contains no customer data. A successful migration should preserve the response fields your application uses, handle errors safely and meet your cost target.

## Map the connection settings

| Setting | OpenRouter | AIVault |
| --- | --- | --- |
| SDK base URL | `https://openrouter.ai/api/v1` | `https://api.aivessio.com/v1` or `https://ru-api.aivessio.com/v1` |
| Credential | A key issued by OpenRouter | A dedicated AIVault key from `AIVAULT_API_KEY` |
| Model ID | Exact entry in the OpenRouter catalog | Exact ID returned by AIVault for the selected key |
| Provider selection | OpenRouter routing and fallback options | Start with standard fields and verify supported options in the [AIVault API docs](https://hub.aivessio.com/#/apikey-lookup?tab=apiDocs) |

Keep each key bound to its own service. Use separate environments if you run both clients. The examples in this repository restrict outbound requests to the two AIVault addresses above. They never send a request to OpenRouter.

## Run a controlled check

1. Preserve your existing OpenRouter request and its redacted response. Record the version, input, output cap, usage and actual charge. Remove provider-specific routing, fallback and optional extension fields from the first AIVault request.
2. Follow the [environment setup](../README.md). Use `python3 client.py models` to list IDs for your AIVault key. Check the selected version and capability in [public pricing](https://hub.aivessio.com/pricing). A similar name alone cannot establish equivalence.
3. Set `AIVAULT_MODEL` to the exact ID. Run one of the commands below. Each invokes the model and may incur a charge.

| Client | Command | Output |
| --- | --- | --- |
| Python | `python3 client.py chat` | Assistant text |
| Node.js | `node client.mjs chat` | Assistant text |
| cURL | `bash curl.sh chat` | Raw response JSON, useful for inspecting usage |

All three examples ask “Explain HTTP 429 in one sentence.” with `max_tokens` set to 256. For a like-for-like comparison, use the same request in your own OpenRouter client. Inspect `choices[0].message.content`, the finish reason and any usage fields. Wording can vary. Verify the output contract before enabling streaming, tools or images.

4. Reintroduce one optional field at a time. Confirm its documented behavior and check the AIVault request log. Keep an unmodified copy of the original settings so you can switch back if a required feature fails.

## Compare the bill

When both services publish equivalent flat token rates, split usage into separately priced categories. For example, if reported input includes cache hits, subtract those hits before pricing uncached input. Multiply each count by its applicable USD rate per million tokens, sum the products and divide by one million. Include cache writes only when separately billed.

Check for tiers, time windows, provider selection, credit fees and taxes before comparing totals. If you cannot verify matching versions and rate definitions, report the observed costs separately and leave the savings percentage unspecified.

See [AIVault’s migration notes](https://hub.aivessio.com/compare/openrouter), [OpenRouter provider selection](https://openrouter.ai/docs/guides/routing/provider-selection) and [OpenRouter pricing](https://openrouter.ai/pricing). This guide describes a migration check. It makes no claim of feature parity or a verified cross-platform benchmark.
