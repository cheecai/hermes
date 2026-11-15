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
