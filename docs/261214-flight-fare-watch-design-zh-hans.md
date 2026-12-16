# 航班票价观察：设计蓝图 (Flight fare watch — design blueprint)

> 繁体版：[航班票价观察：设计蓝图 (Flight fare watch — design blueprint)](https://github.com/j3ffyang/ai-thoughts/blob/main/docs/261214-flight-fare-watch-design-zh-hant.md)

**原文：** [261214-flight-fare-watch-design.md](https://github.com/j3ffyang/ai-thoughts/blob/main/docs/261214-flight-fare-watch-design.md)

**技能：** [GitHub 上的源码](https://github.com/j3ffyang/ai-thoughts/tree/main/.opencode/skills/flight-fare-watch) · [ClawHub](https://clawhub.ai/j3ffyang/skills/flight-fare-watch)

![蓝图风格信息图：航班票价观察流水线——从 args 到 exit 的九个阶段，四个票价来源汇入扫描，本地历史存储，三种永不混同的结果，以及退出码](../imgs/261214-flight-fare-watch.png)

这一页是 `flight-fare-watch` 的构建蓝图。蓝图复现的是当前行为，不邀请变体。下面每一个阶段、字符串、单位、排序规则和决胜规则都来自 `scripts/watch.py`。第 5 节的来源观察是例外：它们来自 `reference/sources.md`。

贯穿每一个决定的原则：一次失败的读取、一个被过滤掉的日期、一张便宜的票价，三者绝不能长得一样。

## 如何读这一页

- **error**：拒绝运行。把 `error: <reason>` 打印到 stderr，不发出任何查询，退出 `4`。
- **warn**：继续。把 `warn: <reason>` 打印到 stderr，丢弃被点名的来源。
- 各节按执行顺序排列。伪代码块与语言无关。

## 请求假设

当请求含糊时，智能体使用这些假设。它们是调用点的决定，不是过滤器：工具仍然只应用它收到的参数。

- 一位成人。
- 经济舱。
- 单程。
- 美元。
- 最多一次经停。
- 24 小时以内的行程；只有当这个上限是某个日期没有任何票价的唯一原因时，才放宽它。
- 一个不带年份的日期指最近的一次未来日期：「2 月 25 日」在 2026 年 12 月 16 日说出，指 `2027-02-25`。

## 0. 不变量 (invariants)

任何重实现都必须保留这五条。

1. 过滤器在抓取之后运行。硬性限制从不推给来源；抓取可以要求页大小或排序方式，限制在抓取之后应用。
2. 报告把失败的读取标成失败的读取。它绝不把一次失败的读取呈现为空市场。
3. 一次比较只使用一种货币、一个舱位、一个人数。
4. 历史只能追加。被丢弃的报价绝不进入历史。
5. 工具不订票，也不安排定时运行。

## 1. 模块地图

| 路径 | 作用 |
| --- | --- |
| `scripts/watch.py` | 整个工具：CLI、适配器 (adapter)、过滤器、历史、报告 |
| `reference/airlines.json` | 航空公司名称到 IATA 代码的数据，42 条 |
| `reference/sources.md` | 第 5 节背后的实测记录 |
| `scripts/requirements.txt` | `fast-flights`、`typing_extensions` |
| `scripts/requirements-booking.txt` | `playwright` |
| `scripts/check_flight_fare_watch_doc.py` | 第 14 节的文档检查；它位于仓库的 `scripts/`，在技能目录之外 |

## 2. 流水线 (pipeline)

九个阶段按这个顺序运行。每个阶段消费上一阶段的输出；报价列表是扫描与过滤器之间的交接物。

```
args -> validate -> pairs -> scan sources -> filters
     -> history append -> trend -> render -> exit code
```

## 3. 阶段契约 (contracts)

### 3.1 解析参数

把 CLI 读进一个命名空间。应用这些默认值。

| 参数 | 类型 | 默认值 | 含义 |
| --- | --- | --- | --- |
| `--from`, `--to` | string | 必填 | IATA 机场或城市代码 |
| `--start` | string | 必填 | 第一个允许的出发日期，`YYYY-MM-DD` |
| `--days` | int | 3 | 出发窗口宽度 |
| `--trip` | string | one-way | `one-way` 或 `round-trip` |
| `--return-days` | int | none | 返程窗口宽度 |
| `--min-return-days` | int | 1 | 返程前的最小间隔天数 |
| `--airlines` | string | none | 首选航空公司，逗号分隔，代码或名称 |
| `--only-airlines` | flag | off | 把 `--airlines` 变成硬过滤 |
| `--max-stops` | int | 1 | 经停上限，`0` 只允许直飞，`-1` 不限 |
| `--max-duration` | float | 24 | 小时上限，`-1` 不限 |
| `--cabin` | string | economy | `economy`、`premium-economy`、`business`、`first` |
| `--pax` | int | 1 | 成人乘客数 |
| `--currency` | string | USD | ISO 货币代码，转大写，从不换算 |
| `--source` | string | google | `google`、`booking`、`duffel`、`travelpayouts`、`auto` |
| `--data-dir` | string | ~/.local/share/flight-watch | 历史位置 |
| `--from-city`, `--to-city` | string | none | 覆盖来源城市名的显示标签 |
| `--target` | float | none | 标记等于或低于此价格的票价 |
| `--json` | flag | off | 机器可读输出 |
| `--spacing` | float | 3.0 | 两次查询之间的秒数 |
| `--retries` | int | 2 | 每个失败日期的额外重试次数 |
| `--proxy` | string | none | Google 适配器的代理 |
| `--browser-path` | string | none | Booking 适配器的 Chromium 二进制 |
| `--booking-warm` | int | 4000 | 预热 Booking 会话的毫秒数 |

### 3.2 校验

把 `--from` 和 `--to` 转大写并去掉首尾空白。收集所有失败，然后如果列表非空就停止。无法解析的 `--start` 会在那一点结束收集。

| 条件 | 消息 |
| --- | --- |
| 代码不是三个字母 | `error: --from must be a three letter IATA code, got 'XX'` |
| 两个代码相同 | `error: --from and --to are the same airport` |
| 开始日期无法解析 | `error: --start must be YYYY-MM-DD, got '...'` |
| 开始日期已过 | `error: --start 2020-01-01 is in the past` |
| 天数小于一 | `error: --days must be at least 1` |
| 人数小于一 | `error: --pax must be at least 1` |
| 返程天数小于一 | `error: --return-days must be at least 1` |
| 间隔超过返程窗口 | `error: --min-return-days is larger than --return-days` |
| 经停上限小于 -1 | `error: --max-stops must be -1, 0, or more` |
| 小时上限无效 | `error: --max-duration must be -1 or more than 0 hours` |
| 硬航空公司过滤却没有航空公司 | `error: --only-airlines needs --airlines` |
| 货币不是三个字母 | `error: --currency must be a three letter code, got '...'` |
| 未知来源名 | `error: unknown --source foo; known: google, duffel, travelpayouts, booking` |
| 没有可用来源 | `error: no usable source: travelpayouts, duffel` |
| 点名的来源缺少前提 | `warn: source duffel skipped, set DUFFEL_TOKEN` |

往返但没给 `--return-days` 时，复制 `--days`。把 `--airlines` 解析成匹配 token，见第 7 节。

来源选择：

```
names = split(opts.source) ; if names == ["auto"]: names = every adapter that is available
if any name is unknown: error
usable = adapters whose needs are met
if source != "auto": warn for each unavailable named source
if usable is empty: error ; else sources = usable
```

### 3.3 构建 pair

```
departures = start + i, for i in 0 .. days-1
one-way:     one pair (departure, none) per departure
round-trip:  for each departure, for n in 0 .. return-days-1:
                 (departure, departure + min-return-days + n)
```

每次运行的查询数 = pair 数 × 来源数。

### 3.4 扫描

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

一次扫描从不抛异常。缺少依赖、缺少 token 或网络失败都会变成 `Scan.error`。

### 3.5 过滤器

把第 8 节应用到摊平的报价上。记录被丢弃的数量。保留的列表同时喂给历史和报告。

### 3.6 持久化 (persist)

`run_id` 是 UTC `%Y%m%dT%H%M%SZ`。以追加模式打开 `<data-dir>/runs.jsonl`，写入这次运行的记录：

- 扫描没有任何报价时，写一条带 `status : failed` 和 `error` 的失败记录
- 否则为每一条保留下来的报价写一条带 `status : ok` 的记录

`--data-dir` 不存在时创建它。在追加之前加载历史，这样当前这次运行永远不会进入自己的基线 (baseline)。

### 3.7 趋势

从更早的运行中计算每个 pair 的中位数 (median)，见第 9 节。这个值只喂给 `vs median` 列。

### 3.8 渲染

构建文本报告。用户传 `--json` 时改为构建 JSON 载荷。排序规则在第 12 节。

### 3.9 退出

```
if no offer survived the filters:  3
elif any scan had no offers:       2
else:                              0
```

拒绝性检查会更早返回 `4`，并跳过上面所有阶段。

## 4. 数据契约

| `Offer` 字段 | 类型 | 单位 |
| --- | --- | --- |
| `source` | str | 适配器名称 |
| `price` | float or None | 整数货币单位，含税 |
| `currency` | str | 来源给出的 ISO 代码 |
| `airlines` | list of str | IATA 代码，大写 |
| `airline_names` | list of str | 来源给出的名称 |
| `airline_map` | dict | 代码到名称，用于图例 |
| `stops` | int or None | 经停次数 |
| `stop_codes` | list of str | 每个方向的转机机场 |
| `duration_min` | int or None | 飞行时间，不含中转 |
| `elapsed_min` | int or None | 总时间，含中转，仅 Booking |
| `depart_date` | str | 请求的 `YYYY-MM-DD` |
| `return_date` | str or None | 请求的 `YYYY-MM-DD` |
| `legs` | list of `Leg` | 有序航段 |
| `bookable` | bool | 仅实时报价为 true |
| `note` | str | 来源注意事项 |
| `link` | str | 搜索或预订链接，可为空 |
| `origin_city` | str | 拉丁字母城市名，可为空 |
| `destination_city` | str | 拉丁字母城市名，可为空 |

| `Leg` 字段 | 类型 | 单位 |
| --- | --- | --- |
| `origin` | str | IATA 代码 |
| `destination` | str | IATA 代码 |
| `depart` | str | 本地 `YYYY-MM-DD HH:MM` |
| `arrive` | str | 本地 `YYYY-MM-DD HH:MM` |
| `carrier` | str | IATA 代码，可为空 |
| `flight_number` | str | 不含承运人前缀的航班号 |

| `Scan` 字段 | 类型 | 含义 |
| --- | --- | --- |
| `depart_date` | str | 读取的 pair |
| `return_date` | str or None | 读取的 pair |
| `source` | str | 适配器名称 |
| `offers` | list of `Offer` | 失败读取时为空 |
| `error` | str or None | `offers` 为空时的原因 |

## 5. 来源契约

每个适配器要么填 `offers`，要么设置 `error`。它们都不抛异常。

### Google Flights

```
q = create_query(
      flights=[FlightQuery(date, from, to) per leg],
      trip=trip, seat=cabin, passengers=Passengers(adults=pax), currency=currency)
results = get_flights(q, proxy=proxy)
```

- 绝不把 `max_stops` 传进查询。测试中，查询带上 `max_stops` 时，解析器在每个日期都返回 `IndexError`。
- `price` 来自 `Flights.price`。
- `airlines` 是名称。用 `metadata.airlines` 的配对把名称映射成代码。
- 航段来自 `Flights.flights`：`from_airport.code`、`to_airport.code`、`departure`、`arrival`、以分钟计的 `duration`。
- 飞行时间是各航段时长之和。总时间保持 `None`。
- 失败文本：`FlightsNotFound` 或 `errorHasStatus` 页面读作 "no readable result page for this date (near-term layout or blocked)"。缺少 script 块读作 "page returned without a readable result block (retry later)"。

### Booking.com

- 端点：`https://flights.booking.com/api/flights/`。
- 先预热会话：在浏览器里加载 `https://www.booking.com/flights/index.en-us.html`，等待 `--booking-warm` 毫秒，然后用同一个上下文调用 API。
- 冷的 API 调用返回 `403`。预热后的调用返回 `200` 和 JSON。
- 参数：`type`（`ONEWAY` 或 `ROUNDTRIP`）、`cabinClass`（`ECONOMY`、`PREMIUM_ECONOMY`、`BUSINESS`、`FIRST`）、`adults`、`depart`、`return`、`from`、`to`、`currency`、`locale=en-us`、`sort=CHEAPEST`。
- 价格：`priceBreakdown.total`，proto3 money。
- 航段：`segments[].legs[]`。飞行时间是各航段 `totalTime` 之和。总时间是各 segment `totalTime` 之和。两者都以秒计。
- 承运人：`legs[].flightInfo.carrierInfo.marketingCarrier`。名称来自 `carriersData[]`。
- 城市名：`departureAirport.cityName` 和 `arrivalAirport.cityName`，只在拉丁字母时保留。
- 链接：`https://flights.booking.com/flights/{from}-{to}/` 加上同样的查询串。
- 非 200 的应答把 `error` 设为 `booking API HTTP <status>`。
- 这个 API 只返回它最便宜的十五个报价。
- 会话在最后一次查询后关闭，即使某次查询失败。
- Chromium 查找顺序：`--browser-path`、`BOOKING_CHROMIUM`、`/usr/bin/chromium`、`/usr/bin/chromium-browser`、`/usr/bin/google-chrome-stable`、`/usr/bin/google-chrome`，最后是 Playwright 自带的浏览器。

### Duffel

- 端点：`https://api.duffel.com/air/offer_requests?return_offers=true`。
- 请求头：`Authorization: Bearer $DUFFEL_TOKEN`、`Duffel-Version: v2`。
- 请求体：`data.slices[]`，含 `origin`、`destination`、`departure_date`，以及类型为 adult 的 `data.passengers[]` 和 `data.cabin_class`。
- 价格：`offers[].total_amount` 与 `total_currency`。
- 航段：`slices[].segments[]`，承运人来自 `marketing_carrier.iata_code`，名称来自 `owner.name`。
- 时长：`segments[].duration`，ISO-8601 格式，例如 `PT4H20M`。
- 报价可预订，并带有过期时间。

### Travelpayouts

- 端点：`https://api.travelpayouts.com/aviasales/v3/prices_for_dates`。
- 参数：`origin`、`destination`、`departure_at`（`YYYY-MM`）、`return_at`、`one_way`、小写的 `currency`、`sorting=price`、`limit=30`、`token`。
- 只有当 `departure_at` 以请求日期开头时才保留该行。
- 价格：`price`。经停：`transfers`。航空公司：`airline`。时长未知。
- Travelpayouts 提供的是缓存价格。工具从不把这些报价标为可预订。

## 6. 归一化 (normalisation)

| 规则 | 细节 |
| --- | --- |
| proto3 money | `units + nanos / 1e9` |
| Booking 时间 | 秒，除以 60 得分钟 |
| ISO-8601 时长 | 解析 `P{d}D`、`T{h}H`、`{m}M`，缺失部分记零 |
| 航空公司代码 | 转大写，由适配器元数据从名称映射 |
| 经停代码 | 每个方向除最后一段外，各航段的到达机场 |
| 往返经停 | 折返点不算经停 |
| 城市名 | 只保留拉丁字母，除非显示参数覆盖 |
| 中转时间 | `elapsed_min - duration_min`，大于 59 时显示 |

## 7. 航空公司匹配

每个名称在启动时解析一次。

```
if token is two letters:                    code = upper(token)
elif token.lower() in aliases:              code = aliases[token.lower()]
else:                                       fragment = token.lower()
```

代码 token 在报价带有该代码时匹配。片段 token 在报价名称或代码中以子串匹配，大小写不敏感。

别名数据在 `reference/airlines.json`，42 条，名称到代码。例如 `jal` 到 `JL`、`air china` 到 `CA`、`united` 到 `UA`。文件缺失时表为空，片段仍然能匹配。

偏好是软的。报告给出整体最便宜的票价，以及每个点名航空公司的最便宜票价，并给出两者之间的溢价。`--only-airlines` 把偏好变成过滤器。

## 8. 硬过滤器

| 过滤器 | 何时丢弃报价 |
| --- | --- |
| `--max-stops 0` | 行程有任何经停 |
| `--max-stops N` | 经停数超过 N |
| `--max-stops -1` | 从不 |
| `--max-duration H` | 总时间，或总时间未知时的飞行时间，超过 H 小时 |
| `--max-duration -1` | 从不 |
| `--only-airlines` | 没有任何航空公司匹配点名的航空公司 |

只有 Booking 报告总时间。Google 报告飞行时间，所以小时上限在那里实际更宽松。经停数或时长未知的报价会被保留：上限只丢弃它能比较的值。

## 9. 中位数

```
select earlier records where
    route, trip, cabin, pax, currency match
    max_stops and max_duration match
    depart_date matches, and return_date matches
group by run_id, take each run's cheapest price
if fewer than 3 groups: no baseline
else: median of the group minima
```

`vs median` 是 `(price / median - 1) * 100`，格式化为 `+0%`。当前这次运行永远不会加入基线。

## 10. 状态

| 状态 | 条件 | 含义 |
| --- | --- | --- |
| 一个价格 | 至少一条报价存活 | 真实票价 |
| `NOT RETRIEVED` | 来源没有返回报价 | 失败的读取 |
| `FILTERED` | 报价到了，但全都违反某个限制 | 限制清空了这个日期 |

`FILTERED` 和 `NOT RETRIEVED` 绝不能共用同一个标签。

## 11. 退出码

| 码 | 条件 |
| --- | --- |
| `0` | 每次扫描都返回了报价，且至少一条通过了过滤器 |
| `2` | 至少一次扫描没有返回报价，且至少一条报价存活 |
| `3` | 没有任何报价通过过滤器 |
| `4` | 拒绝性检查失败，或没有可用来源 |

## 12. 输出契约

### 控制台布局

列，按顺序，带宽度。

| 列 | 宽度 | 格式 |
| --- | --- | --- |
| `date` | 12 | 左对齐 |
| `return` | 12 | 左对齐，单程时为 `-` |
| `price` | 9 | 右对齐，零位小数 |
| `airline` | 16 | 左对齐，代码用逗号连接，截断 |
| `stops` | 14 | 右对齐，`count CODE/CODE` |
| `dur` | 7 | 右对齐，`NhMM` 飞行时间 |
| `lay` | 7 | 右对齐，`NhMM`，未知时 `-` |
| `vs median` | 10 | 右对齐，百分比或 `no baseline` |
| `source` | 13 | 左对齐 |

块，按这个顺序，每个只在条件成立时出现：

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

报告之后，如果有扫描失败，打印失败列表。然后打印一行摘要，包含报价数、查询数和历史路径。

### `--json`

| 键 | 内容 |
| --- | --- |
| `run_id` | UTC 运行时间戳 |
| `query` | 出发地、目的地、行程、舱位、人数、货币、来源、pair |
| `offers` | 按出发日期再按价格排序的报价记录 |
| `not_retrieved` | 每次失败扫描一条，带错误 |
| `filtered_out` | 被丢弃报价的数量 |

输出到 stdout，两空格缩进。

### `runs.jsonl`

一条报价记录包含每个 `Offer` 字段，加上派生出的 `signature`、`run_id`、`origin`、`destination`、`trip`、`cabin`、`pax`、`max_stops`、`max_duration`、`status`。

`signature` 是一个稳定的身份字符串，由来源、两个日期、排序后的航空公司代码、经停数和第一段出发时间构成。工具存储它用于外部去重，自己从不读回。

一条失败记录包含 `run_id`、航线、pair、`source`、两个限制、`currency`、`status : failed`、`error`。

这个文件是工具唯一的记忆。它在过滤器之后写入，所以被丢弃的报价永远到不了这里；它在当前运行追加之前读取，所以一次运行永远不会设定自己的基线。失败记录没有价格，这让一次故障留在中位数之外；一个所有报价都被过滤掉的日期根本不写记录，所以它贡献的是「没有」，而不是零。没有东西会修剪这个文件：删除它是重置基线的唯一办法，而中位数本身从不出现在 `--json` 里。

## 13. 有意的非目标

不做货币换算。不订票。不自我调度。不为失败的日期猜价格。

## 14. 验证

```sh
python3 scripts/check_flight_fare_watch_doc.py
```

这个检查解析代码。当本页的某个参数、字段、端点、别名、输出键或退出值与代码不再匹配时，它会失败。CI 在触及本页、技能或检查器的 push 和 pull request 上运行它。

它比较名称和值，不比较行为：它能看出字段存在，看不出处理它的阶段做得对不对。这里关于行为的断言是靠人工对照代码检查的。

btw, i use arch
