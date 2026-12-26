# Switch models in Cline CLI with AIVault

Use **OpenAI Compatible** for both DeepSeek and Claude in Cline. Keep the same endpoint and select one model ID per session. The client appends `/chat/completions`.

| Profile field | Value |
| --- | --- |
| Provider | `openai-compatible` |
| Global base URL | `https://api.aivessio.com/v1` |
| Russian base URL | `https://ru-api.aivessio.com/v1` |
| First model | Exact DeepSeek ID available to your key |
| Second model | Exact Claude ID available to the same key |

## Check access

Start with an existing Cline CLI profile configured for the chosen AIVault endpoint. Use a dedicated key with a spending limit. From the repository root, follow the [environment setup](../README.md) and check the available IDs.

```sh
cline --version
python3 client.py models
```

The repository client reads `AIVAULT_API_KEY`. Cline uses its own provider profile. The published run used the interactive `cline auth openai-compatible` flow. If the profile is missing, consult [AIVault’s Cline setup guide](https://ru.aivessio.com/guides/cline-deepseek-claude) before proceeding. Avoid key arguments, project files, prompts and transcripts containing credentials.

## Pass a small task between two models

Set `AIVAULT_MODEL` and `AIVAULT_MODEL_2` to the two exact IDs. Use an empty scratch directory with no personal files or secrets. Each task can make multiple billable calls.

Create a disposable `slug.js` with this single line.

```js
module.exports = function slug(value) { return value; }
```

Start the first session.

```sh
cline --tui --provider openai-compatible --model "${AIVAULT_MODEL:?Choose the first ID}"
```

> Read slug.js. Trim whitespace, lowercase the text and replace each run of whitespace with one hyphen. Write test.js for "  Two   Words  " and a whitespace-only string. Show the changes and wait before running commands.

Check the expected results, `two-words` and an empty string. Exit the session. Keep both files and launch the second model in the same directory.

```sh
cline --tui --provider openai-compatible --model "${AIVAULT_MODEL_2:?Choose the second ID}"
```

> Read slug.js and test.js. Remove periods before normalizing whitespace. Add edge.js to check that "  Red.  CAR. " becomes "red-car". Preserve the earlier tests and wait before running commands.

Review all three files. Once you understand the changes, run `node test.js && node edge.js`. The files carry the first task’s results to the second model. This workflow requires no shared conversation history.

## Historical scope and cost

The [published test](https://ru.aivessio.com/guides/cline-deepseek-claude) used **Cline CLI 3.0.77** on macOS through the Russian endpoint on **22 December 2026**. It covered local file reads, edits, command execution and the two tasks above. Editor extensions were outside its scope.

| Task and model | Calls | Input | Cached input within total | Output | USD charged |
| --- | ---: | ---: | ---: | ---: | ---: |
| Whitespace · `deepseek-v4.1-flash-1214` | 4 | 13,586 | 9,728 | 474 | 0.0005353704 |
| Periods · `claude-haiku-4-5` | 4 | 15,419 | 0 | 416 | 0.0122493 |

These eight calls cost **USD 0.0127846704**. The tasks had different input sizes and cache behavior, so the amounts cannot establish a model price ratio. Cline may display zero for a custom provider. Check AIVault’s usage log by key and consult [current pricing](https://hub.aivessio.com/pricing).
