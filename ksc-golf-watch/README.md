# 滘西洲高爾夫球場 Tee Time 監察

自動檢查賽馬會滘西洲公眾高爾夫球場的週末開球時間，一有球位放出的即用 Telegram 通知。

## 點解要做

滘西洲係香港唯一公眾高爾夫球場，週末球位極搶手。球會訂場政策寫明：

- **最早 7 天前可訂**（想星期日打，最早上一個星期日就要訂）
- 平日 9:30 開放訂場，但**新一日的球位要 7 天前先解鎖**
- **當日 7:00–16:30 接到的取消，17:00 重新發放**；16:30–20:00 接到的取消，**翌日 9:30 發放**
- 訂場情況表每 2 分鐘更新一次（09:35–20:00）

所以「有位」只會喺兩個窗口出現：**朝早 9:30**（新一日解鎖 + 昨晚嘅取消釋放）同**下午 5:00**（當日取消釋放）。呢個監察就對住呢兩個窗口去查。

## 技術方案

### 1. 點樣查：真 Chrome + 頁內 fetch

`kscgolf.org.hk` 掛咗 Cloudflare Turnstile，實測：

| 方法 | 結果 |
| --- | --- |
| `curl` / `web_extract` | 403 |
| headless Chrome | 403（`HeadlessChrome` UA 被識別）|
| **真 Chrome（有頭，Xvfb 顯示）** | **通過** |

所以方案係：**Xvfb 上開真 Google Chrome**，攞到 Cloudflare 放行嘅瀏覽器 session，之後喺**頁面內 `fetch()`** 拉每一日嘅資料。

呢個做法比「抄 cookie 出嚟用 requests」更穩：

- 頁面 session 一直有效，唔會因為 cookie 過期而 403
- 每個日期只需一次 CDP 往返，約 1 秒（而唔係重新載入成頁）
- `requests` + cookie 仍然保留做 fallback，cookie 死咗會自動用 Chrome 重新攞

### 2. 點解析余位

余位唔係靠文字，係靠 CSS class（文字一樣係 `X`）：

- `status-a` → 綠色 `rgb(0,105,68)` = **可供預訂**
- `status-r` → 紅色 `rgb(220,54,49)` = **已訂**

每個球場（北場 / 南場 / 東場）有一張時間表同一張格仔表，**逐行對應**。每行 4 格 = 該開球時間 4 個球員位置，格仔有幾多格綠色就代表仲有幾多個位。南場中間有一行「九洞」分隔行，唔對應時間，要跳過。

呢個 parser 已經用**瀏覽器 DOM 同 HTML 解析器逐格對比驗證過，結果完全一致**。

日期用 `?d=YYYY-MM-DD` 切換。⚠️ 注意：日期唔喺日曆範圍內時，頁面會**靜靜哋回落顯示今日**，唔會出錯 —— 所以程式會核對實際渲染嘅日期，唔啱就唔採用。

### 3. 幾時查，查邊日

查邊日按星期決定（`target_dates()`）：

| 星期 | 查嘅日子 | 原因 |
| --- | --- | --- |
| 一至三 | 今個週末（Sat + Sun） | 仲可以訂，等人取消 |
| **四、五** | **今個週末（Sat + Sun）** | 打完前最後機會 |
| **六** | **下個星期六** | 下週六的球位今朝 09:30 先解鎖 |
| **日** | **下個星期六 + 日** | 同上 |

關鍵係「提前 7 天可訂」：**星期六的球位，就係上一個星期六朝早 09:30 解鎖**。所以星期六朝早要查下星期六，唔係查今個週末。

輪詢頻率：

| 時間 | 頻率 | 原因 |
| --- | --- | --- |
| 09:00–11:00 | 每 2 分鐘 | 新一日球位解鎖 + 昨晚取消釋放 |
| 11:00–16:00 | 每 5 分鐘 | 平峰 |
| 16:00–18:00 | 每 2 分鐘 | 當日 17:00 取消釋放 |
| 18:00–21:00 | 每 5 分鐘 | 收尾 |
| 21:00–09:00 | 休眠至朝早 9:25 | 夜間冇變化 |

公眾假期當週末處理，`config.json` 的 `holidays` 已填 2027 年政府公報日期。

### 4. 單人訂場

球會政策：*「基於安全理由，單人球員將不獲接受預訂一個未有其他球員預訂的打球時間」*。

即係話**冇人訂過嘅時段，單人訂唔到**。所以程式會過濾：只保留「至少有 1 個位已經有人訂 + 至少有 1 個空位」嘅時段。

實測效果（11/16 南場）：
- `15:09、15:18、15:27`（4 位全空、0 人已訂）→ **過濾走**，單人訂唔到
- `08:06、14:42`（3 人已訂、1 個空位）→ **保留**，可以直接落單

另外你差點 16，東場/北場週末要求 30 或以下、南場 54 以下，三個場都合資格。

## 使用

```bash
cd ~/hermes/ksc-golf-watch

.venv/bin/python ksc_watch.py check          # 查一次，有新球位就發 Telegram
.venv/bin/python ksc_watch.py check --dry    # 只顯示唔發
.venv/bin/python ksc_watch.py daemon         # 常駐監察（systemd 跑緊呢個）
.venv/bin/python ksc_watch.py report         #睇現有快照
.venv/bin/python ksc_watch.py login          # 強制重攞 Cloudflare cookie
.venv/bin/python ksc_watch.py schedule        # 睇今日輪詢節奏
.venv/bin/python ksc_watch.py reminders       # 睇未來幾日嘅提醒計劃

# 人工查指定日子／球場（唔會影響自動提醒）
.venv/bin/python ksc_watch.py query --date 2026-11-20 --course east
.venv/bin/python ksc_watch.py query --date 明天
.venv/bin/python ksc_watch.py query
```

`--date` 支援 `2026-11-20`、`11-20`、`20日`、`11月20日`、`明天`、`後天`。
`--course` 支援 `north`/`south`/`east` 或 `北`/`南`/`東`。

## 預約提醒

每日兩條提醒，每條都綁定一個具體嘅釋放時刻，唔係固定時間發訊息。

| 時間 | 事件 | 幾時先發 |
| --- | --- | --- |
| 09:05 | 09:29 開放新球位 | 今日+7 係週末日（即今日係六或日） |
| 16:40 | 今晚 16:57 取消位重發 | 今日+2 係週末日（即今日係四或五） |

提醒會講明**邊一日**會放號，因為冇呢句你唔知應唔應該留意。

- **六日 09:05** → 下星期六開放新球位
- **四日 16:40** → 今晚 16:57 星期六嘅取消位重發
- **五日 16:40** → 今晚 16:57 星期日嘅取消位重發
- 星期一到三冇截止日驅動嘅高峰，所以唔發晚上提醒（零散回流由即時通知覆蓋）

daemon 會準時喺 09:05:00 同 16:40:00 醒嚟發訊息，唔會被輪詢間隔跳過。發過嘅記錄喺 `state/availability.json` 嘅 `reminders_sent`，每日每條只發一次；如果 daemon 瞓過咗個時段超過 20 分鐘，就唔會發過期提醒。

`config.json` 加 `"reminders": false` 就關閉。

## Telegram 人工查詢

你可以直接喺 Telegram 問，例如：

- 「查明天的 available tee time」
- 「11月20日 東場的 tee time」
- 「下星期六有冇位」

Bot 收到會自動行 `ksc_watch.py query` 然後覆返結果。呢條路徑**唔會**改動自動提醒嘅快照，所以人工查詢唔會漏報或者重複報。

## 設定 `config.json`

```json
{
  "watch_weekend": true,          // 監察星期六、日
  "watch_weekdays": false,        // 平日要唔要
  "extra_dates": [],              // 指定日期（填咗就取代上面）
  "holidays": [],                 // 公眾假期（有同週末一樣難訂）
  "courses": ["north","south","east"],
  "min_slots": 1,                 // 至少幾多個位先通知（4 人 tee time 可設 4）
  "baseline_on_first_run": true
}
```

## 服務管理

```bash
systemctl --user status  ksc-golf-watch.service
systemctl --user restart ksc-golf-watch.service
systemctl --user stop    ksc-golf-watch.service
journalctl --user -u ksc-golf-watch.service -f
```

開機自啟已 enable（`systemctl --user enable`）。依賴 `systemd --user` + linger。

## 通知行為

- 只喺**新出現**嘅余位先通知，同一個位唔會重複報告
- 首次啟動只記錄基線，唔會把存量余位一次過轟出嚟
- 抓取失敗**唔會**覆蓋上一個已知快照（避免將錯誤當成「全部已訂」）
- 訊息會註明「僅供參考」—— 落訂要自己入 `https://booking.kscgolf.org.hk/login` 搶，監察**唔會**代你落訂

## 檔案

```
ksc_watch.py       主程式
config.json        設定
state/
  availability.json  上次快照 + 通知去重
  cookie.json        Cloudflare cookie
  chrome-profile/    Chrome 持久 profile
  watch.log          執行紀錄
```

## 已知限制

- 監察嘅係公開嘅「預訂打球情況」表，球會自己都寫明**僅供參考**，同實際訂場系統可能有 1–2 分鐘差距
- 週末東場 / 北場要求差點 30 或以下；南場 54 以下。呢個係落訂時嘅資格要求，監察層面唔會過濾
- 一球手唔可以訂一個完全冇人預訂嘅時段（安全理由），即係要 2 個位先落得到訂
