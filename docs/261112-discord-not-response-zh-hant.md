# 當 Hermes 在 Discord 上不再回應

> 簡體版：[當 Hermes 在 Discord 上不再回應](https://github.com/j3ffyang/ai-thoughts/blob/main/docs/261112-discord-not-response-zh-hans.md)

**原文：** [261112-discord-not-response.md](https://github.com/j3ffyang/ai-thoughts/blob/main/docs/261112-discord-not-response.md)

- **日期：** 2026 年 11 月 11–12 日，11 月 28 日複核
- **主機：** `debian-4gb-nbg1-1`（Debian ARM64，4 GB 記憶體）
- **使用者：** `jeff`（UID 1000）
- **機器人：** `QuantaLatticeBot#5613`
- **服務：** systemd 使用者單元 (user unit) `~/.config/systemd/user/hermes-gateway.service`

## TL;DR

向機器人傳送 `/status`，得到的是「The application did not respond」（應用未響應）。閘道器 (gateway) 在每次最後一個 SSH 會話斷開時都被停掉：`systemd-logind` 會在會話清零後關閉 `user@1000.service`，連同它內部的所有單元。`Restart=always` 加上 `RestartSec=5`，於是要花掉五秒的死亡時間，而 Discord 只給三秒的互動視窗 (interaction window)。`loginctl enable-linger jeff` 讓使用者管理器 (user manager) 在多次登入之間保持存活，從那以後 `/status` 一直在 0.38 秒內應答。

這裡排查的部署方式，就是[在 VPS 上執行私有 Hermes Agent](https://github.com/j3ffyang/ai-thoughts/blob/main/docs/261107-hermes-discord-integration.md) 裡描述的那一套。本文從它結束的地方接著講。

![藍圖風格資訊圖 (infographic)：症狀、診斷、原因、修復，以及 5 秒重啟與 3 秒預算的對照](../imgs/261112-hermes-discord-timeout.png)

## 症狀 (symptom)

在 Discord 裡向 Hermes 機器人傳送 `/status`，返回的是：

> **「The application did not respond」**

命令明明白白地註冊著，機器人的頭像也顯示線上，這正是誤導人的地方：斜槓命令 (slash command) 存在 Discord 的登錄檔 (registry) 裡，而不在執行中的程序裡，所以閘道器已經停了，命令依然可見。真正缺的，是 Discord 等待的那三秒裡該有的那一條連線。

## 排查過程 (diagnostic trail)

### 第 1 步：單元 (unit) 與日誌 (journal)

在 VPS 上檢查了服務狀態和使用者日誌 (user journal)：

```bash
systemctl --user status hermes-gateway.service
journalctl --user -u hermes-gateway -n 50 --no-pager
```

服務的狀態只顯示 `active (running)` 了 7 秒，而 systemd 管理器的 PID 在不停更換（`112863` → `113122` → `113422` → `113650`），每次都伴隨一輪 `Stopping` → `Shutdown context: signal=SIGTERM … parent_name=systemd` → `Stopped`：

```text
Nov 11 23:34:32 systemd[112863]: Started hermes-gateway.service
Nov 11 23:35:02 systemd[112863]: Stopping hermes-gateway.service
Nov 11 23:35:05 systemd[112863]: Stopped hermes-gateway.service
Nov 11 23:37:50 systemd[113122]: Started hermes-gateway.service
Nov 11 23:38:17 systemd[113122]: Stopping hermes-gateway.service
Nov 11 23:38:20 systemd[113122]: Stopped hermes-gateway.service
```

**管理器 (manager) 的 PID 在變，就是線索**：每個新數字都是一次新的 `user@1000.service`，由一次登入建立，在登出時銷燬。這個單元從來不是自己在崩潰裡打轉，它是被管理器一起帶下去的。

其中有一輪不一樣。在 `23:37:52`，服務以 `Main process exited, code=killed, status=10/USR1` 結束，隨後是 `Failed with result 'signal'`，systemd 安排了一次重啟。`USR1` 正是這個單元自己用來做過載 (reload) 的訊號：

```ini
ExecReload=/bin/kill -USR1 $MAINPID
```

所以那段時間窗內的幾次重啟裡，三次是會話被拆除，一次是過載把程序殺掉、而不是真的過載。這第二種失敗值得單獨點名——它是應用層的缺陷，不是會話問題的症狀；把一切都歸咎於會話，就會把它藏起來。

因此根因是會話生命週期，而不是應用的缺陷：沒有常駐 (linger) 時，`systemd-logind` 會在最後一個會話結束時停掉使用者管理器，單元隨之死亡。這臺主機上的 `KillUserProcesses=false` 救不了它，因為這個設定管的是會話作用域 (session scope)，而閘道器住在使用者管理器的 cgroup（control group，控制組）裡，不在會話作用域裡。

### 第 2 步：Hermes 自己的日誌

檢查了 `~/.hermes/logs/` 裡 Hermes 原生的日誌檔案：

```bash
tail -n 60 ~/.hermes/logs/gateway.log
```

`QuantaLatticeBot#5613` 連線得很乾淨（`✓ discord connected`），斜槓命令集合也已經同步過，所以 Discord 這一側沒有問題。連線過程乾淨，並不能單獨證明原因是外部的，但它排除了最明顯的那幾種：令牌 (token) 失效、反覆重新註冊、啟動時崩潰。

日誌裡並非沒有 traceback（堆疊回溯）。唯一存在的 traceback 是重試過的上游錯誤——來自模型提供方的 `openai.RateLimitError: 429`——以及 `gateway-exit-diag.log` 裡的 `SystemExit: 75` 記錄，那是計劃內的重啟。它們沒有一個讓閘道器終止；停止來自程序之外。

### 第 3 步：啟用常駐 (linger)

為使用者 `jeff` 啟用持久的後臺執行：

```bash
sudo loginctl enable-linger jeff
```

這會建立 `/var/lib/systemd/linger/jeff`，提示 `systemd-logind` 在開機時啟動 `user@1000.service`，並在沒有活動會話時保持它執行——7×24，不需要任何 SSH 連線。

在日誌裡能看見這條命令被執行了兩次，`23:43:17` 和 `23:44:44`；生效的是第二次，與檔案的 mtime（修改時間）一致。

### 第 4 步：即時驗證

在 Discord 裡呼叫 `/status` 的同時，即時監視閘道器日誌與錯誤日誌：

```bash
tail -f ~/.hermes/logs/gateway.log ~/.hermes/logs/errors.log
```

```text
2026-11-11 23:45:28,754 INFO hermes_plugins.platforms__discord.adapter: [Discord] slash '/status' invoked by user=j3ffyang id=UmQucrinLLRFKyVivC channel=RVddGqnLbvVlEpbnIOd guild=None
2026-11-11 23:45:29,139 INFO gateway.platforms.base: [Discord] Sending response (411 chars) to RVddGqnLbvVlEpbnIOd
```

註：為保護隱私，使用者 ID 和頻道 ID 已替換為等長隨機字母。同一頻道 ID 的替代值保持一致。

Hermes 收到了 `/status`，並在 **0.385 秒**內送出 411 個字元的回覆——穩穩落在 Discord 的三秒視窗之內，超時橫幅消失了。

## 為什麼用 linger，而不是系統級單元 (system unit)

一個獨立的系統級單元（`/etc/systemd/system/hermes-gateway.service`，配 `User=jeff`）是伺服器守護程序更常規的答案，它也把會話問題整個消掉了。代價是它帶來另一套工作：單元搬到了系統日誌裡，環境變數得在沒有使用者會話的情況下寫清楚，也失去了對使用者 D-Bus 會話匯流排 (session bus) 的訪問。

對一臺只有單使用者、只跑一個機器人的 VPS 來說，linger 是更小的改動。它讓單元檔案原封不動地留在 Hermes 安裝的位置，保留 `systemctl --user` 作為管理介面，代價只是一條命令。權衡之處在於：只要機器開著，機器人就在執行，哪怕沒人線上——而這正是目的。

## 區分故障與計劃內重啟

這個單元設了 `SuccessExitStatus=75` 和 `RestartForceExitStatus=75`，而 Hermes 在有意重啟自己時會以 `75` 退出。所以重啟計數 (restart counter) 往上漲，本身並不等於故障。11 月 26 日閘道器在一分鐘內兩次以 `75` 退出，兩次都回來了，並從那天早上 `04:07` 起一直執行到現在。

真正的故障長得不一樣：`Failed with result 'signal'`、`75` 或 `78` 之外的退出狀態，或者單元因為使用者管理器被停掉而整個消失。在不同登入之間檢查 `systemctl --user show -p MainPID`——如果這個數字變了，會話拆除又回來了。

## 這次沒有修好的部分

當免費的模型滿載時，閘道器仍會記錄來自上游模型提供方的 `429` 限流 (rate limit) 錯誤。那些錯誤會被重試，與 Discord 的超時無關。它們值得盯著，因為重試期間，需要模型的斜槓命令會變慢——但不會被 Discord 拒之門外，因為確認應答 (acknowledgement) 與實際回答是分開的。

## 維護命令

- **檢視服務即時狀態：**

  ```bash
  systemctl --user status hermes-gateway.service
  ```

- **確認管理器沒有被反覆回收：**

  ```bash
  systemctl --user show -p MainPID hermes-gateway.service
  ```

- **修改配置後重啟閘道器：**

  ```bash
  systemctl --user restart hermes-gateway.service
  ```

- **監視閘道器即時日誌：**

  ```bash
  tail -f ~/.hermes/logs/gateway.log
  ```

- **核對持久化設定：**

  ```bash
  systemctl --user is-enabled hermes-gateway.service && loginctl show-user jeff -p Linger
  ```

- **從登入這一側讀取流量：**

  ```bash
  journalctl -u user@1000.service
  ```

  最後這條讀的是一個*系統*單元，因此需要屬於 `systemd-journal`（或 `adm`）組。沒有的話，`journalctl` 只會列印一行提示、沒有任何條目；上文引用的 `Stopping`/`Stopped` 那些行，是通過 `journalctl --user` 看到的。

## 驗證了什麼，沒驗證什麼

- 常駐已開啟：`Linger=yes`、`State=active`，標記檔案的時間是 `2026-11-11 23:44:44 UTC`。
- 單元已啟用，`WantedBy=default.target`，配置為 `Restart=always` 與 `RestartSec=5`。
- 閘道器從 11 月 11 日一直到 11 月 26 日沒有重啟，此後持續執行。
- 開機自啟只是*配置好了*，尚未*實際觀察到*：主機上次啟動是在 11 月 5 日，那時 linger 還不存在。

btw, i use arch
