#!/usr/bin/env python3
"""Kau Sai Chau (滘西洲) Public Golf Course — weekend tee-time watcher.

Watches the public "預訂打球情況" board and pushes a Telegram message the
moment bookable tee times appear for the dates you care about.

How it works
------------
* The board lives behind Cloudflare Turnstile, which rejects plain HTTP
  clients and headless Chrome. So a REAL Chrome runs under Xvfb (headful, so
  the Turnstile check passes) and we lift its ``cf_clearance`` cookie out over
  the DevTools protocol. After that, cheap ``requests`` calls can read the
  board directly — no browser needed per poll.
* Availability is read from the DOM classes, not the text: ``status-a`` (green)
  is a bookable player slot, ``status-r`` (red) is taken. Each grid row is one
  tee time; the four columns are the four player positions in that group.
* The board is only a *reference* ("僅供參考"). Real booking happens in the
  member portal, so an alert never claims a slot is held.

Usage
-----
    python3 ksc_watch.py check          # poll once, alert on new availability
    python3 ksc_watch.py check --dry    # poll once, print only
    python3 ksc_watch.py report         # show the stored snapshot
    python3 ksc_watch.py login          # refresh the Cloudflare cookie
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import date as Date
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import requests

BASE_DIR = Path(__file__).resolve().parent
STATE_DIR = BASE_DIR / "state"
STATE_FILE = STATE_DIR / "availability.json"
COOKIE_FILE = STATE_DIR / "cookie.json"
CHROME_PROFILE = STATE_DIR / "chrome-profile"
LOG_FILE = STATE_DIR / "watch.log"

CDP_PORT = 9222
DISPLAY = ":99"
BOARD_URL = "https://www.kscgolf.org.hk/chi/golf/golf-bookings/reservation-status/"
BOOKING_URL = "https://booking.kscgolf.org.hk/login"
BOOKING_API = "https://booking.kscgolf.org.hk/api"

HKT = timezone(timedelta(hours=8))
COURSE_LABELS = {"north": "北場", "south": "南場", "east": "東場"}

# A single long-lived browser tab used for in-page fetches.
_BROWSER_TAB: "BrowserTab | None" = None

# Which dates to watch. Empty list -> the next two weekends that are still
# bookable (booking opens 7 days ahead), plus anything explicitly listed.
CONFIG_FILE = BASE_DIR / "config.json"


# --------------------------------------------------------------------------
# config
# --------------------------------------------------------------------------
def load_config() -> dict[str, Any]:
    defaults: dict[str, Any] = {
        "watch_weekend": True,
        "watch_weekdays": True,
        "extra_dates": [],
        "holidays": [],
        "courses": ["north", "south", "east"],
        "min_slots": 1,
        # Minimum gap between two Telegram messages. Slots found during the
        # gap are merged into the next message instead of pinging separately.
        "alert_cooldown_seconds": 600,
    }
    if CONFIG_FILE.exists():
        defaults.update(json.loads(CONFIG_FILE.read_text(encoding="utf-8")))
    return defaults


# --------------------------------------------------------------------------
# logging
# --------------------------------------------------------------------------
def log(message: str) -> None:
    stamp = datetime.now(HKT).strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{stamp}] {message}"
    print(line, flush=True)
    try:
        STATE_DIR.mkdir(parents=True, exist_ok=True)
        with LOG_FILE.open("a", encoding="utf-8") as handle:
            handle.write(line + "\n")
    except OSError:
        pass


# --------------------------------------------------------------------------
# browser: only used to (re)acquire the Cloudflare clearance cookie
# --------------------------------------------------------------------------
def _cdp_targets() -> list[dict[str, Any]]:
    with urllib.request.urlopen(f"http://127.0.0.1:{CDP_PORT}/json/list", timeout=5) as resp:
        return json.loads(resp.read())


def _cdp_call(ws_url: str, method: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
    import websocket

    ws = websocket.create_connection(ws_url, timeout=30)
    try:
        msg_id = 1
        ws.send(json.dumps({"id": msg_id, "method": method, "params": params or {}}))
        while True:
            data = json.loads(ws.recv())
            if data.get("id") == msg_id:
                if "error" in data:
                    raise RuntimeError(f"{method}: {data['error']}")
                return data.get("result", {})
    finally:
        ws.close()


def ensure_xvfb() -> None:
    if shutil.which("Xvfb") is None:
        raise RuntimeError("Xvfb is required to present a headful Chrome")
    probe = subprocess.run(
        ["bash", "-lc", f"DISPLAY={DISPLAY} xdpyinfo >/dev/null 2>&1"], capture_output=True
    )
    if probe.returncode == 0:
        return
    log("starting Xvfb")
    subprocess.Popen(
        ["Xvfb", DISPLAY, "-screen", "0", "1920,1080x24", "-nolisten", "tcp"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
    )
    for _ in range(40):
        time.sleep(0.3)
        probe = subprocess.run(
            ["bash", "-lc", f"DISPLAY={DISPLAY} xdpyinfo >/dev/null 2>&1"], capture_output=True
        )
        if probe.returncode == 0:
            log("Xvfb ready")
            return
    raise RuntimeError("Xvfb did not start")


CHROME_ARGS = [
    "--no-first-run",
    "--no-default-browser-check",
    "--disable-features=Translate,MediaRouter",
    "--disable-blink-features=AutomationControlled",
    "--no-sandbox",
    "--disable-dev-shm-usage",
    "--window-size=1400,1000",
    "--remote-allow-origins=*",
    "--lang=zh-HK",
]


def ensure_chrome() -> None:
    try:
        urllib.request.urlopen(f"http://127.0.0.1:{CDP_PORT}/json/version", timeout=2)
        return
    except Exception:
        pass
    CHROME_PROFILE.mkdir(parents=True, exist_ok=True)
    binary = shutil.which("google-chrome") or shutil.which("google-chrome-stable")
    if binary is None:
        raise RuntimeError("google-chrome not installed")
    env = dict(os.environ)
    env["DISPLAY"] = DISPLAY
    log("launching Chrome")
    subprocess.Popen(
        [binary, f"--remote-debugging-port={CDP_PORT}", f"--user-data-dir={CHROME_PROFILE}", *CHROME_ARGS, "about:blank"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        env=env,
        start_new_session=True,
    )
    for _ in range(60):
        time.sleep(0.5)
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{CDP_PORT}/json/version", timeout=2)
            log("Chrome ready")
            return
        except Exception:
            continue
    raise RuntimeError("Chrome did not expose the CDP port")


def acquire_cookie() -> dict[str, Any]:
    """Run the headful browser once and export its Cloudflare clearance cookie."""
    ensure_xvfb()
    ensure_chrome()
    request = urllib.request.Request(
        f"http://127.0.0.1:{CDP_PORT}/json/new?{BOARD_URL}", method="PUT"
    )
    with urllib.request.urlopen(request, timeout=10) as resp:
        target = json.loads(resp.read())
    ws_url = target["webSocketDebuggerUrl"]

    try:
        _cdp_call(ws_url, "Page.enable")
        _cdp_call(ws_url, "Network.enable")
        _cdp_call(ws_url, "Runtime.enable")
        _cdp_call(ws_url, "Page.navigate", {"url": BOARD_URL})

        deadline = time.time() + 90
        ready = False
        while time.time() < deadline:
            time.sleep(3)
            try:
                res = _cdp_call(
                    ws_url,
                    "Runtime.evaluate",
                    {
                        "expression": "JSON.stringify({t:document.title,n:document.querySelectorAll('table').length})",
                        "returnByValue": True,
                    },
                )
                info = json.loads(res["result"]["value"])
            except Exception:
                continue
            title = (info.get("t") or "").lower()
            if "just a moment" in title or "attention required" in title:
                continue
            if info.get("n", 0) >= 5:
                ready = True
                break
        if not ready:
            raise RuntimeError("board did not load through Cloudflare")

        # Read the cookies BEFORE closing the tab — closing it kills the
        # DevTools websocket and the cookie read would fail.
        cookies = _cdp_call(ws_url, "Network.getAllCookies")["cookies"]
        agent = _cdp_call(
            ws_url, "Runtime.evaluate", {"expression": "navigator.userAgent", "returnByValue": True}
        )["result"]["value"]
    finally:
        try:
            urllib.request.urlopen(
                urllib.request.Request(f"http://127.0.0.1:{CDP_PORT}/json/close/{target['id']}", method="GET"),
                timeout=5,
            )
        except Exception:
            pass

    keep = [
        {"name": c["name"], "value": c["value"], "domain": c["domain"]}
        for c in cookies
        if "kscgolf" in c.get("domain", "")
    ]
    if not any(c["name"] == "cf_clearance" for c in keep):
        raise RuntimeError("no cf_clearance cookie was issued")
    payload = {"user_agent": agent, "cookies": keep, "acquired": datetime.now(HKT).isoformat()}
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    COOKIE_FILE.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    log(f"saved Cloudflare cookie ({len(keep)} cookies)")
    return payload


def load_cookie() -> dict[str, Any]:
    if not COOKIE_FILE.exists():
        return acquire_cookie()
    try:
        return json.loads(COOKIE_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return acquire_cookie()


# --------------------------------------------------------------------------
# fetching + parsing
# --------------------------------------------------------------------------
def build_session(cookie_payload: dict[str, Any]) -> requests.Session:
    session = requests.Session()
    for cookie in cookie_payload["cookies"]:
        domain = cookie["domain"]
        session.cookies.set(cookie["name"], cookie["value"], domain=domain, path="/")
    return session

def fetch_board(date: str) -> tuple[str, dict[str, Any]]:
    """Fetch one day's board HTML.

    Prefers fetching *inside* the live browser page: that session is already
    cleared by Cloudflare, so it cannot expire the way a copied cookie does.
    Falls back to a plain HTTP request with the exported cookie.
    """
    html = None
    try:
        html = browser_fetch(date)
    except Exception as exc:  # noqa: BLE001
        log(f"browser fetch failed ({exc}); falling back to plain HTTP")

    if html is None:
        payload = load_cookie()
        session = build_session(payload)
        session._ksc_ua = payload.get("user_agent", "")  # type: ignore[attr-defined]
        try:
            html = http_fetch(session, date)
        except RuntimeError as exc:
            if "403" not in str(exc) and "challenge" not in str(exc):
                raise
            log(f"Cloudflare cookie stale ({exc}); renewing")
            payload = acquire_cookie()
            session = build_session(payload)
            session._ksc_ua = payload.get("user_agent", "")  # type: ignore[attr-defined]
            html = http_fetch(session, date)
        return html, payload
    return html, {}


def browser_fetch(date: str) -> str:
    """Fetch a board page from inside the live, Cloudflare-cleared browser tab.

    A single tab is kept open on the board; each date is then pulled with an
    in-page fetch, which inherits the browser's clearance and needs no cookie
    round-trip. The tab is re-opened if it ever lands on a challenge page.
    """
    ensure_xvfb()
    ensure_chrome()
    global _BROWSER_TAB
    if _BROWSER_TAB is None:
        _BROWSER_TAB = _open_board_tab()
        _BROWSER_TAB_HTML = None

    for attempt in (1, 2):
        title = _BROWSER_TAB.send(
            "Runtime.evaluate", {"expression": "document.title", "returnByValue": True}
        )["result"]["value"]
        if "just a moment" in (title or "").lower() or "attention required" in (title or "").lower():
            log("browser tab hit a Cloudflare challenge; re-opening")
            _BROWSER_TAB = _open_board_tab()

        expression = (
            "(async () => {"
            f"  const r = await fetch({json.dumps(BOARD_URL + '?d=' + date)},"
            "    {credentials:'include', headers:{'X-Requested-With':'XMLHttpRequest'}});"
            "  if (!r.ok) return JSON.stringify({err:'HTTP ' + r.status});"
            "  const t = await r.text();"
            "  return JSON.stringify({html:t});"
            "})()"
        )
        result = _BROWSER_TAB.send(
            "Runtime.evaluate",
            {"expression": expression, "returnByValue": True, "awaitPromise": True},
        )
        value = (result.get("result") or {}).get("value")
        if not value:
            time.sleep(3)
            continue
        payload = json.loads(value)
        if "err" in payload:
            raise RuntimeError(payload["err"])
        html = payload["html"]
        if "status-r" in html or "status-a" in html:
            return html
        if attempt == 1:
            log("browser fetch returned a challenge page; refreshing tab")
            _BROWSER_TAB = _open_board_tab()
    raise RuntimeError("browser fetch did not return the board")


def _open_board_tab() -> "BrowserTab":
    request = urllib.request.Request(
        f"http://127.0.0.1:{CDP_PORT}/json/new?{BOARD_URL}", method="PUT"
    )
    with urllib.request.urlopen(request, timeout=10) as resp:
        target = json.loads(resp.read())
    tab = BrowserTab(target["webSocketDebuggerUrl"], target["id"])
    tab.send("Page.enable")
    tab.send("Runtime.enable")
    tab.send("Network.enable")
    deadline = time.time() + 90
    while time.time() < deadline:
        time.sleep(3)
        try:
            info = json.loads(
                tab.send(
                    "Runtime.evaluate",
                    {
                        "expression": "JSON.stringify({t:document.title,n:document.querySelectorAll('table').length})",
                        "returnByValue": True,
                    },
                )["result"]["value"]
            )
        except Exception:
            continue
        title = (info.get("t") or "").lower()
        if "just a moment" in title or "attention required" in title:
            continue
        if info.get("n", 0) >= 5:
            return tab
    raise RuntimeError("board did not load in the browser")


class BrowserTab:
    """A thin CDP wrapper around one browser tab."""

    def __init__(self, ws_url: str, target_id: str) -> None:
        import websocket

        self.ws = websocket.create_connection(ws_url, timeout=40)
        self.target_id = target_id
        self._id = 0

    def send(self, method: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        self._id += 1
        msg_id = self._id
        self.ws.send(json.dumps({"id": msg_id, "method": method, "params": params or {}}))
        while True:
            data = json.loads(self.ws.recv())
            if data.get("id") == msg_id:
                if "error" in data:
                    raise RuntimeError(f"{method}: {data['error']}")
                return data.get("result", {})

    def close(self) -> None:
        try:
            self.ws.close()
        except Exception:
            pass


def http_fetch(session: requests.Session, date: str) -> str:
    response = session.get(
        f"{BOARD_URL}?d={date}",
        headers={
            "User-Agent": cookie_payload_ua(session),
            "Accept-Language": "zh-HK,zh;q=0.9,en;q=0.8",
            "Referer": BOARD_URL,
        },
        timeout=30,
    )
    if response.status_code != 200:
        raise RuntimeError(f"board HTTP {response.status_code}")
    if "challenges.cloudflare.com" in response.text and "status-r" not in response.text:
        raise RuntimeError("Cloudflare challenge served instead of the board")
    return response.text


def cookie_payload_ua(session: requests.Session) -> str:
    ua = getattr(session, "_ksc_ua", None)
    if ua:
        return ua
    return "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/147.0.0.0 Safari/537.36"


TIME_ROW_RE = re.compile(r"<tr><td>(\d{2}:\d{2})</td></tr>")
# The board renders, per course, a "time-<k>" table (the tee-time column) and a
# separate grid table (one row per tee time, four player slots per row).
# Both live inside a container div named "course-<k>".
COURSE_BLOCK_RE = re.compile(
    r'<div class="course course-(n|s|e)"[^>]*>(.*?)</div>\s*</div>|<div class="course course-(n|s|e)"[^>]*>(.*)',
    re.S,
)
CELL_RE = re.compile(r'<td class="(status-[ar])"[^>]*>(.*?)</td>', re.S)
COURSE_TIME_RE = re.compile(r'<table class="time-(n|s|e)"[^>]*>(.*?)</table>', re.S)
LAST_UPDATED_RE = re.compile(r"最後更新時間[^<]*<span>([^<]+)</span>")
ACTIVE_DATE_RE = re.compile(
    r'<div class="swiper-slide active[^"]*">\s*<div class="item redirect" data-url="\?d=(\d{4}-\d{2}-\d{2})"'
)
COURSE_KEYS = {"n": "north", "s": "south", "e": "east"}


def _grid_rows(grid_html: str) -> list[list[str]]:
    """Split a grid table body into rows of cell classes."""
    rows: list[list[str]] = []
    for raw_row in re.findall(r"<tr>(.*?)</tr>", grid_html, re.S):
        cells = CELL_RE.findall(raw_row)
        if not cells:
            # A single-cell row is the "九洞" (9-hole) section divider.
            if "status-notification" in raw_row:
                rows.append(["divider"])
            continue
        rows.append([cell[0] for cell in cells])
    return rows


def parse_board(html: str) -> dict[str, Any]:
    """Turn the board HTML into {course: [{time, slots}]} plus board metadata."""
    times_by_key: dict[str, list[str]] = {}
    for match in COURSE_TIME_RE.finditer(html):
        times_by_key[match.group(1)] = TIME_ROW_RE.findall(match.group(2))
    courses: dict[str, list[dict[str, Any]]] = {}
    # Each course container holds exactly one grid table; the tee-time table
    # with the same key lives in a sibling container.
    for match in re.finditer(
        r'<div class="course course-(n|s|e)"[^>]*>(.*?)(?=<div class="course course-|<div class="clearfix|$)',
        html,
        re.S,
    ):
        key = match.group(1)
        course = COURSE_KEYS[key]
        grid_html = match.group(2)
        if "<td" not in grid_html:
            continue
        rows = _grid_rows(grid_html)
        times = times_by_key.get(key, [])
        entries: list[dict[str, Any]] = []
        time_index = 0
        for row in rows:
            if row == ["divider"]:
                # The 9-hole divider occupies a grid row but has no tee time of
                # its own, so it must not consume a time-table entry.
                entries.append({"time": "", "divider": True, "slots": 0})
                continue
            time_label = times[time_index] if time_index < len(times) else ""
            time_index += 1
            free = sum(1 for cell in row if cell == "status-a")
            booked = sum(1 for cell in row if cell == "status-r")
            entries.append(
                {
                    "time": time_label,
                    "divider": False,
                    "slots": free,
                    "booked": booked,
                    "empty": free + booked == 0,
                }
            )
        if entries:
            courses[course] = entries

    updated = LAST_UPDATED_RE.search(html)
    calendar = re.findall(r'data-url="\?d=(\d{4}-\d{2}-\d{2})"', html)
    # The board silently falls back to today's date when asked for a date that
    # is not on the calendar, so confirm which date was actually rendered.
    active = ACTIVE_DATE_RE.search(html)
    rendered_date = active.group(1) if active else ""
    return {
        "courses": courses,
        "last_updated": updated.group(1).strip() if updated else "",
        "calendar": calendar,
        "rendered_date": rendered_date,
    }


# --------------------------------------------------------------------------
# target dates
# --------------------------------------------------------------------------
def bookable_dates() -> list[str]:
    """The dates the booking backend currently accepts, from its own API.

    ``/api/res.config.settings/bookabledates`` needs no login. It is the
    authoritative answer to "is this date open for booking yet?", which the
    public board cannot give (it silently renders whatever date fits).
    Renews the Cloudflare cookie once if the request is rejected.
    """
    payload = load_cookie()
    for attempt in (1, 2):
        session = build_session(payload)
        session._ksc_ua = payload.get("user_agent", "")  # type: ignore[attr-defined]
        try:
            response = session.get(
                BOOKING_API + "/res.config.settings/bookabledates",
                headers={
                    "User-Agent": session._ksc_ua,  # type: ignore[attr-defined]
                    "Accept": "application/json, text/plain, */*",
                    "Referer": BOOKING_URL,
                },
                timeout=20,
            )
            if response.status_code == 200:
                return list(response.json().get("bookable_dates", []))
            raise RuntimeError(f"HTTP {response.status_code}")
        except Exception as exc:  # noqa: BLE001
            if attempt == 2:
                log(f"bookabledates lookup failed: {exc}")
                return []
            log(f"bookabledates lookup failed ({exc}); renewing cookie")
            payload = acquire_cookie()
    return []


def target_dates(config: dict[str, Any], today: datetime.date) -> list[str]:
    """Which play dates to poll.

    The watch window is the booking window: every date from tomorrow to
    ``today+7`` (booking opens 7 days ahead, and no same-day booking is
    offered). Each date keeps changing right up to the day it is played:

    * it unlocks 7 days ahead, on the same weekday, at 09:29-09:30;
    * cancellations arrive until 16:30 two days before play
      (``late_can_time``/``late_can_days``) and are re-released that evening
      at 16:57, so a date gains and loses slots for its whole visible life;
    * late cancellations (16:30-20:00) are re-released the next morning at
      09:29, one last time, on the day before play.

    So a date is worth polling from the day it becomes bookable until the
    day it is played, and ``watch_weekend`` / ``watch_weekdays`` decide
    whether weekends, weekdays or both are in scope. ``extra_dates`` is
    *added* to that set, never a replacement for it — losing weekend
    coverage because you listed one extra day would be a nasty surprise.
    """
    holidays = set(config.get("holidays") or [])
    horizon = today + timedelta(days=7)
    result: list[str] = []

    for offset in range(1, 8):
        date = today + timedelta(days=offset)
        is_holiday = date.isoformat() in holidays
        if date.weekday() in (5, 6) or is_holiday:
            if config.get("watch_weekend", True):
                result.append(date.isoformat())
        elif config.get("watch_weekdays", False):
            result.append(date.isoformat())

    for text in config.get("extra_dates") or []:
        try:
            date = resolve_date(str(text))
        except ValueError:
            log(f"ignoring bad extra_dates entry: {text!r}")
            continue
        if today <= Date.fromisoformat(date) <= horizon:
            result.append(date)
    return sorted(set(result))


# --------------------------------------------------------------------------
# telegram
# --------------------------------------------------------------------------
def telegram_token() -> str:
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    if token:
        return token
    for candidate in (
        Path.home() / ".hermes" / "profiles" / "pa" / ".env",
        Path.home() / ".hermes" / ".env",
    ):
        if candidate.exists():
            for line in candidate.read_text(encoding="utf-8").splitlines():
                if line.startswith("TELEGRAM_BOT_TOKEN="):
                    return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise RuntimeError("TELEGRAM_BOT_TOKEN not found")


def telegram_chat_id() -> str:
    chat = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if chat:
        return chat
    directory = Path.home() / ".hermes" / "profiles" / "pa" / "channel_directory.json"
    if directory.exists():
        data = json.loads(directory.read_text(encoding="utf-8"))
        for platform in data.get("platforms", {}).get("telegram", []):
            if platform.get("type") == "dm":
                return str(platform["id"])
    raise RuntimeError("telegram chat id not found")


def send_telegram(text: str) -> None:
    token = telegram_token()
    chat_id = telegram_chat_id()
    body = json.dumps({"chat_id": chat_id, "text": text}).encode("utf-8")
    request = urllib.request.Request(
        f"https://api.telegram.org/bot{token}/sendMessage",
        data=body,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=20) as resp:
        payload = json.loads(resp.read())
    if not payload.get("ok"):
        raise RuntimeError(f"telegram rejected the message: {payload}")
    log("telegram sent")


# --------------------------------------------------------------------------
# state + diffing
# --------------------------------------------------------------------------
def load_state() -> dict[str, Any]:
    if STATE_FILE.exists():
        try:
            data = json.loads(STATE_FILE.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                data.setdefault("snapshot", {})
                data.setdefault("primed", False)
                return data
        except json.JSONDecodeError:
            log("state file unreadable; starting fresh")
    return {"snapshot": {}, "primed": False, "last_run": ""}


def save_state(state: dict[str, Any]) -> None:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    state["last_run"] = datetime.now(HKT).isoformat()
    STATE_FILE.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def snapshot_for(board: dict[str, Any], courses: list[str]) -> dict[str, Any]:
    snap: dict[str, Any] = {}
    for course in courses:
        entries = board["courses"].get(course, [])
        open_slots = {
            entry["time"]: entry["slots"]
            for entry in entries
            if not entry.get("divider") and entry["slots"] > 0
        }
        snap[course] = open_slots
    return snap


def solo_bookable(entry: dict[str, Any], solo_mode: bool) -> bool:
    """Can a single golfer take this tee time?

    The course refuses a lone player on a tee time nobody else has booked
    ("基於安全理由，單人球員將不獲接受預訂一個未有其他球員預訂的打球時間"),
    so a solo booking needs at least one place already taken by someone else
    plus at least one free place for us.
    """
    if entry.get("divider") or entry.get("slots", 0) <= 0:
        return False
    if not solo_mode:
        return True
    return entry.get("booked", 0) >= 1


def new_slots(
    current: dict[str, Any],
    seen: dict[str, Any],
    min_slots: int,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Bookable slots worth telling the golfer about, and the updated map.

    ``seen`` holds, per course and tee time, how many free places were
    observed last time. A slot is news when the free count *increased*:

    * it appeared (count went from nothing to something);
    * it gained places — the usual case, a cancellation re-released a slot;
    * it reopened after being fully booked (it drops out of the map while it
      is unavailable, so it counts as new again).

    A slot that *loses* places is silent — somebody booked into it, which
    is not something the golfer can act on.

    ``seen`` is updated to the current count either way, so a slot that goes
    3 -> 2 -> 3 reports the second 3 (a place really did free up again).
    """
    fresh: list[dict[str, Any]] = []
    updated = {course: dict(slots) for course, slots in seen.items()}
    for course, slots in current.items():
        observed = updated.setdefault(course, {})
        for time_label, count in slots.items():
            if count < min_slots:
                continue
            if count > observed.get(time_label, 0):
                fresh.append({"course": course, "time": time_label, "slots": count})
            observed[time_label] = count
        # Forget tee times that are no longer bookable, so a reopening slot
        # counts as news again.
        for time_label in list(observed):
            if time_label not in slots:
                del observed[time_label]
    return fresh, updated


# --------------------------------------------------------------------------
# formatting
# --------------------------------------------------------------------------
def format_alert(
    pending: dict[str, dict[str, dict[str, int]]], board_updated: str
) -> str:
    """One message covering every date that has bookable slots.

    A single message per send, not one per date: the watcher covers a week
    of dates, and seven separate pings for one poll pass is noise, not
    information.
    """
    lines = ["⛳ 滘西洲有球位！"]
    for date in sorted(pending):
        slots_by_course = pending[date]
        lines.append("")
        lines.append(f"{_date_label(date)}")
        for course in sorted(slots_by_course):
            items = slots_by_course[course]
            label = COURSE_LABELS.get(course, course)
            times = sorted(items, key=lambda t: t)
            shown = times[:MAX_SLOTS_PER_COURSE]
            detail = "、".join(f"{t}(剩{items[t]}位)" for t in shown)
            if len(times) > len(shown):
                detail += f"…（共 {len(times)} 個時段）"
            lines.append(f"{label}: {detail}")
    lines.append("")
    lines.append("數據更新: " + (board_updated or "n/a"))
    lines.append("訂場: " + BOOKING_URL)
    lines.append("（此板僅供參考，實際情況以訂場系統為準）")
    return "\n".join(lines)


def merge_pending(
    pending: dict[str, Any], date: str, fresh: list[dict[str, Any]]
) -> None:
    """Fold newly found slots into the pending pile for one date."""
    bucket = pending.setdefault(date, {})
    for item in fresh:
        course = bucket.setdefault(item["course"], {})
        course[item["time"]] = max(course.get(item["time"], 0), int(item["slots"]))


# --------------------------------------------------------------------------
# scheduling
# --------------------------------------------------------------------------
# Release times come from the booking backend's own config endpoint
# (/api/res.config.settings, no login needed):
#
#   open_time             07:00   system opens: queries, cancellations
#   booking_unveil_time   09:30   a newly bookable day is unveiled
#   release_time_2        09:29   one minute before the unveil
#   release_time_1        16:57   released cancellations re-open
#   refresh_from/to       09:32 / 20:08   booking screen refresh window
#   housekeeping          16:30 - 17:00   swept slots re-released
#   frequency             2      board refresh interval, minutes
#   booking_timeout       3      minutes to add team-mates after selecting a time
#   late_can_time/days    16:30 / 2      free cancellation deadline
#
# Two moments matter, and everything else is quiet:
#
#   09:29-09:35  a brand-new day appears. The board refreshes every 2 minutes
#                 from 09:32, so the new rows become visible across that
#                 window. Every other golfer is queueing at the same instant,
#                 so this is a short race, not a slow drift.
#   16:57-17:05  cancellations are re-released after the 16:30-17:00
#                 housekeeping sweep. Cancellations cluster on the free-cancel
#                 deadline (16:30, two days before play), so Thursday 17:00
#                 surfaces Saturday's slots and Friday 17:00 surfaces Sunday's.
#
# The 3-minute player-entry window adds a trickle right after each release:
# slots held by golfers who then time out return to the pool one by one.
SCHEDULE = [
    # (from_hour, to_hour, interval_seconds, label)
    (0.0, 7.0, 900, "booking system closed (opens 07:00)"),
    (7.0, 9.15, 600, "quiet — slots only move at 16:57 / 09:29"),
    (9.15, 10.0, 30, "unveil of today+7 + late cancels for tomorrow"),
    (10.0, 16.5, 600, "quiet — slots only move at 16:57"),
    (16.5, 17.67, 30, "cancellation re-release (D-2 date is the hot one)"),
    (17.67, 20.0, 600, "evening — late cancels land next 09:29"),
    (20.0, 24.0, 900, "booking system closed"),
]

# The two moments when a date's slot count actually changes:
#   09:29  a newly bookable day appears (today+7), and late cancellations
#          made 16:30-20:00 the previous evening are re-released for
#          tomorrow's play date.
#   16:57  cancellations made 07:00-16:30 today are re-released, for every
#          play date still open to changes. Volume peaks on the D-2 date,
#          because that is when the free-cancel deadline falls.
#
# Everything else changes only by a slow trickle of individual bookings, so
# a 10-minute poll is plenty there.
SHARP_WINDOWS = {
    "unveil": (9.15, 10.0),
    "release": (16.5, 17.67),
}
COLD_INTERVAL = 1800     # a settled date: nothing happens on it
FRESH_INTERVAL = 300     # just unlocked, or its cancellation deadline is today
WARM_INTERVAL = 180      # inside a sharp window, but not the hot date
HOT_INTERVAL = 30        # the date that can actually change right now
MAX_SLOTS_PER_COURSE = 12  # a message lists the first N tee times, then a count
OPEN_HOUR = 7.0          # the booking system opens (backend open_time)
CLOSE_HOUR = 20.0        # and closes (backend close_time)


def _stagger(date: str) -> int:
    """Spread cold polls of different dates apart.

    Without this every date in the window comes due at the same moment and
    the daemon fetches all of them back to back. A few seconds of offset per
    date keeps the request rate flat.
    """
    return (Date.fromisoformat(date).toordinal() % 6) * 20


def date_interval(date: str, now: datetime) -> int:
    """How often this play date needs to be fetched.

    ``date`` is the play date, ``now`` the current clock. Two dates can gain
    slots at a given moment:

    * during the unveil window, tomorrow (late cancellations re-released)
      and today+7 (the day that just became bookable);
    * during the release window, today+2 (the free-cancel deadline falls
      today, so today's cancellations are the biggest batch of the week).

    Outside those windows a date only changes when other golfers book into
    it, which happens mainly while it is fresh — the day it unlocks, when
    everybody rushes in — and on its own cancellation-deadline day. A date
    that is neither is settled and barely needs looking at.
    """
    today = now.date()
    play = Date.fromisoformat(date)
    hour = now.hour + now.minute / 60
    days_out = (play - today).days

    unveil_from, unveil_to = SHARP_WINDOWS["unveil"]
    if unveil_from <= hour < unveil_to:
        hot = (play - timedelta(days=1) == today) or (play - timedelta(days=7) == today)
        return HOT_INTERVAL if hot else WARM_INTERVAL

    release_from, release_to = SHARP_WINDOWS["release"]
    if release_from <= hour < release_to:
        hot = (play - timedelta(days=2) == today)
        return HOT_INTERVAL if hot else WARM_INTERVAL

    if days_out in (7, 2):
        return FRESH_INTERVAL + _stagger(date)
    return COLD_INTERVAL + _stagger(date)

# --------------------------------------------------------------------------
# weekday names (used in messages, so a date is never relative)
# --------------------------------------------------------------------------
WEEKDAY_CN = ["一", "二", "三", "四", "五", "六", "日"]


def _date_text(date: datetime.date) -> str:
    return f"{date.month}月{date.day}日（週{WEEKDAY_CN[date.weekday()]}）"


def _date_label(date: str) -> str:
    """'2026-11-23' -> '11月23日（週一）'.

    A date is always spelled out with its weekday: relative words like
    "明天" mean different days to the reader and to the watcher.
    """
    try:
        return _date_text(Date.fromisoformat(date))
    except ValueError:
        return date


def booking_system_open(now: datetime) -> bool:
    """Is the booking system accepting bookings right now?

    The backend's own config says the day runs 07:00 to 20:00 (``open_time``
    / ``close_time``). Outside that window nothing on the board can change —
    no bookings are taken and no cancellations are released — so polling it
    is pointless traffic.
    """
    hour = now.hour + now.minute / 60
    return OPEN_HOUR <= hour < CLOSE_HOUR


def _poll_delay(now: datetime) -> tuple[int, str]:
    """Seconds until the next poll, based on where we are in the daily rhythm."""
    hour = now.hour + now.minute / 60
    for start, end, interval, label in SCHEDULE:
        if start <= hour < end:
            return interval, label
    # Outside every window: sleep until the next one opens, today or tomorrow.
    starts = [entry[0] for entry in SCHEDULE]
    upcoming = [s for s in starts if s > hour]
    if upcoming:
        target_hour = upcoming[0]
        target = now.replace(
            hour=int(target_hour),
            minute=int(round((target_hour % 1) * 60)),
            second=0,
            microsecond=0,
        )
        return max(60, int((target - now).total_seconds())), "waiting for the next window"
    first = starts[0]
    target = now.replace(
        hour=int(first),
        minute=int(round((first % 1) * 60)),
        second=0,
        microsecond=0,
    ) + timedelta(days=1)
    return max(60, int((target - now).total_seconds())), "waiting for tomorrow's unveil"


def _sharp_window_boundaries() -> tuple[float, float]:
    """The two moments when a date's slot count can actually change."""
    return (
        SHARP_WINDOWS["unveil"][0],
        SHARP_WINDOWS["release"][0],
    )


def next_delay(now: datetime, config: dict[str, Any] | None = None) -> tuple[int, str]:
    """Seconds until the next action.

    The daily rhythm only sets the *shape* of the day; the real deadline is
    per date, because each play date has its own schedule. So the sleep is
    the earliest of:

    * the next per-date poll deadline (the hot date inside a sharp window
      wins — it is the one that can gain slots right now);
    * the start of the next sharp window, so a date never sleeps through
      the moment it could have changed;
    * the global rhythm, as a floor.
    """
    delay, label = _poll_delay(now)
    candidates: list[tuple[float, str]] = [(float(delay), label)]

    # While the booking system is shut, nothing can change: sleep until it
    # opens rather than waking up to fetch a board that cannot move.
    if not booking_system_open(now):
        target = now.replace(
            hour=int(OPEN_HOUR),
            minute=int(round((OPEN_HOUR % 1) * 60)),
            second=0,
            microsecond=0,
        )
        if target <= now:
            target += timedelta(days=1)
        return max(60, int((target - now).total_seconds())), "sleeping until the system opens"

    # Never sleep past a sharp window: that is when dates change.
    for start in _sharp_window_boundaries():
        target = now.replace(
            hour=int(start),
            minute=int(round((start % 1) * 60)),
            second=0,
            microsecond=0,
        )
        if target <= now:
            target += timedelta(days=1)
        candidates.append(((target - now).total_seconds(), f"waiting for the {int(start):02d} window"))

    if config is not None:
        state = load_state()
        polled_at = state.get("polled_at", {})
        today = now.date()
        for date in target_dates(config, today):
            interval = date_interval(date, now)
            last = polled_at.get(date)
            if not last:
                candidates.append((0.0, f"polling {date} (not fetched yet)"))
                continue
            try:
                last_dt = datetime.fromisoformat(last)
            except ValueError:
                last_dt = now
            due = last_dt + timedelta(seconds=interval)
            wait = (due - now).total_seconds()
            if wait <= 0:
                candidates.append((0.0, f"polling {date} (due)"))
            else:
                candidates.append((wait, f"polling {date}"))

    wait, why = min(candidates, key=lambda item: item[0])
    return max(5, int(wait)), why


def cmd_daemon(config: dict[str, Any], dry: bool) -> int:
    """Poll continuously, aligning with the course's release rhythm.

    The daemon never asks the golfer to check anything. It polls the board
    on each date's own schedule and sends a message only when a bookable
    tee time actually appears.
    """
    log("daemon started")
    while True:
        now = datetime.now(HKT)
        try:
            poll(config, dry)
        except Exception as exc:  # noqa: BLE001
            log(f"poll error: {exc}")
        delay, label = next_delay(now, config)
        log(f"next action in {delay}s ({label})")
        try:
            time.sleep(delay)
        except KeyboardInterrupt:
            log("daemon stopped")
            return 0


# --------------------------------------------------------------------------
# main flow
# --------------------------------------------------------------------------
def poll(config: dict[str, Any], dry: bool) -> int:
    now = datetime.now(HKT)
    if not booking_system_open(now):
        # Nothing on the board can change while the system is shut.
        log("booking system closed; not polling")
        return 0
    dates = target_dates(config, now.date())
    if not dates:
        log("no target dates")
        return 0

    # Ask the booking backend which dates it actually accepts right now. A
    # newly unlocked day only appears here around 09:30, so this is the
    # reliable gate — the public board cannot tell us.
    open_now = bookable_dates()
    if open_now:
        not_open = [d for d in dates if d not in open_now]
        if not_open:
            log(f"not yet open for booking: {', '.join(not_open)} (backend opens {open_now[0]}..{open_now[-1]})")
        dates = [d for d in dates if d in open_now] or dates
    else:
        log("bookabledates unavailable; polling the board anyway")

    courses = config.get("courses", list(COURSE_LABELS))
    min_slots = int(config.get("min_slots", 1))
    state = load_state()
    snapshot = state.setdefault("snapshot", {})
    polled_at = state.setdefault("polled_at", {})
    reported = state.setdefault("reported", {})
    pending = state.setdefault("pending", {})

    new_snapshots: dict[str, Any] = {}
    new_reported: dict[str, Any] = {}
    board_updated = ""

    for date in dates:
        # Each date moves at its own pace, so fetch it only when it is due.
        # The hot date (the one that can gain slots right now) is polled every
        # 30s; the rest wait out the quiet hours.
        last = polled_at.get(date)
        if last:
            try:
                elapsed = (now - datetime.fromisoformat(last)).total_seconds()
            except ValueError:
                elapsed = 1e9
            if elapsed < date_interval(date, now):
                continue

        try:
            html, _payload = fetch_board(date)
        except Exception as exc:  # noqa: BLE001
            log(f"{date}: fetch failed: {exc}")
            # Never overwrite a known-good snapshot with a failed fetch.
            if date in snapshot:
                new_snapshots[date] = snapshot[date]
            continue

        board = parse_board(html)
        # A date outside the board's calendar silently renders today's board.
        # Rejecting it keeps another day's slots out of this date's snapshot.
        rendered = board.get("rendered_date", "")
        if rendered and rendered != date:
            log(f"{date}: board rendered {rendered} instead; skipping")
            if date in snapshot:
                new_snapshots[date] = snapshot[date]
            continue
        board_updated = board["last_updated"] or board_updated

        solo_mode = bool(config.get("solo_mode", True))
        if solo_mode:
            # Keep only tee times a lone golfer can actually take: the course
            # rejects a solo booking on a tee time nobody else has booked.
            for course in list(board["courses"]):
                board["courses"][course] = [
                    entry
                    for entry in board["courses"][course]
                    if solo_bookable(entry, solo_mode)
                ]

        current = snapshot_for(board, courses)
        new_snapshots[date] = current
        polled_at[date] = now.isoformat()

        # A slot is news when it is bookable and has more free places than
        # last announced. A date seen for the first time reports everything
        # it has — "there are slots on Wednesday" is the message the golfer
        # wants, not a reason to wait for the count to change.
        fresh, updated_reported = new_slots(
            current, reported.get(date, {}), min_slots
        )
        new_reported[date] = updated_reported
        if fresh:
            log(f"{date}: {len(fresh)} bookable slot(s)")
            merge_pending(pending, date, fresh)
        else:
            open_count = sum(len(v) for v in current.values())
            log(f"{date}: no news ({open_count} bookable tee times)")

    # Only commit the snapshot for dates we actually fetched successfully.
    for date, snap in new_snapshots.items():
        snapshot[date] = snap
    for date, rep in new_reported.items():
        reported[date] = rep
    # Forget dates that have left the booking window.
    for stale in list(snapshot):
        if stale not in dates:
            del snapshot[stale]
    for stale in list(polled_at):
        if stale not in dates:
            del polled_at[stale]
    for stale in list(reported):
        if stale not in dates:
            del reported[stale]
    for stale in list(pending):
        if stale not in dates:
            del pending[stale]
    state["primed"] = True

    # Send one message covering everything found since the last message, but
    # not more often than the cooldown: a burst of cancellations should
    # arrive as one message, not thirty.
    cooldown = int(config.get("alert_cooldown_seconds", 600))
    last_sent = state.get("last_alert_at")
    due = True
    if last_sent and pending:
        try:
            elapsed = (now - datetime.fromisoformat(last_sent)).total_seconds()
        except ValueError:
            elapsed = 1e9
        due = elapsed >= cooldown

    if pending and due:
        message = format_alert(pending, board_updated)
        if dry:
            print(message)
            print()
        else:
            try:
                send_telegram(message)
                state["last_alert_at"] = now.isoformat()
                pending.clear()
            except Exception as exc:  # noqa: BLE001
                log(f"telegram failed: {exc}")
                # Keep the pending slots: they are still news, and the next
                # poll will try again.
    elif pending:
        log(f"{len(pending)} date(s) with pending slots; waiting for the cooldown")

    if dry:
        # A dry run is a rehearsal: it must not write the state file, or the
        # slots it found would be consumed and the live daemon would never
        # report them.
        return 0

    save_state(state)
    return 0


def cmd_report() -> int:
    state = load_state()
    print(json.dumps(state, ensure_ascii=False, indent=2))
    return 0


# --------------------------------------------------------------------------
# on-demand query (used when the user asks in Telegram for a specific date)
# --------------------------------------------------------------------------
RELATIVE_DAYS = {
    "今天": 0, "今日": 0, "today": 0,
    "明天": 1, "明日": 1, "tomorrow": 1,
    "後天": 2, "后天": 2,
    "大后天": 3, "大後天": 3,
}


def resolve_date(text: str | None) -> str:
    """Turn a loose date expression into an ISO date."""
    today = datetime.now(HKT).date()
    if not text:
        return today.isoformat()
    raw = text.strip()
    for word, offset in RELATIVE_DAYS.items():
        if word in raw.lower():
            return (today + timedelta(days=offset)).isoformat()
    cleaned = raw.replace("日", "").replace("號", "").replace("月", "-").replace(" ", "")
    # Parse by hand rather than via strptime: a year-less input makes
    # strptime guess 1900 and emit a warning.
    parts = [p for p in cleaned.split("-") if p]
    try:
        numbers = [int(p) for p in parts]
    except ValueError:
        raise ValueError(f"could not parse date: {text}") from None

    if len(numbers) == 3:  # YYYY-MM-DD
        year, month, day = numbers
    elif len(numbers) == 2:  # MM-DD, current year (roll over if past)
        year = today.year
        month, day = numbers
    elif len(numbers) == 1:  # day only
        year = today.year
        month, day = today.month, numbers[0]
    else:
        raise ValueError(f"could not parse date: {text}")

    try:
        candidate = datetime(year, month, day).date()
    except ValueError:
        raise ValueError(f"could not parse date: {text}") from None
    if len(numbers) < 3 and candidate < today:
        try:
            candidate = candidate.replace(year=year + 1)
        except ValueError:  # 29 Feb in a non-leap year
            candidate = candidate.replace(year=year + 2)
    return candidate.isoformat()


COURSE_ALIASES = {
    "north": "north", "n": "north", "北": "north", "北場": "north",
    "south": "south", "s": "south", "南": "south", "南場": "south",
    "east": "east", "e": "east", "東": "east", "東場": "east",
}


def cmd_query(date_text: str | None, course_text: str | None) -> int:
    """Print availability for one date (and optionally one course)."""
    target = resolve_date(date_text)
    courses = list(COURSE_LABELS)
    if course_text:
        key = COURSE_ALIASES.get(course_text.strip().lower())
        if key is None:
            print(f"unknown course: {course_text}")
            return 2
        courses = [key]

    try:
        html, _payload = fetch_board(target)
    except Exception as exc:  # noqa: BLE001
        log(f"query failed for {target}: {exc}")
        print(f"查詢失敗：{exc}")
        return 2

    board = parse_board(html)
    rendered = board.get("rendered_date", "")
    if rendered and rendered != target:
        print(f"{target} 未開放預訂（最快只能預訂 7 天內嘅日子）。")
        return 0

    solo_mode = bool(load_config().get("solo_mode", True))
    lines = [f"⛳ 滘西洲 {target} 開球時間"]
    any_slot = False
    for course in courses:
        entries = board["courses"].get(course, [])
        usable = [e for e in entries if solo_bookable(e, solo_mode)]
        label = COURSE_LABELS.get(course, course)
        if not usable:
            lines.append(f"{label}: 無位")
            continue
        any_slot = True
        detail = "、".join(f"{e['time']}(剩{e['slots']}位)" for e in usable)
        lines.append(f"{label}: {detail}")
    if not any_slot:
        lines.append("")
        lines.append("（單人訂場：球會唔接受訂完全冇人訂嘅時段）")
    lines.append("")
    lines.append("數據更新: " + (board["last_updated"] or "n/a"))
    lines.append("訂場: " + BOOKING_URL)
    print("\n".join(lines))
    return 0


def cmd_login() -> int:
    acquire_cookie()
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Kau Sai Chau tee-time watcher")
    sub = parser.add_subparsers(dest="command")
    check = sub.add_parser("check", help="poll the board and alert on new availability")
    check.add_argument("--dry", action="store_true", help="print instead of sending")
    daemon = sub.add_parser("daemon", help="poll continuously on the release schedule")
    daemon.add_argument("--dry", action="store_true", help="print instead of sending")
    sub.add_parser("report", help="print the stored snapshot")
    sub.add_parser("login", help="refresh the Cloudflare cookie")
    sub.add_parser("schedule", help="show today's polling rhythm")
    sub.add_parser("watch", help="show which dates are watched and how often")
    query = sub.add_parser("query", help="show availability for one date (on demand)")
    query.add_argument("--date", help="date to check (e.g. 2026-11-20, 11-20, or 20)")
    query.add_argument("--course", help="restrict to one course: north / south / east")

    args = parser.parse_args()
    command = args.command or "check"
    config = load_config()

    try:
        if command == "check":
            return poll(config, getattr(args, "dry", False))
        if command == "daemon":
            return cmd_daemon(config, getattr(args, "dry", False))
        if command == "report":
            return cmd_report()
        if command == "login":
            return cmd_login()
        if command == "query":
            return cmd_query(args.date, args.course)
        if command == "schedule":
            now = datetime.now(HKT)
            delay, label = next_delay(now, config)
            print(f"now: {now:%Y-%m-%d %H:%M:%S %Z}")
            print(f"next action: in {delay}s ({label})")
            for start, end, interval, name in SCHEDULE:
                print(f"  {int(start):02d}:{int(round((start % 1) * 60)):02d}"
                      f"-{int(end):02d}:{int(round((end % 1) * 60)):02d}"
                      f"  every {interval}s  — {name}")
            return 0
        if command == "watch":
            today = datetime.now(HKT).date()
            dates = target_dates(config, today)
            print(f"監察緊 {len(dates)} 個日期（訂場開放窗口：明天至 {today + timedelta(days=7)}）")
            for date in dates:
                interval = date_interval(date, datetime.now(HKT))
                print(f"  {date}  每 {interval}s 查一次")
            print()
            print("有位先通知，唔會每日叫你檢查。")
            return 0
    except Exception as exc:  # noqa: BLE001
        log(f"error: {exc}")
        return 2
    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
