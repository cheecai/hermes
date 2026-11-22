#!/usr/bin/env python3
"""Measure when KSC tee times are released — targeted, not brute force.

The release schedule comes from the booking backend's own config endpoint
(``/api/res.config.settings``, no login needed):

    open_time             07:00   system opens (queries, cancellations)
    booking_unveil_time   09:30   a newly bookable day is unveiled
    release_time_2        09:29   one minute before the unveil
    release_time_1        16:57   released cancellations re-open
    refresh_from/to       09:32 / 20:08   booking screen refresh window
    housekeeping          16:30 - 17:00   swept slots re-released
    frequency             2      board refresh interval, minutes
    booking_timeout       3      minutes to add team-mates
    booking_future_days   7      how far ahead booking opens
    late_can_time         16:30   cancellation deadline, 2 days before play
    late_can_days         2

Two rules this probe is built around:

1. **A day unlocks exactly 7 days ahead, on the same weekday.** The board's
   calendar tail and the backend's ``bookabledates`` list both roll over at
   ~09:30 on day X, adding X+7. So to catch an unlock on day X you must watch
   X+7 — watching X+1..X+6 measures nothing, they unlocked days ago.

2. **Cancellations cluster.** A booking can be cancelled free of charge until
   16:30 two days before play (``late_can_time``/``late_can_days``). Golfers
   whose plans change therefore cancel in a rush right before that deadline:
   Saturday bookings get cancelled on Thursday before 16:30, Sunday bookings on
   Friday before 16:30. Those cancellations are re-released by the 16:57
   sweep, so Thursday/Friday just after 17:00 is a prime window for picking up
   weekend slots.

So the probe watches two windows per day and the right dates:

    unveil window   09:25 - 10:00   (release_time_2 09:29, unveil 09:30,
                                      board refresh from 09:32, frequency 2min)
    release window  16:45 - 17:30   (housekeeping 16:30-17:00, release 16:57,
                                      plus the 3-minute player-entry trickle)

Usage:
    python3 release_probe.py --unveil                   # today+7, around 09:30
    python3 release_probe.py --release --weekend sat    # around 17:00
    python3 release_probe.py --unveil --at "2026-11-21 08:00"
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import ksc_watch as w

log = w.log
PROBE_DIR = Path(__file__).resolve().parent / "state" / "probe"

API_BASE = "https://booking.kscgolf.org.hk/api"
CONFIG_PATH = "/res.config.settings"
BOOKABLE_PATH = "/res.config.settings/bookabledates"

# Poll interval (seconds). The backend's board refreshes every 2 minutes, so
# polling far faster mostly re-reads the same state — except right after a
# release, when the 3-minute player-entry timeout returns slots one by one.
UNVEIL_WINDOW = ("09:25", "10:00")
RELEASE_WINDOW = ("16:45", "17:30")
INTERVAL = 30


class ApiClient:
    """Thin client for the booking backend's public config endpoints."""

    def __init__(self) -> None:
        payload = w.load_cookie()
        self.session = w.build_session(payload)
        self.session._ksc_ua = payload["user_agent"]

    def get(self, path: str) -> dict:
        for attempt in (1, 2):
            response = self.session.get(
                API_BASE + path,
                headers={
                    "User-Agent": self.session._ksc_ua,  # type: ignore[attr-defined]
                    "Accept": "application/json, text/plain, */*",
                    "Referer": "https://booking.kscgolf.org.hk/login",
                    "Accept-Language": "zh-HK,zh;q=0.9",
                },
                timeout=20,
            )
            if response.status_code == 200:
                return response.json()
            if attempt == 1:
                log(f"booking API HTTP {response.status_code}; renewing cookie")
                payload = w.acquire_cookie()
                self.session = w.build_session(payload)
                self.session._ksc_ua = payload["user_agent"]
                continue
            raise RuntimeError(f"HTTP {response.status_code}")
        raise RuntimeError("unreachable")


def summarise(board: dict) -> dict:
    """Count open rows per course, and how many are completely untouched.

    ``all_empty`` rows (free places, nobody booked) are the fingerprint of a
    day that just unlocked.
    """
    per_course: dict[str, dict[str, int]] = {}
    for course in ("north", "south", "east"):
        entries = board["courses"].get(course, [])
        open_rows = joinable = all_empty = 0
        for entry in entries:
            if entry.get("divider") or entry.get("slots", 0) <= 0:
                continue
            open_rows += 1
            if entry.get("booked", 0) >= 1:
                joinable += 1
            else:
                all_empty += 1
        per_course[course] = {
            "open": open_rows,
            "joinable": joinable,
            "all_empty": all_empty,
        }
    return {
        "board_updated": board.get("last_updated", ""),
        "calendar_tail": board["calendar"][-1] if board.get("calendar") else "",
        "courses": per_course,
    }


def pick_dates(mode: str, at: datetime, weekend: str | None) -> list[str]:
    """Which dates to watch for this window."""
    if mode == "unveil":
        # The day that unlocks today: today + 7, same weekday.
        return [(at + timedelta(days=7)).date().isoformat()]

    # Release window. A booking for D can be cancelled free of charge until
    # 16:30 on D-2 (late_can_days=2, late_can_time=16:30). Cancellations
    # therefore cluster on D-2, and the 16:57 sweep re-releases them that
    # same evening. So watch the play dates exactly two days out — plus, when
    # a weekday is named, that weekday's upcoming dates.
    out: list[str] = []
    two_days_out = (at + timedelta(days=2)).date()
    out.append(two_days_out.isoformat())
    if weekend:
        wanted = {"sat": 5, "sun": 6}.get(weekend.lower())
        if wanted is not None:
            for delta in range(0, 8):
                candidate = (at + timedelta(days=delta)).date()
                if candidate.weekday() == wanted and candidate.isoformat() not in out:
                    out.append(candidate.isoformat())
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="Probe when KSC tee times are released.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--unveil", action="store_true", help="watch the day that unlocks today")
    group.add_argument("--release", action="store_true", help="watch the cancellation re-release")
    parser.add_argument("--at", help='treat this HKT datetime as "now" (testing)')
    parser.add_argument("--weekend", choices=["sat", "sun"], help="limit the release watch")
    parser.add_argument("--out", default=None, help="output JSONL path")
    args = parser.parse_args()

    mode = "unveil" if args.unveil else "release"
    now = datetime.now(w.HKT)
    if args.at:
        now = datetime.strptime(args.at, "%Y-%m-%d %H:%M").replace(tzinfo=w.HKT)

    dates = pick_dates(mode, now, args.weekend)
    if not dates:
        log(f"no dates to watch for {mode} on {now:%Y-%m-%d}")
        return 0

    start_hm, end_hm = UNVEIL_WINDOW if mode == "unveil" else RELEASE_WINDOW
    start = now.replace(hour=int(start_hm[:2]), minute=int(start_hm[3:]), second=0, microsecond=0)
    end = now.replace(hour=int(end_hm[:2]), minute=int(end_hm[3:]), second=0, microsecond=0)
    if end <= now:
        end += timedelta(days=1)

    PROBE_DIR.mkdir(parents=True, exist_ok=True)
    stamp = now.strftime("%Y%m%d_%H%M")
    out_path = Path(args.out) if args.out else PROBE_DIR / f"probe_{mode}_{stamp}.jsonl"

    log(f"{mode}: watching {', '.join(dates)} from {start:%H:%M} to {end:%H:%M} every {INTERVAL}s")
    client = ApiClient()
    try:
        config = client.get(CONFIG_PATH)
        (PROBE_DIR / "booking_config_snapshot.json").write_text(
            json.dumps(config, indent=2), encoding="utf-8"
        )
        log(
            "config: open={open_time} unveil={booking_unveil_time} "
            "rel1={release_time_1} rel2={release_time_2} "
            "refresh={refresh_from}-{refresh_to} freq={frequency}".format(**config)
        )
    except Exception as exc:  # noqa: BLE001
        log(f"could not read booking config: {exc}")

    samples = 0
    while datetime.now(w.HKT) < end:
        record: dict = {"at": datetime.now(w.HKT).isoformat(), "mode": mode}
        try:
            bookable = client.get(BOOKABLE_PATH)
            record["bookable_tail"] = bookable.get("bookable_dates", [None])[-1]
            record["bookable_count"] = len(bookable.get("bookable_dates", []))
        except Exception as exc:  # noqa: BLE001
            record["bookable_error"] = str(exc)
        for date in dates:
            try:
                html, _p = w.fetch_board(date)
                record[date] = summarise(w.parse_board(html))
            except Exception as exc:  # noqa: BLE001
                record[date] = {"error": str(exc)}
        with out_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
        samples += 1

        parts = []
        cal_tail = "?"
        for d in dates:
            info = record.get(d, {})
            if "courses" in info:
                c = info["courses"]
                cal_tail = info.get("calendar_tail", cal_tail)
                parts.append(
                    f"{d}: open={sum(v['open'] for v in c.values())}"
                    f"/new={sum(v['all_empty'] for v in c.values())}"
                    f"/join={sum(v['joinable'] for v in c.values())}"
                )
            else:
                parts.append(f"{d}: ERR")
        log(
            f"[{samples}] {record['at'][11:19]} api_tail={record.get('bookable_tail')} "
            f"cal_tail={cal_tail} | " + " | ".join(parts)
        )
        time.sleep(INTERVAL)
    log(f"done, {samples} samples -> {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
