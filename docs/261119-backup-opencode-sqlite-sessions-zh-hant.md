# OpenCode：你的所有對話，都在一個 SQLite 檔案裡

> 簡體版：[OpenCode：你的所有對話，都在一個 SQLite 檔案裡](https://github.com/j3ffyang/ai-thoughts/blob/main/docs/261119-backup-opencode-sqlite-sessions-zh-hans.md)

**原文：** [261119-backup-opencode-sqlite-sessions.md](https://github.com/j3ffyang/ai-thoughts/blob/main/docs/261119-backup-opencode-sqlite-sessions.md)

*2026-11-19*

**主旨：** OpenCode 的每段對話都存放在同一個 SQLite 資料庫裡，所以備份只需一條命令——但直接用 `cp` 複製這個檔案，可能會悄無聲息地得到一段不完整的對話。而把它恢復到另一臺機器上，又會出現會話 (session) 明明存在、卻始終不顯示的情況，因為每個會話啟動時所在的目錄，都被存成了絕對路徑字串。

**目標：** 做出一份能在另一臺機器上恢復出相同會話和訊息的備份，用行數和完整性檢查 (integrity check) 來驗證，而不是靠期望。

**狀態：** 已在本機跑通。以下資料測於 2026-11-19，使用 opencode v2.3.0 和 SQLite 3.54.1：366 個會話、34,262 條訊息、一個 1.7 GB 的資料庫。

![圖解：一個 SQLite 檔案、正確的複製方法、驗證它的檢查，以及恢復後仍然存在的陷阱](../imgs/261119-opencode-sqlite-backup.png)

## 磁碟上到底有什麼

OpenCode 知道的一切都放在 `~/.local/share/opencode/`——也就是 `$XDG_DATA_HOME/opencode`，在 macOS 上則是 `~/Library/Application Support/opencode`。照著這套流程遷移到另一臺機器時，這一點就很重要：

| 路徑 | 大小 | 內容 | 是否備份？ |
| --- | --- | --- | --- |
| `opencode.db` | 1.7 GB | 當前版本和遷移前的所有會話、訊息、片段 (part)、專案和待辦事項 (todo) | **是** |
| `opencode.db-wal` | 16 MB | 日誌中已提交、但尚未合併的尾部 | 否——由 SQLite 合併 |
| `auth.json` | 631 B | 服務提供方的憑據 (credentials)，許可權為 0600 | 是，而且它屬於秘密 |
| `snapshot/` | 207 MB | 按專案存放的 git 物件庫 (object store)，為撤銷和回退提供支援 | 可選 |
| `shell/` | 2.7 MB | shell 工具的輸出 | 可選 |
| `tool-output/` | 1.2 MB | 被截斷的工具結果 | 可選 |
| `log/` | 43 MB | 日誌 | 否 |
| `repos/` | 空 | 本機沒有使用 | 否 |

一個檔案。事情就是這麼簡單，也正因如此，備份才容易做錯。

## 會話 (session) 是對話記錄，不是記憶

在判斷備份值不值得做之前，得先明白這一點。存下來的會話不會教會智慧體任何東西。它只是一份日誌：你的訊息、它的回覆、每次工具呼叫和每個工具結果，每條訊息佔一行。除非你要求，否則沒有什麼會把它重新載入回來。

內容進入新會話，只有三條渠道：

- **你恢復這個會話**——用 `opencode --continue` 繼續上一個，或用 `opencode --session <id>` 指定一個。整個訊息列表會重新載入上下文視窗 (context window)。
- **你把內容寫到磁碟上**——`AGENTS.md`、`.opencode/skills/`、專案文件、提交說明。這是唯一不需要再有人主動操作就能發揮作用的渠道。
- **有人去查它**——查詢資料庫，或匯出記錄。這是主動檢索，從來不是自動發生的。

所以，在同一個資料夾裡新建會話，並不會從舊會話繼承任何東西。恢復會話確實能帶來連續性，但只持續到上下文視窗裝滿為止。之後，上下文壓縮 (compaction) 會用摘要替代較早的輪次，保留一段尾部內容（預設大約 15k tokens），然後丟掉細節——悄無聲息。

實際結論是：會話作為*記錄*非常好，作為*記憶*卻毫無價值。如果一個決定在當前會話結束後仍然重要，它就必須落到檔案裡。我自己的資料夾重組之後，能留下來的東西，都是因為寫進了 `AGENTS.md`，而不是因為出現在某段對話記錄裡。

這裡的歸檔用數字說明了這一點。366 個會話，平均 94 條訊息，**607 MB 文本——約 1.59 億 tokens**。一個上下文視窗大約是 200k。這份歸檔可以用 grep 搜尋，卻不能整份拿來參考。它的價值是“困惑時查一段舊對話”，前提是你得主動去找。

## 為什麼 `cp` 不是合適的工具

資料庫執行在 WAL 模式（預寫日誌，write-ahead logging）下，也就是說，最近的事務 (transaction) 可能還在 `opencode.db-wal` 裡，尚未進入 `opencode.db`。備份時，本機的這個旁路檔案有 16 MB——比今天整段對話還大。

在 OpenCode 執行時複製 `opencode.db`，你會得到一個能正常開啟、粗看沒有問題、卻缺少最新內容的檔案。這是最糟糕的失敗方式：它沒有任何聲響，直到需要備份的那一天，你才發現問題。只要還有寫入方在活動，把 `-wal` 一起復制也救不了你：只有兩次複製之間沒有事務寫入，這兩個檔案才是一致的。你看不見這場競態 (race)，輸了也察覺不到。

SQLite 有兩種正確的做法，都能安全地應對仍在執行的寫入方：

| 方法 | 耗時 | 大小 | 做了什麼 |
| --- | --- | --- | --- |
| `sqlite3 opencode.db ".backup out.db"` | 1.2 s | 1.64 GB | 通過線上備份 API 逐頁複製 |
| `sqlite3 opencode.db "VACUUM INTO 'out.db'"` | 1.0 s | **1.20 GB** | 把整個資料庫重寫成一個新的緊湊檔案 |

兩種都正確。`VACUUM INTO` 小了 27%，因為它去掉了執行中的資料庫經過數月反覆插入和刪除所積累的空閒頁 (free pages)。在這裡，它還略快一點。它也不需要開啟寫事務，不需要停機。凡是要長期保留的備份，我都用它。

## 驗證，不要寄希望於運氣

兩項檢查，三條命令，開銷都不大，而且全都針對備份執行，不是針對原庫：

```sh
sqlite3 out.db 'pragma integrity_check;'
sqlite3 out.db 'select count(*) from session_v2;'
sqlite3 out.db 'select count(*) from session_message;'
```

這份備份的結果：

```
integrity      ok
session_v2     366
session_message 34262
```

有個陷阱值得知道：這個版本把當前會話放在 `session_v2` 和 `session_message` 中，但早期版本留下的舊表 `session`（268 行）、`message`（19,182 行）和 `part`（74,035 行）也還在。如果不確定備份屬於哪一代，兩套都數一遍。一個看起來不對的計數，通常只是數錯了表。

## 官方途徑：匯出 (export) 與匯入 (import)

資料庫不是搬運對話的唯一方式；如果只搬一段對話，它也不是合適的方式。OpenCode 自帶按會話操作的工具：

```sh
opencode session export <id> > thread.json    # add --sanitize to redact transcript and file data
opencode session import thread.json           # a local file or a URL
opencode session delete <id>                  # the session and its child sessions
```

匯出會生成一個清晰的 JSON 文件：會話資訊、模型、費用、token 計數，然後是訊息。對最近五個會話的測量結果是，9.7 MB 儲存文本匯出了 10.8 MB JSON——約 12% 的額外開銷，據此估算，全部 366 個會話的歸檔接近 **680 MB**。

如果只需要一段對話、一份脫敏後可分享的記錄，或選擇性歸檔，就用匯出。如果想一次帶走所有東西——專案、許可權、待辦事項、整套安裝的資料——或者要重建一臺機器，就用資料庫副本。匯入還意味著，一段對話可以交給別人，也可以帶到一臺從未擁有過你資料庫的機器上。只要目標是一段對話，而不是整套安裝，匯入就比直接修改資料庫更合適。

## 換一臺機器就會踩到的坑

會話會記住啟動時所在的目錄，儲存方式就是一個普通的絕對路徑字串。`project.worktree` 也一樣。

今天，我親身撞上了這個問題。我把十二個專案資料夾上移了一級，從 `~/pool/git/negtivSpace/<project>` 移到 `~/pool/git/<project>`，全在同一臺機器上，完全沒動資料庫。隨後，終端介面 (TUI) 在新資料夾中顯示的會話列表卻空了。對話沒有丟；其中 290 個仍然歸在已經不存在的目錄下面——僅一個資料夾就有 193 個：

```sh
sqlite3 opencode.db "select count(*), directory from session_v2 group by directory order by 1 desc limit 3;"
```

```
193  /home/jeff/pool/git/negtivSpace/ai-thoughts
 31  /home/jeff/pool/git/negtivSpace/gpd
 21  /home/jeff/pool/git/negtivSpace/history
```

遷移到新機器也是同一個問題，只是字首不同：新的使用者名稱、新的主目錄，以及同樣空空如也的列表。修復方法是每張表一條語句，在安裝備份副本之前，先對副本執行：

```sh
sqlite3 opencode.db <<'SQL'
.bail on
update session_v2        set directory = replace(directory, '/old/prefix/', '/new/prefix/') where directory like '/old/prefix/%';
update session           set directory = replace(directory, '/old/prefix/', '/new/prefix/') where directory like '/old/prefix/%';
update project           set worktree  = replace(worktree,  '/old/prefix/', '/new/prefix/') where worktree  like '/old/prefix/%';
update project_directory set directory = replace(directory, '/old/prefix/', '/new/prefix/') where directory like '/old/prefix/%';
update worktree          set directory = replace(directory, '/old/prefix/', '/new/prefix/') where directory like '/old/prefix/%';
SQL
```

含有絕對路徑的表一共有**五張**，不是四張，而第五張表讓我學到了一件事。`project_directory` 和 `worktree` 都以 `(project_id, directory)` 為鍵，所以重新命名可能與已有行衝突——這正是我移動資料夾之後，對執行中的資料庫執行這些語句時遇到的情況：OpenCode 已經寫入了新路徑，再給舊行改名就違反了主鍵 (primary key) 約束，整個事務因此回滾。解決方法是在重新命名之前，先刪掉過時的重複行：

```sh
sqlite3 opencode.db <<'SQL'
.bail on
begin immediate;
delete from worktree
 where (project_id, directory) in (
   select o.project_id, o.directory from worktree o
    where o.directory like '/old/prefix/%'
      and exists (select 1 from worktree n
                   where n.project_id = o.project_id
                     and n.directory = replace(o.directory, '/old/prefix/', '/new/prefix/'))
 );
commit;
SQL
```

用 `begin immediate; … commit;` 包住整個路徑重對映過程。保留 `.bail on`。遇到違反約束的行，事務會中止，資料庫保持原樣，這比只改了一半的歷史記錄好得多。我的資料庫就是這樣，加入去重後重試便順利完成：290 個會話移出了失效字首，殘留 0 個，worktree 從 12 行減到 10 行。

在寫下這段說明之前，我在一份可丟棄的備份副本上完整演練過：

```
before: sessions under the dead prefix = 290
after:  sessions under the dead prefix = 0
after:  sessions in the moved folder   = 194
projects remapped                      = 11
```

操作時還有一點值得知道：`project.id` 並不是從路徑派生出來的。舊路徑的 SHA-1 是 `99e2080…`，它確實作為一個目錄名出現在 `snapshot/` 下，但同一個工作樹 (worktree) 的專案 id 是 `d15df4a…`，移動之後也沒有變化——OpenCode 更新了它的 `worktree` 欄位，而不是新建一個專案。會話 id 也保持穩定。需要重寫的只是儲存的字串。

這對 `snapshot/` 的影響是，其內部的 git 儲存通過 `snapshot/<project>/<sha>/objects/info/alternates` 中的絕對路徑引用倉庫，每行一個路徑。而 `<sha>` 就是該路徑的 SHA-1，所以舊路徑的雜湊 `99e2080…` 和新路徑的雜湊 `c0e0a7e…` 會作為同一專案下的兄弟目錄並存。我移動資料夾時，OpenCode 沒有改寫舊儲存。它為新路徑建了第二個儲存，卻讓舊儲存繼續指向一個已經不存在的目錄，而 git 不接受這種情況：在舊儲存裡執行 `git rev-list` 會直接報錯，提示 `unable to normalize alternate object path`。移動前建立過快照的內容，其撤銷功能就這樣悄悄壞了，直到你修好它。修復應該是替換，而不是追加——追加有效路徑會讓失效的那一行繼續留在檔案中，而一條失效記錄就會破壞整個儲存。把過時的那一行改成有效路徑，或者刪掉它。

## 資料庫裡沒有什麼

`auth.json` 只有 631 位元組，卻決定了“對話還在”和“你能繼續對話”之間的區別。它以明文儲存服務提供方的憑據，許可權設為 0600 是有原因的。備份它。恢復它。把承載它的介質也當成秘密對待——這個檔案不該放進公開歸檔或共享網盤。

`snapshot/` 是撤銷歷史。沒有它，恢復後的對話仍然能正常閱讀，但所有回退操作都會悄悄失效。

`log/` 和 `repos/` 可以跳過。

## 指令碼

```sh
B=~/backups/opencode/$(date +%F)
S=~/.local/share/opencode
ARTICLE=~/pool/git/ai-thoughts/docs/261119-backup-opencode-sqlite-sessions.md
mkdir -p "$B"
rm -f "$B/opencode.db" "$B"/*.tar.zst "$B/MANIFEST.txt" "$B/RESTORE.md" "$B/SHA256SUMS"

sqlite3 -cmd '.timeout 20000' "$S/opencode.db" "VACUUM INTO '$B/opencode.db'"
[ "$(sqlite3 "$B/opencode.db" 'pragma integrity_check;')" = ok ] || { echo 'integrity check failed'; exit 1; }
cp -a "$S/auth.json" "$B/auth.json"
[ -d "$S/snapshot" ]    && tar -C "$S" -cf - snapshot    | zstd -q -3 -o "$B/snapshots.tar.zst"
[ -d "$S/shell" ]       && tar -C "$S" -cf - shell       | zstd -q -3 -o "$B/shell.tar.zst"
[ -d "$S/tool-output" ] && tar -C "$S" -cf - tool-output | zstd -q -3 -o "$B/tool-output.tar.zst"

{
  echo "backup:    $B"
  echo "taken:     $(date -Iseconds)"
  echo "opencode:  $(opencode --version)"
  echo "sqlite:    $(sqlite3 --version | cut -d' ' -f1)"
  echo "integrity: $(sqlite3 "$B/opencode.db" 'pragma integrity_check;')"
  echo "session_v2:      $(sqlite3 "$B/opencode.db" 'select count(*) from session_v2;')"
  echo "session_message: $(sqlite3 "$B/opencode.db" 'select count(*) from session_message;')"
} > "$B/MANIFEST.txt"

[ -f "$ARTICLE" ] && cp "$ARTICLE" "$B/RESTORE.md"
sha256sum "$B"/* > "$B/SHA256SUMS"
```

本機得到的結果，包括資料庫在內：

| 檔案 | 大小 |
| --- | --- |
| `opencode.db` | 1.20 GB |
| `snapshots.tar.zst` | 186 MB（原為 207 MB——裡面已經是 git 物件） |
| `shell.tar.zst` | 201 KB（原為 2.7 MB） |
| `tool-output.tar.zst` | 120 KB（原為 1.2 MB） |
| `auth.json` | 631 B |

1.4 GB，換來我與這個工具所有對話的完整、可驗證副本。很便宜。

## 恢復 (restore) 流程簡述

停止 OpenCode。**先刪除殘留的 `opencode.db-wal` 和 `opencode.db-shm`**——如果它們來自舊資料庫，SQLite 會嘗試把它們重放到恢復後的檔案上。在備份副本上重寫路徑（見上節）。然後把副本複製到 `~/.local/share/opencode/`。解開歸檔。恢復 `auth.json`，許可權設為 0600。最後，執行 `integrity_check`，並把行數與清單核對之後，再信任這份恢復結果。

我在每份備份旁邊放一個 `MANIFEST.txt`，記錄行數和生成它的軟體版本，再放一個 `SHA256SUMS`。因為六個月後，唯一值得問的問題是“這份是不是好的那份”，而校驗和 (checksum) 能回答它。

每個備份資料夾裡還有一份 `RESTORE.md`。那是備份當時這套步驟的快照，不是另一份需要維護的文件。本文才是持續更新的流程；資料夾裡的副本只為了讓備份在尚未克隆本倉庫的機器上，也能說明自己該怎麼用。

## 刪除到底刪掉了什麼

`opencode session delete <id>` 會刪除會話、它的子會話，以及依附於它的行——訊息、片段、收件箱條目和 blob 引用。完成這些操作的外部索引鍵 (foreign key) 全都指向 `session_v2`，對當前資料收拾得很乾淨。它們卻不會順帶收拾 `todo` 或 `session_share`，因為這兩張表的鍵仍然引用舊的 `session` 表，這也是舊表仍然值得關注的另一個原因。

對過去的資料，它收拾得並不乾淨。這個資料庫還帶著**遷移前的表**——`session`、`message`、`part`——刪除當前這一代的行，並不會碰它們。我通過 CLI 清掉 364 個會話之後，那幾張表裡仍有 268 個會話、19,182 條訊息和 74,035 個片段。文本還在磁碟上，躺在那些再也不會顯示出來的行裡。

清理之前，我檢查過全部 268 個 id，確認它們也存在於當前表中，因此這些只是廢棄的映象，而不是任何獨有的資料。然後用一個事務處理：

```sh
sqlite3 opencode.db <<'SQL'
.bail on
begin immediate;
delete from part;
delete from message;
delete from todo;
delete from session;
commit;
SQL
```

接下來是容易讓人意外的一點：**刪掉行，並不會讓檔案變小。** 資料庫仍然是 1,678 MB，只是把那些頁標為空閒。對它的一個副本執行 `VACUUM` 後，**0.2 秒就得到了 18 MB** 的檔案——剩下的全部內容，就是一個仍在進行中的會話。

空間也不總是在主檔案裡。同一個資料庫後來顯示為 **32 MB，而 `opencode.db-wal` 卻佔了 569 MB**：日誌吸收了刪除操作釋放的頁，卻還沒有把它們合併回去。所以回收空間需要兩步：

```sh
opencode service stop
sqlite3 opencode.db 'pragma busy_timeout=20000; pragma wal_checkpoint(TRUNCATE);'
sqlite3 opencode.db 'pragma busy_timeout=20000; vacuum;'
```

先停止服務。這個 pragma 返回三個數字——busy、log、checkpointed。出現爭用時，第一個數字是 `1`，這次檢查點 (checkpoint) 操作沒有改變任何內容。第一個數字為 `0`，表示操作完成；`0|-1|-1` 也不是失敗：沒有剩餘的 WAL 幀需要合併時，就會得到這個結果，而這正是你想要的狀態。然後執行 vacuum，真正把檔案重寫得更緊湊。順序是關閉、刪除、檢查點、vacuum。

這也是反對保留龐大卻從不閱讀的歸檔的一個實在理由。我的歸檔裡有 607 MB 文本，大約 1.59 億 tokens，分佈在 366 個會話裡——而我幾乎沒開啟過其中任何一個。真正改善我的決策的，是那一小層提煉出來的東西：`AGENTS.md` 裡的規則、文章、提交說明。那些對話記錄只是讓我安心，而上面的備份才是更適合存放這種安心的地方。

## 坦白說，驗證到哪裡為止

我是在同一臺機器的副本上驗證恢復的，不是在第二臺實體機器上。我證明了位元組是一致的、計數是相符的，以及路徑重寫能把 290 個會話從失效字首移到有效字首。我還沒有證明，在不同硬體上全新安裝的 OpenCode 能以完全相同的方式讀取它——這個實驗留給下一輪備份。

我的智慧體配置還有第二份副本，它完全沒有遠端倉庫——一個只儲存在本地、記錄機器連線配置和私有策略的倉庫。同樣的問題在那裡也存在，而且沒有云端可以兜底。答案是把加密歸檔放到第二塊磁碟上，不過那是另一篇文章。

最後，說說促使我把這些寫下來的原因：我有一個 1.7 GB 的檔案，裡面是所有我在意的對話，而我的備份方法竟然只是一次 `cp`，它可能悄無聲息地交還一個不完整的結果。承載你歷史的工具，值得接受比“檔案存在”更像樣的檢驗。

btw, i use arch
