# 航班票價觀察：設計藍圖 (Flight fare watch — design blueprint)

> 簡體版：[航班票價觀察：設計藍圖 (Flight fare watch — design blueprint)](https://github.com/j3ffyang/ai-thoughts/blob/main/docs/261214-flight-fare-watch-design-zh-hans.md)

**原文：** [261214-flight-fare-watch-design.md](https://github.com/j3ffyang/ai-thoughts/blob/main/docs/261214-flight-fare-watch-design.md)

**技能：** [GitHub 上的原始碼](https://github.com/j3ffyang/ai-thoughts/tree/main/.opencode/skills/flight-fare-watch) · [ClawHub](https://clawhub.ai/j3ffyang/skills/flight-fare-watch)

![藍圖風格資訊圖：航班票價觀察流水線——從 args 到 exit 的九個階段，四個票價來源匯入掃描，本地歷史儲存，三種永不混同的結果，以及退出碼](../imgs/261214-flight-fare-watch.png)

這一頁是 `flight-fare-watch` 的構建藍圖。藍圖復現的是當前行為，不邀請變體。下面每一個階段、字串、單位、排序規則和決勝規則都來自 `scripts/watch.py`。第 5 節的來源觀察是例外：它們來自 `reference/sources.md`。

貫穿每一個決定的原則：一次失敗的讀取、一個被過濾掉的日期、一張便宜的票價，三者絕不能長得一樣。

## 如何讀這一頁

- **error**：拒絕執行。把 `error: <reason>` 列印到 stderr，不發出任何查詢，退出 `4`。
- **warn**：繼續。把 `warn: <reason>` 列印到 stderr，丟棄被點名的來源。
- 各節按執行順序排列。虛擬碼塊與語言無關。

## 請求假設

當請求含糊時，智慧體使用這些假設。它們是呼叫點的決定，不是過濾器：工具仍然只應用它收到的引數。

- 一位成人。
- 經濟艙。
- 單程。
- 美元。
- 最多一次經停。
- 24 小時以內的行程；只有當這個上限是某個日期沒有任何票價的唯一原因時，才放寬它。
- 一個不帶年份的日期指最近的一次未來日期：「2 月 25 日」在 2026 年 12 月 16 日說出，指 `2027-02-25`。

## 0. 不變數 (invariants)

任何重實現都必須保留這五條。

1. 過濾器在抓取之後執行。硬性限制從不推給來源；抓取可以要求頁大小或排序方式，限制在抓取之後應用。
2. 報告把失敗的讀取標成失敗的讀取。它絕不把一次失敗的讀取呈現為空市場。
3. 一次比較只使用一種貨幣、一個艙位、一個人數。
4. 歷史只能追加。被丟棄的報價絕不進入歷史。
5. 工具不訂票，也不安排定時執行。

## 1. 模組地圖

| 路徑 | 作用 |
| --- | --- |
| `scripts/watch.py` | 整個工具：CLI、介面卡 (adapter)、過濾器、歷史、報告 |
| `reference/airlines.json` | 航空公司名稱到 IATA 程式碼的資料，42 條 |
| `reference/sources.md` | 第 5 節背後的實測記錄 |
| `scripts/requirements.txt` | `fast-flights`、`typing_extensions` |
| `scripts/requirements-booking.txt` | `playwright` |
| `scripts/check_flight_fare_watch_doc.py` | 第 14 節的文件檢查；它位於倉庫的 `scripts/`，在技能目錄之外 |

## 2. 流水線 (pipeline)

九個階段按這個順序執行。每個階段消費上一階段的輸出；報價列表是掃描與過濾器之間的交接物。

```
args -> validate -> pairs -> scan sources -> filters
     -> history append -> trend -> render -> exit code
```

## 3. 階段契約 (contracts)

### 3.1 解析引數

把 CLI 讀進一個名稱空間。應用這些預設值。

| 引數 | 型別 | 預設值 | 含義 |
| --- | --- | --- | --- |
| `--from`, `--to` | string | 必填 | IATA 機場或城市程式碼 |
| `--start` | string | 必填 | 第一個允許的出發日期，`YYYY-MM-DD` |
| `--days` | int | 3 | 出發視窗寬度 |
| `--trip` | string | one-way | `one-way` 或 `round-trip` |
| `--return-days` | int | none | 返程視窗寬度 |
| `--min-return-days` | int | 1 | 返程前的最小間隔天數 |
| `--airlines` | string | none | 首選航空公司，逗號分隔，程式碼或名稱 |
| `--only-airlines` | flag | off | 把 `--airlines` 變成硬過濾 |
| `--max-stops` | int | 1 | 經停上限，`0` 只允許直飛，`-1` 不限 |
| `--max-duration` | float | 24 | 小時上限，`-1` 不限 |
| `--cabin` | string | economy | `economy`、`premium-economy`、`business`、`first` |
| `--pax` | int | 1 | 成人乘客數 |
| `--currency` | string | USD | ISO 貨幣程式碼，轉大寫，從不換算 |
| `--source` | string | google | `google`、`booking`、`duffel`、`travelpayouts`、`auto` |
| `--data-dir` | string | ~/.local/share/flight-watch | 歷史位置 |
| `--from-city`, `--to-city` | string | none | 覆蓋來源城市名的顯示標籤 |
| `--target` | float | none | 標記等於或低於此價格的票價 |
| `--json` | flag | off | 機器可讀輸出 |
| `--spacing` | float | 3.0 | 兩次查詢之間的秒數 |
| `--retries` | int | 2 | 每個失敗日期的額外重試次數 |
| `--proxy` | string | none | Google 介面卡的代理 |
| `--browser-path` | string | none | Booking 介面卡的 Chromium 二進位制 |
| `--booking-warm` | int | 4000 | 預熱 Booking 會話的毫秒數 |

### 3.2 校驗

把 `--from` 和 `--to` 轉大寫並去掉首尾空白。收集所有失敗，然後如果列表非空就停止。無法解析的 `--start` 會在那一點結束收集。

| 條件 | 訊息 |
| --- | --- |
| 程式碼不是三個字母 | `error: --from must be a three letter IATA code, got 'XX'` |
| 兩個程式碼相同 | `error: --from and --to are the same airport` |
| 開始日期無法解析 | `error: --start must be YYYY-MM-DD, got '...'` |
| 開始日期已過 | `error: --start 2020-01-01 is in the past` |
| 天數小於一 | `error: --days must be at least 1` |
| 人數小於一 | `error: --pax must be at least 1` |
| 返程天數小於一 | `error: --return-days must be at least 1` |
| 間隔超過返程視窗 | `error: --min-return-days is larger than --return-days` |
| 經停上限小於 -1 | `error: --max-stops must be -1, 0, or more` |
| 小時上限無效 | `error: --max-duration must be -1 or more than 0 hours` |
| 硬航空公司過濾卻沒有航空公司 | `error: --only-airlines needs --airlines` |
| 貨幣不是三個字母 | `error: --currency must be a three letter code, got '...'` |
| 未知來源名 | `error: unknown --source foo; known: google, duffel, travelpayouts, booking` |
| 沒有可用來源 | `error: no usable source: travelpayouts, duffel` |
| 點名的來源缺少前提 | `warn: source duffel skipped, set DUFFEL_TOKEN` |

往返但沒給 `--return-days` 時，複製 `--days`。把 `--airlines` 解析成匹配 token，見第 7 節。

來源選擇：

```
names = split(opts.source) ; if names == ["auto"]: names = every adapter that is available
if any name is unknown: error
usable = adapters whose needs are met
if source != "auto": warn for each unavailable named source
if usable is empty: error ; else sources = usable
```

### 3.3 構建 pair

```
departures = start + i, for i in 0 .. days-1
one-way:     one pair (departure, none) per departure
round-trip:  for each departure, for n in 0 .. return-days-1:
                 (departure, departure + min-return-days + n)
```

每次執行的查詢數 = pair 數 × 來源數。

### 3.4 掃描

```
for pair in pairs:
    for source in sources:
        if not first query: sleep(spacing)
        scan = try_scan(source, pair)
```

`try_scan`：

```
attempts = retries + 1
for attempt in 0 .. attempts-1:
    scan = adapter.scan(pair)
    if scan.offers or not scan.error: return scan
    if more attempts: sleep(spacing * (attempt + 1))
return last scan
```

一次掃描從不拋異常。缺少依賴、缺少 token 或網路失敗都會變成 `Scan.error`。

### 3.5 過濾器

把第 8 節應用到攤平的報價上。記錄被丟棄的數量。保留的列表同時餵給歷史和報告。

### 3.6 持久化 (persist)

`run_id` 是 UTC `%Y%m%dT%H%M%SZ`。以追加模式開啟 `<data-dir>/runs.jsonl`，寫入這次執行的記錄：

- 掃描沒有任何報價時，寫一條帶 `status : failed` 和 `error` 的失敗記錄
- 否則為每一條保留下來的報價寫一條帶 `status : ok` 的記錄

`--data-dir` 不存在時建立它。在追加之前載入歷史，這樣當前這次執行永遠不會進入自己的基線 (baseline)。

### 3.7 趨勢

從更早的執行中計算每個 pair 的中位數 (median)，見第 9 節。這個值只餵給 `vs median` 列。

### 3.8 渲染

構建文本報告。使用者傳 `--json` 時改為構建 JSON 載荷。排序規則在第 12 節。

### 3.9 退出

```
if no offer survived the filters:  3
elif any scan had no offers:       2
else:                              0
```

拒絕性檢查會更早返回 `4`，並跳過上面所有階段。

## 4. 資料契約

| `Offer` 欄位 | 型別 | 單位 |
| --- | --- | --- |
| `source` | str | 介面卡名稱 |
| `price` | float or None | 整數貨幣單位，含稅 |
| `currency` | str | 來源給出的 ISO 程式碼 |
| `airlines` | list of str | IATA 程式碼，大寫 |
| `airline_names` | list of str | 來源給出的名稱 |
| `airline_map` | dict | 程式碼到名稱，用於圖例 |
| `stops` | int or None | 經停次數 |
| `stop_codes` | list of str | 每個方向的轉機機場 |
| `duration_min` | int or None | 飛行時間，不含中轉 |
| `elapsed_min` | int or None | 總時間，含中轉，僅 Booking |
| `depart_date` | str | 請求的 `YYYY-MM-DD` |
| `return_date` | str or None | 請求的 `YYYY-MM-DD` |
| `legs` | list of `Leg` | 有序航段 |
| `bookable` | bool | 僅即時報價為 true |
| `note` | str | 來源注意事項 |
| `link` | str | 搜尋或預訂連結，可為空 |
| `origin_city` | str | 拉丁字母城市名，可為空 |
| `destination_city` | str | 拉丁字母城市名，可為空 |

| `Leg` 欄位 | 型別 | 單位 |
| --- | --- | --- |
| `origin` | str | IATA 程式碼 |
| `destination` | str | IATA 程式碼 |
| `depart` | str | 本地 `YYYY-MM-DD HH:MM` |
| `arrive` | str | 本地 `YYYY-MM-DD HH:MM` |
| `carrier` | str | IATA 程式碼，可為空 |
| `flight_number` | str | 不含承運人字首的航班號 |

| `Scan` 欄位 | 型別 | 含義 |
| --- | --- | --- |
| `depart_date` | str | 讀取的 pair |
| `return_date` | str or None | 讀取的 pair |
| `source` | str | 介面卡名稱 |
| `offers` | list of `Offer` | 失敗讀取時為空 |
| `error` | str or None | `offers` 為空時的原因 |

## 5. 來源契約

每個介面卡要麼填 `offers`，要麼設定 `error`。它們都不拋異常。

### Google Flights

```
q = create_query(
      flights=[FlightQuery(date, from, to) per leg],
      trip=trip, seat=cabin, passengers=Passengers(adults=pax), currency=currency)
results = get_flights(q, proxy=proxy)
```

- 絕不把 `max_stops` 傳進查詢。測試中，查詢帶上 `max_stops` 時，解析器在每個日期都返回 `IndexError`。
- `price` 來自 `Flights.price`。
- `airlines` 是名稱。用 `metadata.airlines` 的配對把名稱對映成程式碼。
- 航段來自 `Flights.flights`：`from_airport.code`、`to_airport.code`、`departure`、`arrival`、以分鐘計的 `duration`。
- 飛行時間是各航段時長之和。總時間保持 `None`。
- 失敗文本：`FlightsNotFound` 或 `errorHasStatus` 頁面讀作 "no readable result page for this date (near-term layout or blocked)"。缺少 script 塊讀作 "page returned without a readable result block (retry later)"。

### Booking.com

- 端點：`https://flights.booking.com/api/flights/`。
- 先預熱會話：在瀏覽器裡加載 `https://www.booking.com/flights/index.en-us.html`，等待 `--booking-warm` 毫秒，然後用同一個上下文呼叫 API。
- 冷的 API 呼叫返回 `403`。預熱後的呼叫返回 `200` 和 JSON。
- 引數：`type`（`ONEWAY` 或 `ROUNDTRIP`）、`cabinClass`（`ECONOMY`、`PREMIUM_ECONOMY`、`BUSINESS`、`FIRST`）、`adults`、`depart`、`return`、`from`、`to`、`currency`、`locale=en-us`、`sort=CHEAPEST`。
- 價格：`priceBreakdown.total`，proto3 money。
- 航段：`segments[].legs[]`。飛行時間是各航段 `totalTime` 之和。總時間是各 segment `totalTime` 之和。兩者都以秒計。
- 承運人：`legs[].flightInfo.carrierInfo.marketingCarrier`。名稱來自 `carriersData[]`。
- 城市名：`departureAirport.cityName` 和 `arrivalAirport.cityName`，只在拉丁字母時保留。
- 連結：`https://flights.booking.com/flights/{from}-{to}/` 加上同樣的查詢串。
- 非 200 的應答把 `error` 設為 `booking API HTTP <status>`。
- 這個 API 只返回它最便宜的十五個報價。
- 會話在最後一次查詢後關閉，即使某次查詢失敗。
- Chromium 查詢順序：`--browser-path`、`BOOKING_CHROMIUM`、`/usr/bin/chromium`、`/usr/bin/chromium-browser`、`/usr/bin/google-chrome-stable`、`/usr/bin/google-chrome`，最後是 Playwright 自帶的瀏覽器。

### Duffel

- 端點：`https://api.duffel.com/air/offer_requests?return_offers=true`。
- 請求頭：`Authorization: Bearer $DUFFEL_TOKEN`、`Duffel-Version: v2`。
- 請求體：`data.slices[]`，含 `origin`、`destination`、`departure_date`，以及型別為 adult 的 `data.passengers[]` 和 `data.cabin_class`。
- 價格：`offers[].total_amount` 與 `total_currency`。
- 航段：`slices[].segments[]`，承運人來自 `marketing_carrier.iata_code`，名稱來自 `owner.name`。
- 時長：`segments[].duration`，ISO-8601 格式，例如 `PT4H20M`。
- 報價可預訂，並帶有過期時間。

### Travelpayouts

- 端點：`https://api.travelpayouts.com/aviasales/v3/prices_for_dates`。
- 引數：`origin`、`destination`、`departure_at`（`YYYY-MM`）、`return_at`、`one_way`、小寫的 `currency`、`sorting=price`、`limit=30`、`token`。
- 只有當 `departure_at` 以請求日期開頭時才保留該行。
- 價格：`price`。經停：`transfers`。航空公司：`airline`。時長未知。
- Travelpayouts 提供的是快取價格。工具從不把這些報價標為可預訂。

## 6. 歸一化 (normalisation)

| 規則 | 細節 |
| --- | --- |
| proto3 money | `units + nanos / 1e9` |
| Booking 時間 | 秒，除以 60 得分鐘 |
| ISO-8601 時長 | 解析 `P{d}D`、`T{h}H`、`{m}M`，缺失部分記零 |
| 航空公司程式碼 | 轉大寫，由介面卡後設資料從名稱對映 |
| 經停程式碼 | 每個方向除最後一段外，各航段的到達機場 |
| 往返經停 | 折返點不算經停 |
| 城市名 | 只保留拉丁字母，除非顯示引數覆蓋 |
| 中轉時間 | `elapsed_min - duration_min`，大於 59 時顯示 |

## 7. 航空公司匹配

每個名稱在啟動時解析一次。

```
if token is two letters:                    code = upper(token)
elif token.lower() in aliases:              code = aliases[token.lower()]
else:                                       fragment = token.lower()
```

程式碼 token 在報價帶有該程式碼時匹配。片段 token 在報價名稱或程式碼中以子串匹配，大小寫不敏感。

別名資料在 `reference/airlines.json`，42 條，名稱到程式碼。例如 `jal` 到 `JL`、`air china` 到 `CA`、`united` 到 `UA`。檔案缺失時表為空，片段仍然能匹配。

偏好是軟的。報告給出整體最便宜的票價，以及每個點名航空公司的最便宜票價，並給出兩者之間的溢價。`--only-airlines` 把偏好變成過濾器。

## 8. 硬過濾器

| 過濾器 | 何時丟棄報價 |
| --- | --- |
| `--max-stops 0` | 行程有任何經停 |
| `--max-stops N` | 經停數超過 N |
| `--max-stops -1` | 從不 |
| `--max-duration H` | 總時間，或總時間未知時的飛行時間，超過 H 小時 |
| `--max-duration -1` | 從不 |
| `--only-airlines` | 沒有任何航空公司匹配點名的航空公司 |

只有 Booking 報告總時間。Google 報告飛行時間，所以小時上限在那裡實際更寬鬆。經停數或時長未知的報價會被保留：上限只丟棄它能比較的值。

## 9. 中位數

```
select earlier records where
    route, trip, cabin, pax, currency match
    max_stops and max_duration match
    depart_date matches, and return_date matches
group by run_id, take each run's cheapest price
if fewer than 3 groups: no baseline
else: median of the group minima
```

`vs median` 是 `(price / median - 1) * 100`，格式化為 `+0%`。當前這次執行永遠不會加入基線。

## 10. 狀態

| 狀態 | 條件 | 含義 |
| --- | --- | --- |
| 一個價格 | 至少一條報價存活 | 真實票價 |
| `NOT RETRIEVED` | 來源沒有返回報價 | 失敗的讀取 |
| `FILTERED` | 報價到了，但全都違反某個限制 | 限制清空了這個日期 |

`FILTERED` 和 `NOT RETRIEVED` 絕不能共用同一個標籤。

## 11. 退出碼

| 碼 | 條件 |
| --- | --- |
| `0` | 每次掃描都返回了報價，且至少一條通過了過濾器 |
| `2` | 至少一次掃描沒有返回報價，且至少一條報價存活 |
| `3` | 沒有任何報價通過過濾器 |
| `4` | 拒絕性檢查失敗，或沒有可用來源 |

## 12. 輸出契約

### 控制台佈局

列，按順序，頻寬度。

| 列 | 寬度 | 格式 |
| --- | --- | --- |
| `date` | 12 | 左對齊 |
| `return` | 12 | 左對齊，單程時為 `-` |
| `price` | 9 | 右對齊，零位小數 |
| `airline` | 16 | 左對齊，程式碼用逗號連線，截斷 |
| `stops` | 14 | 右對齊，`count CODE/CODE` |
| `dur` | 7 | 右對齊，`NhMM` 飛行時間 |
| `lay` | 7 | 右對齊，`NhMM`，未知時 `-` |
| `vs median` | 10 | 右對齊，百分比或 `no baseline` |
| `source` | 13 | 左對齊 |

塊，按這個順序，每個只在條件成立時出現：

```
header line     route codes, optional city names, trip, cabin, pax, currency
table           one row per pair, pairs sorted by (departure, return)
airlines        code to name, order of first appearance among the best offers
filters removed count and the active limits, when at least one offer was dropped
by source       sorted source names, cheapest per pair, more than one source only
preferred       one line per named airline, premium against the overall cheapest
target          offers at or below --target, sorted by price, first five
book            one link per pair, from an offer that carries one
disclaimer      Prices are indicative until checkout. Bags, seats and card fees are added by the seller.
```

報告之後，如果有掃描失敗，列印失敗列表。然後列印一行摘要，包含報價數、查詢數和歷史路徑。

### `--json`

| 鍵 | 內容 |
| --- | --- |
| `run_id` | UTC 執行時間戳 |
| `query` | 出發地、目的地、行程、艙位、人數、貨幣、來源、pair |
| `offers` | 按出發日期再按價格排序的報價記錄 |
| `not_retrieved` | 每次失敗掃描一條，帶錯誤 |
| `filtered_out` | 被丟棄報價的數量 |

輸出到 stdout，兩空格縮排。

### `runs.jsonl`

一條報價記錄包含每個 `Offer` 欄位，加上派生出的 `signature`、`run_id`、`origin`、`destination`、`trip`、`cabin`、`pax`、`max_stops`、`max_duration`、`status`。

`signature` 是一個穩定的身份字串，由來源、兩個日期、排序後的航空公司程式碼、經停數和第一段出發時間構成。工具儲存它用於外部去重，自己從不讀回。

一條失敗記錄包含 `run_id`、航線、pair、`source`、兩個限制、`currency`、`status : failed`、`error`。

這個檔案是工具唯一的記憶。它在過濾器之後寫入，所以被丟棄的報價永遠到不了這裡；它在當前執行追加之前讀取，所以一次執行永遠不會設定自己的基線。失敗記錄沒有價格，這讓一次故障留在中位數之外；一個所有報價都被過濾掉的日期根本不寫記錄，所以它貢獻的是「沒有」，而不是零。沒有東西會修剪這個檔案：刪除它是重置基線的唯一辦法，而中位數本身從不出現在 `--json` 裡。

## 13. 有意的非目標

不做貨幣換算。不訂票。不自我排程。不為失敗的日期猜價格。

## 14. 驗證

```sh
python3 scripts/check_flight_fare_watch_doc.py
```

這個檢查解析程式碼。當本頁的某個引數、欄位、端點、別名、輸出鍵或退出值與程式碼不再匹配時，它會失敗。CI 在觸及本頁、技能或檢查器的 push 和 pull request 上執行它。

它比較名稱和值，不比較行為：它能看出欄位存在，看不出處理它的階段做得對不對。這裡關於行為的斷言是靠人工對照程式碼檢查的。

btw, i use arch
