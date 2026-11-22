#!/bin/bash
# Targeted measurement of when KSC tee times are released.
#
# Rules (from the booking backend's own config, /api/res.config.settings):
#   * a day unlocks 7 days ahead, same weekday, at 09:29-09:30
#   * cancellations are free until 16:30 two days before play
#     (late_can_time=16:30, late_can_days=2), so they cluster on D-2
#   * released cancellations re-open at 16:57 (release_time_1),
#     after the 16:30-17:00 housekeeping sweep
#   * the board refreshes every 2 minutes (frequency=2) from 09:32
#
# So the probe watches two windows only:
#   09:25-10:00  the unveil of today+7
#   16:45-17:30  the cancellation re-release for the date 2 days out
#
# Saturday bookings are cancelled on Thursday before 16:30 and Sunday
# bookings on Friday before 16:30, so the release window is watched with the
# matching weekend date attached.
set -u
cd /home/claw/hermes/ksc-golf-watch
VENV=/home/claw/hermes/ksc-golf-watch/.venv/bin/python
mkdir -p state/probe
LOG=/home/claw/hermes/ksc-golf-watch/state/probe/probe.log

# --- morning: which day unlocks today?  (always today+7) ---
$VENV release_probe.py --unveil >> "$LOG" 2>&1

# --- evening: cancellations for the date 2 days out ---
# On Thursday that is Saturday; on Friday that is Sunday.
weekday=$(date +%u)   # 1=Mon .. 7=Sun
case "$weekday" in
    4) extra="--weekend sat" ;;   # Thursday -> Saturday bookings
    5) extra="--weekend sun" ;;   # Friday    -> Sunday bookings
    *) extra="" ;;
esac
$VENV release_probe.py --release $extra >> "$LOG" 2>&1
