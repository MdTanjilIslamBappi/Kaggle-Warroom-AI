#!/usr/bin/env bash
# -----------------------------------------------------------------------------
# opencode_glm.sh — resolve, verify and launch GLM-5.3-Flash (NVIDIA API) in
# OpenCode WITHOUT editing the project's default model (Nemotron 3 Ultra,
# enforced by tests/test_agents.py).
#
# Usage:
#   scripts/opencode_glm.sh resolve              # print the exact GLM Flash model id
#   scripts/opencode_glm.sh verify               # chat + tool-calling smoke test
#   scripts/opencode_glm.sh run <agent> "<prompt>"   # one-shot OpenCode run
#   scripts/opencode_glm.sh tui [agent]          # interactive OpenCode session
#
# Environment:
#   NVIDIA_API_KEY   (required)  free-tier key, from .env — never hard-code
#   GLM_MODEL_ID     (optional)  pin the id, e.g. "<publisher>/glm-5.3-flash";
#                                skips auto-resolution
#   NVIDIA_BASE_URL  (optional)  default https://integrate.api.nvidia.com/v1
#
# Policy (AGENTS.md §10): free tier only. On HTTP 402/403 "credits"/"quota"
# this script stops; it never falls back to a paid endpoint.
# -----------------------------------------------------------------------------
set -euo pipefail

BASE_URL="${NVIDIA_BASE_URL:-https://integrate.api.nvidia.com/v1}"
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

die() { echo "ERROR: $*" >&2; exit 1; }

load_env() {
  # Load .env if present (gitignored) without echoing secrets.
  if [[ -z "${NVIDIA_API_KEY:-}" && -f "$REPO_ROOT/.env" ]]; then
    set -a; # shellcheck disable=SC1091
    source "$REPO_ROOT/.env"; set +a
  fi
  [[ -n "${NVIDIA_API_KEY:-}" ]] || die "NVIDIA_API_KEY not set (add it to .env)."
}

resolve_model() {
  if [[ -n "${GLM_MODEL_ID:-}" ]]; then echo "$GLM_MODEL_ID"; return; fi
  local body
  body="$(curl -sS --fail-with-body -H "Authorization: Bearer $NVIDIA_API_KEY" \
          "$BASE_URL/models")" || die "could not list models at $BASE_URL/models"
  # Match ids containing both 'glm' and 'flash' (case-insensitive); never guess.
  local ids
  ids="$(python3 -c '
import json, sys
data = json.load(sys.stdin).get("data", [])
hits = sorted(m["id"] for m in data
              if "glm" in m["id"].lower() and "flash" in m["id"].lower())
print("\n".join(hits))' <<<"$body")"
  local n; n="$(grep -c . <<<"$ids" || true)"
  if [[ "$n" -eq 0 ]]; then
    die "no GLM *flash* model in the NVIDIA catalogue for this key. GLM ids present:
$(python3 -c 'import json,sys;print("\n".join(m["id"] for m in json.load(sys.stdin).get("data",[]) if "glm" in m["id"].lower()) or "  (none)")' <<<"$body")
Set GLM_MODEL_ID explicitly or use the Nemotron default."
  elif [[ "$n" -gt 1 ]]; then
    die "several candidates; pin one with GLM_MODEL_ID:
$ids"
  fi
  echo "$ids"
}

verify() {
  local model="$1"
  echo "Model id: $model"
  # 1) plain chat + 2) tool call — OpenCode agents are useless without tools.
  local payload
  payload="$(python3 - "$model" <<'PY'
import json, sys
print(json.dumps({
  "model": sys.argv[1],
  "max_tokens": 256,
  "temperature": 0,
  "messages": [{"role": "user",
                "content": "Call the add tool with a=2 and b=3. Do not answer in text."}],
  "tools": [{"type": "function", "function": {
      "name": "add", "description": "Add two integers",
      "parameters": {"type": "object",
                     "properties": {"a": {"type": "integer"}, "b": {"type": "integer"}},
                     "required": ["a", "b"]}}}],
  "tool_choice": "auto"}))
PY
)"
  local resp code
  resp="$(curl -sS -w '\n%{http_code}' -H "Authorization: Bearer $NVIDIA_API_KEY" \
          -H 'Content-Type: application/json' -d "$payload" "$BASE_URL/chat/completions")"
  code="$(tail -n1 <<<"$resp")"; resp="$(sed '$d' <<<"$resp")"
  case "$code" in
    200) ;;
    402|403) die "HTTP $code — free tier/credits issue. STOP per AGENTS.md §10 (log in RESOURCE_REPORT.md).";;
    429) die "HTTP 429 — rate limited. Back off (≥60 s) and retry; keep ≤2 parallel agents.";;
    *) die "HTTP $code: $resp";;
  esac
  python3 -c '
import json, sys
r = json.load(sys.stdin)
msg = r["choices"][0]["message"]
calls = msg.get("tool_calls") or []
if not calls:
    sys.exit("FAIL: model returned no tool_call -> unsuitable for OpenCode agent work")
args = json.loads(calls[0]["function"]["arguments"])
assert calls[0]["function"]["name"] == "add" and args == {"a": 2, "b": 3}, args
print("PASS: chat + tool-calling OK;", "usage:", r.get("usage"))' <<<"$resp"
}

main() {
  local cmd="${1:-}"; shift || true
  load_env
  command -v python3 >/dev/null || die "python3 required"
  case "$cmd" in
    resolve) resolve_model ;;
    verify)  verify "$(resolve_model)" ;;
    run)
      local agent="${1:?agent name required}" prompt="${2:?prompt required}"
      command -v opencode >/dev/null || die "opencode CLI not installed"
      local model; model="$(resolve_model)"
      # OpenCode model string = <providerID>/<NVIDIA model id>, same pattern
      # as the documented fallback in .opencode/opencode.jsonc.
      exec opencode run -m "nvidia/$model" --agent "$agent" "$prompt" ;;
    tui)
      command -v opencode >/dev/null || die "opencode CLI not installed"
      local model; model="$(resolve_model)"
      local agent="${1:-competition-commander}"
      exec opencode -m "nvidia/$model" --agent "$agent" ;;
    *) sed -n '2,22p' "$0"; exit 2 ;;
  esac
}
main "$@"
