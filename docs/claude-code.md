# Claude Code with AIVault

Claude Code sends Anthropic Messages requests. Give it the API **origin**. The client appends `/v1/messages`. The Chat Completions clients in this repository use a different base URL.

| Region | Claude Code origin | Final request path |
| --- | --- | --- |
| Global | `https://api.aivessio.com` | `/v1/messages` |
| Russia | `https://ru-api.aivessio.com` | `/v1/messages` |

## Check the model and the client

Use an existing Claude Code installation and a dedicated, spending-limited AIVault key. Follow the [environment setup](../README.md) and run these checks from the repository root.

```sh
claude --version
python3 client.py models
```

Set `AIVAULT_MODEL` to an exact Claude ID available to your key. The model list confirms discovery. Check [AIVault’s coding client documentation](https://hub.aivessio.com/#/apikey-lookup?tab=apiDocs&chapter=coding) for protocol support before sending a request.

## Send a small text request

Run this in an empty scratch directory in Bash or zsh. The subshell limits the settings to this invocation. It takes the key from the environment, selects the origin from the two supported addresses and disables optional features outside the tested profile. This is a billable example.

```sh
(
  : "${AIVAULT_API_KEY:?Set AIVAULT_API_KEY}"
  : "${AIVAULT_MODEL:?Set AIVAULT_MODEL}"
  case "${AIVAULT_BASE_URL-https://api.aivessio.com/v1}" in
    https://api.aivessio.com/v1)    export ANTHROPIC_BASE_URL=https://api.aivessio.com ;;
    https://ru-api.aivessio.com/v1) export ANTHROPIC_BASE_URL=https://ru-api.aivessio.com ;;
    *) echo "Unsupported AIVAULT_BASE_URL" >&2; exit 1 ;;
  esac
  unset ANTHROPIC_AUTH_TOKEN CLAUDE_CODE_OAUTH_TOKEN
  export ANTHROPIC_API_KEY="$AIVAULT_API_KEY"
  export ANTHROPIC_MODEL="$AIVAULT_MODEL"
  export ANTHROPIC_SMALL_FAST_MODEL="$ANTHROPIC_MODEL"
  export CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1
  export CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS=1
  export MAX_THINKING_TOKENS=0 DISABLE_PROMPT_CACHING=1
  export CLAUDE_CODE_MAX_OUTPUT_TOKENS=1024
  claude --bare -p --model "$ANTHROPIC_MODEL" --tools '' \
    --setting-sources '' --strict-mcp-config --mcp-config '{"mcpServers":{}}' \
    --max-turns 1 -- 'What is the total in cents for two items at 125 and one at 50?'
)
```

Expect **300 cents**. This reduced example disables tools. For a separate file-editing exercise, start with a disposable `price.py` containing a stub for `total_cents(items)`. Ask the agent to implement the function and propose tests for an empty cart and the example above. Review every file change and any proposed command before approving it. Never put secrets in the working directory or the prompt.

## What was tested

The [AIVault test report in Russian](https://ru.aivessio.com/guides/claude-code) records a **22 December 2026** run on macOS with Claude Code **2.1.355**, `claude-haiku-4-5` and the Russian origin. Streaming, session continuation, local reads and edits, and text tool results worked in the Python exercise. The agent had no shell access. The file exercise and follow-up used four requests, 5,539 input tokens and 534 output tokens, costing **USD 0.0057463** at the time.

The historical bill covers that specific exercise. The short prompt above is a separate example. Independent token counting, server-side tools, images in tool results and context compaction controls were outside the test. Consult [current rates](https://hub.aivessio.com/pricing) and review your AIVault usage log for actual charges.
