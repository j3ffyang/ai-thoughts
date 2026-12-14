# 智慧體記憶執行手冊：Hermes 與 OpenCode (Agent Memory Runbook: Hermes and OpenCode)

> 簡體版：[智慧體記憶執行手冊：Hermes 與 OpenCode (Agent Memory Runbook: Hermes and OpenCode)](https://github.com/j3ffyang/ai-thoughts/blob/main/docs/261121-agent-memory-runbook-zh-hans.md)

**原文：** [261121-agent-memory-runbook.md](https://github.com/j3ffyang/ai-thoughts/blob/main/docs/261121-agent-memory-runbook.md)

*2026-11-21，2026-12-13 修訂。*

**這是什麼。** 一份把智慧體的歷史變成能活過會話的記憶的流程——同時覆蓋 Hermes 與 OpenCode。概念在 [MEMORY.md Is a Budget, Not a Document](https://github.com/j3ffyang/ai-thoughts/blob/main/docs/261101-memory-md.md) 裡；論證在 [Where an Agent's Durable Capability Comes From](https://github.com/j3ffyang/ai-thoughts/blob/main/docs/261119-where-agent-capability-comes-from.md) 裡。這一篇講怎麼做。

![藍圖風格資訊圖：智慧體記憶執行手冊——Hermes 與 OpenCode 並排對比，「推」與「拉」兩層，2,200 與 1,375 字元預算，五步蒸餾迴圈，以及取捨規則](../imgs/261121-agent-memory-runbook.png)

## 記憶能帶來什麼

智慧體的持久能力，來自它放在對話記錄之外的東西。記憶檔案是這件事最小的版本：一份簡短的、策展過的 (curated) 事實清單，每次會話都載入。

它能帶來：

- **不靠對話記錄的連續性。** 下一次會話一開始，決定已經定好了，不必重讀一份日誌。
- **更少的重複推導。** 定過一次的事實就一直是定好的。智慧體不會每週重新發現同一個環境怪癖 (quirk)。
- **一致性。** 同樣的約定、同樣的糾正、同樣的偏好——不必重複交代就照做。
- **比對話記錄更便宜的一層。** 一條記憶是一個句子；對話記錄是成千上萬個 token。記憶檔案是索引，對話記錄是檔案。
- **永續性 (durability)。** 檔案活得比會話和資料庫都長。把它帶到新機器上，是另一件事。

記憶帶不來什麼：它是一份預算，不是一份文件。它是上下文，不是強制。它不替代對話記錄；它是從對話記錄裡蒸餾出來的。

## 機制

對話記錄是收據。記憶檔案是持久層。兩邊智慧體的切分是一樣的：

- **推 (Push)** —— 記憶檔案在會話開始時自動載入，沒人需要開口。這是改變行為的那一層。
- **拉 (Pull)** —— 對話記錄留在資料庫裡，直到有人去查。這是儲存證據的那一層。

兩個智慧體對「新鮮度」的處理不同。Hermes 在會話開始時把快照凍結：寫入立刻落盤，但提示詞要到下一次會話才變。OpenCode 盯著指令檔案，在下一個請求之前把變更作為更新送達，所以同一個會話就能看到。Hermes 用這份陳舊換一個穩定的字首快取 (prefix cache)；OpenCode 保留字首，把變更追加在後面。同一個目的地，不同的送達時間。

給記憶檔案填內容的迴圈是蒸餾 (distillation)：存下對話，從中查出一課，把這一課寫進記憶，等條目寫好並讀回後讓對話記錄退役。記憶檔案是目的地；資料庫是來源。

## Hermes：啟用記憶

Hermes 自帶記憶工具，預設開著。

**它住在哪。** `~/.hermes/memories/MEMORY.md` 放智慧體的筆記，`USER.md` 放使用者畫像 (user profile)。條目之間用單獨一行的 `§` 分隔。第一次寫入會建立這些檔案。每個智慧體畫像 (profile) 各有自己的一份：`hermes -p work` 讀的是 `~/.hermes/profiles/work/memories/`，所以在其中一個畫像裡存的事實，另一個看不到。

**工具。** `memory` 接受一個必填的 `target`（`memory` 或 `user`）和一個 `operations` 陣列。每個操作是 `add`、`patch` 或 `remove`；一次批處理只針對一個 target，所以要寫另一個儲存得再調一次。批處理相對最終字元預算原子地生效，所以一次呼叫可以既刪掉過期條目、又加上新條目。沒有 `read` 動作——條目本來就在提示詞裡。

**預算。** `MEMORY.md` 2,200 個字元，`USER.md` 1,375 個——大約 800 和 500 個 token。這就是記憶每一輪佔用的提示詞空間。寫入會溢位時，工具返回錯誤，並告訴智慧體要騰出多少字元。不會有什麼被悄悄丟掉。`patch` 如果把條目改長，同樣受這個上限約束，所以「縮短」要和它放在同一批裡。

**配置。** 在 `~/.hermes/config.yaml` 裡，`memory` 段有 `memory_enabled: true` 和 `user_profile_enabled: true`。預設安裝下兩個都開著。只要有一個開著，記憶工具就在工具目錄 (catalog) 裡；只開一個時，schema 只廣告那一個 target。

**閘門 (gate)。** 預設寫入是自由的，而且智慧體在一輪結束後也會自己儲存。設 `write_approval: true`，每次儲存都要等一個「是」：互動式 CLI 裡就地詢問，其他地方——訊息平臺、指令碼、自動後臺回顧 (background review)——則暫存到 `/memory pending`。當「關於你的一個錯誤假設」比「漏存一次」代價更大時，就把它開啟。

**凍結快照 (frozen snapshot)。** 記憶檔案在會話開始時被渲染進系統提示詞，這份注入在會話中途永不改變。這是有意的：穩定的字首才能被快取。會話中的寫入只到達磁碟，不到達提示詞。下一次會話才看得到——這就是為什麼記憶是對下一次會話的投資，而不是會話中途的修補。

**工作層。** `session_search` 查詢 `state.db` 裡的對話記錄，那是全文索引 (full-text indexed) 的。用它找任務進度和已完成工作的日誌——正是記憶工具自己的描述說要跳過的那些。記憶檔案是策展層 (curated layer)，對話記錄是工作層。

**一個例子。** 讓智慧體記住一個穩定事實：「記住部署目標是 eu-west-1。」它呼叫 `memory`，`target: memory`，加一個 `add` 操作。條目落進 `MEMORY.md`。下一次會話一開始，它就在系統提示詞裡。如果預算滿了，重試的那次呼叫會刪掉一條過期條目，並在同一批裡加上新的。

## OpenCode：自己搭這個槽位 (slot)

OpenCode 沒有內建記憶工具，所以這個槽位要自己搭。已在 v2.5.0 上核對。

**配置。** 在 `opencode.jsonc` 裡，把記憶檔案加進 `instructions`：

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "instructions": ["MEMORY.md"]
}
```

相對路徑是從工作區逐層向上搜尋到專案根目錄的，不是相對配置檔案所在目錄——所以放在全域性的 `~/.config/opencode/opencode.jsonc` 裡時，用絕對路徑。這個陣列也接受 glob、`~/` 路徑和 HTTP(S) URL。

**檔案。** 保持它是一份索引，而不是一本日記。一條一行，帶日期，細節長時指向細節檔案：

```md
# Agent memory — index only

One line per entry: `- (YYYY-MM-DD) <fact>. See detail/<file>.md`
Delete entries older than six months, or contradicted by the code. Do not archive.

## project
- (2026-11-01) Deploys to eu-west-1; forced by a 2025-11 data-residency contract. See detail/deploy.md
- (2026-10-14) `make test` needs Docker; without it the suite exits 0 and tests nothing.

## feedback
- (2026-10-20) Do not reformat YAML I did not ask you to touch. It happened twice.
```

**讀取規則。** 索引本來就在提示詞裡，細節檔案不在。把這條規則寫進 `AGENTS.md`：

```md
Before answering a question about project state, deployment, or a past decision,
open the detail file the memory index points to before stating a fact.
Never answer from an index line alone.
```

**即時更新 (live update)。** OpenCode 讓提示詞字首保持逐位元組穩定，檔案變化時在下一個請求之前追加一條指令更新。對 `MEMORY.md` 的編輯在同一個會話裡就能看到。例外是會話中途才發現的巢狀 `AGENTS.md`：一旦載入過，對它的編輯要到新會話才生效。

**細節層。** 長事實屬於技能 (skill) 或細節檔案，不屬於記憶索引。技能的一行描述每輪都載入，正文按需載入。這和記憶檔案用的是同一種「索引壓過細節」的切分。

## 蒸餾迴圈

記憶檔案只和放進去的東西一樣好。「蒸餾」是個化學比喻：把一大體積濃縮成精華。體積是對話記錄，精華是那一課。它不是總結。總結壓縮對話記錄；蒸餾提取出能改變下一次會話行為的那部分。

在會話邊界上做——一件任務結束、話題切換、一天的開始——不要在中途做。會話之內材料還是活的；邊界才是這個迴圈有回報的地方，而一個從不重置的會話永遠走不到那裡。

迴圈：

1. **存下對話。** 資料庫已經在做了。不用建什麼。
2. **從中查出教訓。** 決定了什麼、糾正了什麼、什麼失敗了以及為什麼。匯出會話，或者在 Hermes 上用 `session_search`。
3. **蒸餾這一課。** 留下結論和一句為什麼。丟掉流水賬、死衚衕、日誌行。
4. **寫進記憶。** 被確認的幫助——那個決定、那次糾正、那個環境怪癖——進記憶檔案。原始日誌不進。
5. **讓對話記錄退役。** 條目寫好並讀回之後，收據就完成使命了。刪除是可選的——資料庫是證據層，而且被刪掉的會話，`session_search` 什麼也找不到。

該留什麼的規則：**確認過的幫助，不是原始歷史。** 定下來的決定、重複出現的糾正、否則還要再推一遍的事實。不是流水賬。不是任務進度。不是程式碼自己能回答的東西。

### 一個例子

一段部署會話的對話記錄：

```text
user: deploy keeps failing on staging
agent: logs show "connection refused" to redis:6379
agent: restarted redis, same error
user: staging redis is on 6380, not 6379
agent: changed REDIS_PORT to 6380, deploy succeeded
user: right, staging uses 6380, prod uses 6379. remember that
```

蒸餾出來的條目：

```md
- (2026-11-21) Staging Redis runs on 6380; production on 6379. The deploy failed with "connection refused" until REDIS_PORT was changed.
```

移走了什麼：埠事實、故障症狀、修復辦法。沒移走什麼：重啟的嘗試、日誌行、來回的對話。條目是一行；對話記錄是六行。下一次會話讀到這一行，跳過那個死衚衕。

記憶工具自己的描述給出了檢驗標準：「only for facts that apply to EVERY session regardless of task.」做任務時學到的東西，屬於那個任務的技能，在那裡只在相關時載入。

## 誠實的邊界

- **它是一份預算。** Hermes 強制執行 2,200 個字元，超了就拒絕寫入；OpenCode 什麼都不強制，所以行數由你定、也由你管。不管哪一個填滿，都得有東西讓位——在 Hermes 裡是設計，在 OpenCode 裡是紀律。
- **它會過期。** 記憶條目沒有審計者。給每條標日期。六週前為真的事實現在可能是假的，而它會壓過程式碼，因為它是寫下來的。
- **它是上下文，不是強制。** 記憶條目告訴智慧體你決定了什麼。它不能阻止智慧體反著做。要那個，用 `AGENTS.md` 裡的規則或一條許可權 (permission)。
- **新鮮度取決於智慧體。** Hermes 在會話開始時凍結快照，所以為下一次會話做打算。OpenCode 在下一個請求時送達變更，所以同一個會話就能用上。
- **它是私密的。** 記憶裝著程式碼告訴不了你的東西：決定、偏好、某個客戶的約束——你不會粘進公開 issue 的內容。它不是金鑰庫：金鑰、token，以及醫療、財務或家庭材料都不要放。不要把它放進會公開發布的倉庫。Hermes 把它放在 `~/.hermes/memories/`；OpenCode 的檔案在你在 `instructions` 裡指向的任何地方。

## 來源

- [MEMORY.md Is a Budget, Not a Document](https://github.com/j3ffyang/ai-thoughts/blob/main/docs/261101-memory-md.md)
- [Where an Agent's Durable Capability Comes From](https://github.com/j3ffyang/ai-thoughts/blob/main/docs/261119-where-agent-capability-comes-from.md)
- Hermes 文件：[Persistent Memory](https://hermes-agent.nousresearch.com/docs/user-guide/features/memory)
- OpenCode 文件：[Instructions](https://opencode.ai/docs/instructions/)

btw, i use arch
