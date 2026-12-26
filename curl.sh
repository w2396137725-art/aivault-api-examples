#!/usr/bin/env bash
# Bash 3.2+, curl 7.55+ and standard Unix tools. Raw JSON / SSE on stdout.
set +x
set -euo pipefail
export LC_ALL=C

die() { printf '%s\n' "$1" >&2; exit 1; }
usage='Usage: bash curl.sh models|chat|stream|compare|vision [image]'
mode=${1-}
case "$mode" in
  models|chat|stream|compare) [[ $# == 1 ]] || die "$usage" ;;
  vision) [[ $# == 2 ]] || die "$usage" ;;
  *) die "$usage" ;;
esac

base=${AIVAULT_BASE_URL-https://api.aivessio.com/v1}
case "$base" in
  https://api.aivessio.com/v1|https://ru-api.aivessio.com/v1) ;;
  *) die 'Unsupported AIVAULT_BASE_URL.' ;;
esac

key=${AIVAULT_API_KEY-}
unset AIVAULT_API_KEY
[[ $key =~ ^[[:graph:]]+$ ]] || die 'Set a valid AIVAULT_API_KEY.'

# Strip HTTP headers. Never print error bodies or follow redirects.
only_success() {
  local proto status rest line
  IFS=' ' read -r proto status rest || return 1
  status=${status%$'\r'}
  [[ $proto == HTTP/* && $status == [0-9][0-9][0-9] ]] || return 1
  [[ $status == 2?? ]] || die "HTTP $status. Response body omitted."
  while IFS= read -r line; do
    if [[ -z $line || $line == $'\r' ]]; then
      cat
      return
    fi
  done
  return 1
}

request() {
  local path=$1
  shift
  # -q ignores local .curlrc. Pass auth through a pipe, never a command argument.
  if ! curl -q --silent --include --no-buffer --suppress-connect-headers \
    --proto '=https' --connect-timeout 10 --max-time 45 --max-redirs 0 \
    --header @/dev/fd/3 --header 'Expect:' "$@" "$base/$path" \
    3< <(printf 'Authorization: Bearer %s\n' "$key") | only_success; then
    die 'Request failed. Details omitted.'
  fi
}

if [[ $mode == models ]]; then
  request models
  exit
fi

model=${AIVAULT_MODEL-}
second=${AIVAULT_MODEL_2-}
# Restrict interpolated values to plain model IDs. Keep prompts fixed JSON.
valid_id() { [[ $1 =~ ^[A-Za-z0-9_./:@+-]+$ ]]; }
valid_id "$model" || die 'Set a valid AIVAULT_MODEL.'
if [[ $mode == compare ]]; then
  valid_id "$second" || die 'Set a valid AIVAULT_MODEL_2.'
  [[ $model != "$second" ]] || die 'Use two different model IDs.'
fi

content='"Explain HTTP 429 in one sentence."'
stream=false
if [[ $mode == stream ]]; then stream=true; fi
if [[ $mode == vision ]]; then
  [[ -f $2 && -r $2 ]] || die 'Choose a readable local PNG or JPEG.'
  (( $(wc -c < "$2") <= 1048576 )) || die 'Image exceeds 1 MiB.'
  header=$(od -An -tx1 -N8 < "$2" | tr -d ' \r\n')
  case "$header" in
    89504e470d0a1a0a) mime=image/png ;;
    ffd8ff*) mime=image/jpeg ;;
    *) die 'Expected PNG or JPEG bytes.' ;;
  esac
  encoded=$(base64 < "$2" | tr -d '\r\n')
  content=$(printf '[{"type":"text","text":"Describe this image in one sentence."},{"type":"image_url","image_url":{"url":"data:%s;base64,%s"}}]' "$mime" "$encoded")
fi

chat() {
  printf '{"model":"%s","messages":[{"role":"user","content":%s}],"max_tokens":256,"stream":%s}' \
    "$1" "$content" "$stream" |
    request chat/completions --header 'Content-Type: application/json' --data-binary @-
}

if [[ $mode == compare ]]; then
  printf '[%s]\n' "$model" >&2
  chat "$model"
  printf '\n'
  printf '[%s]\n' "$second" >&2
  chat "$second"
else
  chat "$model"
fi
