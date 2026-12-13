#!/bin/bash
# hermes_backup.sh — Run from ~/hermes
# Compares current state to last backup, generates growth.log, commits and pushes

set -e

cd ~/hermes

LAST_SNAPSHOT="growth.log.last"
LOG="growth.log"

# Current file set = tracked + untracked-but-not-ignored (what `git add -A` would capture)
SNAPSHOT=$(mktemp)
git -c core.quotepath=false ls-files --cached --others --exclude-standard | sort > "$SNAPSHOT"

# --- Secret screen -----------------------------------------------------------
# Mandatory gate: a real credential must never reach a commit in this PUBLIC
# repo (remote git@github.com:cheecai/hermes.git). Scans exactly the file set
# git would stage (tracked + untracked-but-not-ignored), skipping binary files
# and files >= 5 MB. Runs BEFORE growth.log is written: on a hit we exit 1 and
# leave the tree untouched, so the caller cannot commit the secret.
SECRET_MAX_BYTES=$((5 * 1024 * 1024))
SECRET_SCAN=$(mktemp)
SECRET_HITS=$(mktemp)

# High-confidence credential shapes only, so the deliberate placeholders in the
# tree (ghp_xxxxxxxxxxxxxxxxxxxx, sk-xxxxxxxxxxxxxxxxxxxx, <REDACTED-...>) do
# not trip the screen.
SECRET_RULES='telegram_bot_token|[0-9]{8,10}:[A-Za-z0-9_-]{35}
github_classic_pat|ghp_[A-Za-z0-9]{36}
github_oauth_token|gho_[A-Za-z0-9]{36}
github_fine_grained_pat|github_pat_[A-Za-z0-9_]{22,}
generic_api_key|sk-[A-Za-z0-9_-]{32,}
aws_access_key_id|AKIA[0-9A-Z]{16}
slack_token|xox[baprs]-[A-Za-z0-9-]{10,}
pem_private_key|-----BEGIN [A-Z ]*PRIVATE KEY-----
proxy_vless_uri|vless://[A-Za-z0-9][A-Za-z0-9-]{7,}@
proxy_vmess_uri|vmess://[A-Za-z0-9+/=]{30,}
proxy_trojan_uri|trojan://[A-Za-z0-9][A-Za-z0-9-]{7,}@
proxy_hysteria2_uri|hysteria2://[A-Za-z0-9][A-Za-z0-9-]{7,}@
proxy_hy2_uri|hy2://[A-Za-z0-9][A-Za-z0-9-]{7,}@
proxy_tuic_uri|tuic://[A-Za-z0-9][A-Za-z0-9-]{7,}@
proxy_shadowsocks_uri|ss://[A-Za-z0-9+/=]{20,}@'

# One combined ERE for the fast pass; the rules above stay the source of truth.
SECRET_COMBINED=""
while IFS='|' read -r _rname _rre; do
    if [ -z "$SECRET_COMBINED" ]; then
        SECRET_COMBINED="$_rre"
    else
        SECRET_COMBINED="${SECRET_COMBINED}|${_rre}"
    fi
done <<EOF
$SECRET_RULES
EOF

# Candidate files worth scanning: regular files, < 5 MB, not binary.
# grep -I matches only text, so it doubles as the binary check.
SECRET_SCANNED=0
while IFS= read -r f; do
    [ -n "$f" ] || continue
    SECRET_SCANNED=$((SECRET_SCANNED + 1))
    [ -f "$f" ] || continue
    sz=$(LC_ALL=C wc -c < "$f" 2>/dev/null || echo 0)
    sz=$(( sz + 0 ))
    [ "$sz" -lt "$SECRET_MAX_BYTES" ] || continue
    LC_ALL=C grep -Iq . "$f" 2>/dev/null || continue
    printf '%s\n' "$f" >> "$SECRET_SCAN"
done < "$SNAPSHOT"

# Attribution pass: for any file with a hit, name the rule that matched and
# redact the secret (first 4 characters + length only — never the full value).
while IFS= read -r f; do
    LC_ALL=C grep -IqE -- "$SECRET_COMBINED" "$f" 2>/dev/null || continue
    while IFS='|' read -r rname rre; do
        m=$(LC_ALL=C grep -oIE -- "$rre" "$f" 2>/dev/null | head -1)
        [ -n "$m" ] || continue
        printf '%s\t%s\t%s... (len %s)\n' "$f" "$rname" "$(printf '%.4s' "$m")" "${#m}" >> "$SECRET_HITS"
    done <<EOF
$SECRET_RULES
EOF
done < "$SECRET_SCAN"

if [ -s "$SECRET_HITS" ]; then
    echo ""
    echo "================================================================"
    echo "ERROR: secret screen FAILED — credential-like content detected"
    echo "================================================================"
    while IFS="$(printf '\t')" read -r sf sp ss; do
        echo "  file    : $sf"
        echo "  pattern : $sp"
        echo "  secret  : $ss"
        echo ""
    done < "$SECRET_HITS"
    echo "Nothing was committed and growth.log was NOT written."
    echo "Required action:"
    echo "  1. Remove the secret from the file(s) listed above."
    echo "  2. Rotate / revoke the credential at the provider."
    echo "  3. Purge the secret from git history (git filter-repo / BFG) and force-push."
    echo "HINT: this repo is PUBLIC — treat the credential as already compromised"
    echo "      and rotate it at the provider even after cleaning the files."
    echo "================================================================"
    rm -f "$SECRET_SCAN" "$SECRET_HITS" "$SNAPSHOT"
    exit 1
fi

rm -f "$SECRET_SCAN" "$SECRET_HITS"
echo "Secret screen: clean ($SECRET_SCANNED candidate files scanned)"

# Baseline = files in the last backup commit (HEAD). Robust: no side-car state file.
# Override with HERMES_BACKUP_BASE=<ref> to report against an older backup.
# core.quotepath=false on BOTH sides, else CJK filenames mismatch and look added+removed.
BASE_REF="${HERMES_BACKUP_BASE:-HEAD}"
PREV=$(mktemp)
git -c core.quotepath=false ls-tree -r --name-only "$BASE_REF" 2>/dev/null | sort > "$PREV" || true

ADDED=$(comm -23 "$SNAPSHOT" "$PREV" | grep -v '^$' || true)
REMOVED=$(comm -13 "$SNAPSHOT" "$PREV" | grep -v '^$' || true)

# Careful: the file set can differ only because .gitignore changed. Only report
# removals of files that actually disappeared from disk.
if [ -n "$REMOVED" ]; then
    FILTERED=""
    while IFS= read -r f; do
        [ -n "$f" ] || continue
        [ -e "$f" ] || FILTERED="${FILTERED}${f}"$'\n'
    done <<< "$REMOVED"
    REMOVED="$FILTERED"
fi

# Generate growth log (single-run report; history lives in git log)
{
    echo "# Growth Log — $(date '+%Y-%m-%d %H:%M %Z')"
    echo ""

    if [ -n "$ADDED" ]; then
        N=$(printf '%s\n' "$ADDED" | wc -l)
        echo "## + Files Added ($N)"
        printf '%s\n' "$ADDED" | head -40 | sed 's/^/  /'
        [ "$N" -gt 40 ] && echo "  … plus $((N - 40)) more"
        echo ""
    fi

    if [ -n "$REMOVED" ]; then
        N=$(printf '%s\n' "$REMOVED" | wc -l)
        echo "## - Files Removed ($N)"
        printf '%s\n' "$REMOVED" | head -20 | sed 's/^/  /'
        [ "$N" -gt 20 ] && echo "  … plus $((N - 20)) more"
        echo ""
    fi

    if [ -z "$ADDED" ] && [ -z "$REMOVED" ]; then
        echo "## File set unchanged"
        echo ""
    fi

    echo "## Skills"
    echo "  $(ls -d skills/*/ 2>/dev/null | wc -l) skills tracked"
    echo ""

    echo "## Cron Jobs"
    if [ -f "cron/jobs.json" ]; then
        python3 -c "
import json
with open('cron/jobs.json') as f:
    data = json.load(f)
jobs = data.get('active_jobs') or data.get('jobs', [])
for j in jobs:
    n = j.get('name','')
    s = j.get('display') or j.get('schedule','')
    if isinstance(s, dict):
        s = s.get('display', s.get('expr',''))
    st = j.get('last_status') or j.get('status','')
    print(f'  - {n}: {s}' + (f' | {st}' if st else ''))
print(f'  ({len(jobs)} jobs)')
" 2>/dev/null || echo "  (parse error)"
    else
        echo "  (no cron/jobs.json)"
    fi
    echo ""

    echo "## Memory"
    [ -f "memory/memory.md" ] && echo "  memory.md: $(wc -l < memory/memory.md) lines"
    [ -f "memory/user-profile.md" ] && echo "  user-profile.md: $(wc -l < memory/user-profile.md) lines"
    echo ""

    DIRTY=$(git status --porcelain --untracked-files=no | grep -v '^??' || true)
    if [ -n "$DIRTY" ]; then
        echo "## Edited (tracked)"
        printf '%s\n' "$DIRTY" | head -20 | sed 's/^/  /'
        echo ""
    fi
} > "$LOG.tmp"

# Check if anything meaningful changed:
# (a) file set differs from the last backup commit, or (b) tracked files have uncommitted edits
MEANINGFUL=0
if [ -n "$ADDED" ] || [ -n "$REMOVED" ]; then
    MEANINGFUL=1
fi
if [ -n "$(git status --porcelain --untracked-files=no)" ]; then
    MEANINGFUL=1
fi

if [ "$MEANINGFUL" -eq 0 ]; then
    echo "No meaningful changes — skipping commit."
    rm -f "$SNAPSHOT" "$PREV" "$LOG.tmp"
    exit 0
fi

# Save snapshot and log
cp "$SNAPSHOT" "$LAST_SNAPSHOT"
mv "$LOG.tmp" "$LOG"
rm -f "$PREV"

# Optional Telegram summary — opt-in only (HERMES_BACKUP_TELEGRAM=1).
# Credentials live in ~/.hermes/backup.env (chmod 600, outside this repo).
if [ -f "$HOME/.hermes/backup.env" ]; then
    . "$HOME/.hermes/backup.env"
fi

if [ "${HERMES_BACKUP_TELEGRAM:-0}" = "1" ] && [ -n "${TELEGRAM_BOT_TOKEN:-}" ]; then
python3 -c "
import os, sys, requests

token = os.environ['TELEGRAM_BOT_TOKEN']
chat_id = os.environ['TELEGRAM_CHAT_ID']
url = f'https://api.telegram.org/bot{token}/sendMessage'

# Read the newly written growth.log
with open('growth.log') as f:
    content = f.read()

# Extract the meaningful update section only (after the --- marker)
if '---' in content:
    summary = content.split('---', 1)[1].strip()
else:
    summary = content.strip()

if not summary:
    print('No meaningful changes to report.')
    sys.exit(0)

# Build message — first 1500 chars to fit Telegram limits
msg = 'Hermes Backup Report\n\n' + summary[:1500]
if len(summary) > 1500:
    msg += '\n\n...(truncated)'

payload = {'chat_id': chat_id, 'text': msg}
resp = requests.post(url, json=payload, timeout=10)
print(f'Telegram: {resp.status_code} — {resp.text[:100]}')
" || echo "Telegram: send failed (non-fatal)"
else
    echo "Telegram: skipped (opt-in via HERMES_BACKUP_TELEGRAM=1)"
fi

echo ""
echo "Growth log written:"
cat "$LOG"
