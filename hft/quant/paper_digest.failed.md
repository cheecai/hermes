# arXiv HFT Monitor - 2026-09-16 - FAILED

**Status:** Both fetch attempts failed with arXiv 429 (Too Many Requests) and HTTPSConnectionPool read timeouts on all 5 q-fin categories. Pipeline exited 0 with empty canonical digest, then a cached fallback digest was built from the SQLite cache (last successful fetch: 2026-09-13 16:05:46 UTC).

**Attempts:**

- **1st attempt** (~00:01 HKT) — all 5 categories failed:
  - q-fin.TR: `429 Client Error: Unknown Error`
  - q-fin.ST: `HTTPSConnectionPool(host='export.arxiv.org', port=443): Read timed out. (read timeout=30)`
  - q-fin.CP: `429 Client Error: Unknown Error`
  - q-fin.MF: `429 Client Error: Unknown Error`
  - q-fin.PM: `429 Client Error: Unknown Error`
  - Result: `📥 Fetched 0 papers total`, `💾 Stored: 0 new, 0 updated`, `🆕 New: 0`. Log: `/tmp/paper_minder.log`. Empty digest preserved at `paper_digest.empty_2026-09-16_attempt1.md`.

- **60s sleep, then retry** (~00:05 HKT) — arXiv wall held (4× 429 + 1× timeout):
  - q-fin.TR: `429 Client Error: Unknown Error`
  - q-fin.ST: `HTTPSConnectionPool(host='export.arxiv.org', port=443): Read timed out. (read timeout=30)`
  - q-fin.CP: `429 Client Error: Too Many Requests`
  - q-fin.MF: `429 Client Error: Too Many Requests`
  - q-fin.PM: `HTTPSConnectionPool(host='export.arxiv.org', port=443): Read timed out. (read timeout=30)`
  - Result: same — `📥 Fetched 0 papers total`, `🆕 New: 0`. Log: `/tmp/paper_minder_retry.log`. Empty digest preserved at `paper_digest.empty_2026-09-16_attempt2.md`.

**Pipeline outcome:** The 60s retry window was shorter than arXiv's rate-limit cooldown. This is the documented "wall holds completely on retry" outcome (5th catalogued wall day for 2026-09 after 2026-09-14 partial-recovery and 2026-09-15 full-hold). Two attempts is the cron instruction's hard ceiling, so no third attempt was made. The canonical `paper_digest.md` was overwritten with an empty "No relevant papers found today" digest (175 bytes, mtime 2026-09-16 00:06 HKT) on the retry attempt. Empty digests from BOTH attempts are preserved as `paper_digest.empty_2026-09-16_attempt1.md` and `paper_digest.empty_2026-09-16_attempt2.md` for forensics.

**Cached fallback digest:** `~/hermes/hft/quant/paper_digest.cached_2026-09-16.md` was built from the SQLite cache (13125 bytes) listing 15 latest score-5 picks + 20 score-4 honorable mentions with PDF-on-disk markers.

**DB health:** 326 papers, 51 score-5, 228 PDFs on disk — the underlying cache is healthy, only the fetch step failed. Last successful arXiv fetch: 2026-09-13.

**Recommended action:** Wait for arXiv rate-limit cooldown to clear (typically 5–15 min) and re-run manually:

```bash
cd ~/git/paper-minder && \
  DEEPSEEK_KEY=$(grep '^export DEEPSEEK_API_KEY=' ~/.bashrc | sed "s/^export DEEPSEEK_API_KEY=//; s/^'//; s/'$//") && \
  export DEEPSEEK_API_KEY="$DEEPSEEK_KEY" && \
  python -m paper_minder --download --output ~/hermes/hft/quant/paper_digest.md
```

If the second manual run also fails, the most recent cached digest (sorted by date in `paper_digest.cached_*.md`) is the fallback.
