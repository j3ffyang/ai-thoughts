# OpenCode：你的所有对话，都在一个 SQLite 文件里

> 繁体版：[OpenCode：你的所有对话，都在一个 SQLite 文件里](https://github.com/j3ffyang/ai-thoughts/blob/main/docs/261119-backup-opencode-sqlite-sessions-zh-hant.md)

**原文：** [261119-backup-opencode-sqlite-sessions.md](https://github.com/j3ffyang/ai-thoughts/blob/main/docs/261119-backup-opencode-sqlite-sessions.md)

*2026-11-19*

**主旨：** OpenCode 的每段对话都存放在同一个 SQLite 数据库里，所以备份只需一条命令——但直接用 `cp` 复制这个文件，可能会悄无声息地得到一段不完整的对话。而把它恢复到另一台机器上，又会出现会话 (session) 明明存在、却始终不显示的情况，因为每个会话启动时所在的目录，都被存成了绝对路径字符串。

**目标：** 做出一份能在另一台机器上恢复出相同会话和消息的备份，用行数和完整性检查 (integrity check) 来验证，而不是靠期望。

**状态：** 已在本机跑通。以下数据测于 2026-11-19，使用 opencode v2.3.0 和 SQLite 3.54.1：366 个会话、34,262 条消息、一个 1.7 GB 的数据库。

![图解：一个 SQLite 文件、正确的复制方法、验证它的检查，以及恢复后仍然存在的陷阱](../imgs/261119-opencode-sqlite-backup.png)

## 磁盘上到底有什么

OpenCode 知道的一切都放在 `~/.local/share/opencode/`——也就是 `$XDG_DATA_HOME/opencode`，在 macOS 上则是 `~/Library/Application Support/opencode`。照着这套流程迁移到另一台机器时，这一点就很重要：

| 路径 | 大小 | 内容 | 是否备份？ |
| --- | --- | --- | --- |
| `opencode.db` | 1.7 GB | 当前版本和迁移前的所有会话、消息、片段 (part)、项目和待办事项 (todo) | **是** |
| `opencode.db-wal` | 16 MB | 日志中已提交、但尚未合并的尾部 | 否——由 SQLite 合并 |
| `auth.json` | 631 B | 服务提供方的凭据 (credentials)，权限为 0600 | 是，而且它属于秘密 |
| `snapshot/` | 207 MB | 按项目存放的 git 对象库 (object store)，为撤销和回退提供支持 | 可选 |
| `shell/` | 2.7 MB | shell 工具的输出 | 可选 |
| `tool-output/` | 1.2 MB | 被截断的工具结果 | 可选 |
| `log/` | 43 MB | 日志 | 否 |
| `repos/` | 空 | 本机没有使用 | 否 |

一个文件。事情就是这么简单，也正因如此，备份才容易做错。

## 会话 (session) 是对话记录，不是记忆

在判断备份值不值得做之前，得先明白这一点。存下来的会话不会教会智能体任何东西。它只是一份日志：你的消息、它的回复、每次工具调用和每个工具结果，每条消息占一行。除非你要求，否则没有什么会把它重新加载回来。

内容进入新会话，只有三条渠道：

- **你恢复这个会话**——用 `opencode --continue` 继续上一个，或用 `opencode --session <id>` 指定一个。整个消息列表会重新载入上下文窗口 (context window)。
- **你把内容写到磁盘上**——`AGENTS.md`、`.opencode/skills/`、项目文档、提交说明。这是唯一不需要再有人主动操作就能发挥作用的渠道。
- **有人去查它**——查询数据库，或导出记录。这是主动检索，从来不是自动发生的。

所以，在同一个文件夹里新建会话，并不会从旧会话继承任何东西。恢复会话确实能带来连续性，但只持续到上下文窗口装满为止。之后，上下文压缩 (compaction) 会用摘要替代较早的轮次，保留一段尾部内容（默认大约 15k tokens），然后丢掉细节——悄无声息。

实际结论是：会话作为*记录*非常好，作为*记忆*却毫无价值。如果一个决定在当前会话结束后仍然重要，它就必须落到文件里。我自己的文件夹重组之后，能留下来的东西，都是因为写进了 `AGENTS.md`，而不是因为出现在某段对话记录里。

这里的归档用数字说明了这一点。366 个会话，平均 94 条消息，**607 MB 文本——约 1.59 亿 tokens**。一个上下文窗口大约是 200k。这份归档可以用 grep 搜索，却不能整份拿来参考。它的价值是“困惑时查一段旧对话”，前提是你得主动去找。

## 为什么 `cp` 不是合适的工具

数据库运行在 WAL 模式（预写日志，write-ahead logging）下，也就是说，最近的事务 (transaction) 可能还在 `opencode.db-wal` 里，尚未进入 `opencode.db`。备份时，本机的这个旁路文件有 16 MB——比今天整段对话还大。

在 OpenCode 运行时复制 `opencode.db`，你会得到一个能正常打开、粗看没有问题、却缺少最新内容的文件。这是最糟糕的失败方式：它没有任何声响，直到需要备份的那一天，你才发现问题。只要还有写入方在活动，把 `-wal` 一起复制也救不了你：只有两次复制之间没有事务写入，这两个文件才是一致的。你看不见这场竞态 (race)，输了也察觉不到。

SQLite 有两种正确的做法，都能安全地应对仍在运行的写入方：

| 方法 | 耗时 | 大小 | 做了什么 |
| --- | --- | --- | --- |
| `sqlite3 opencode.db ".backup out.db"` | 1.2 s | 1.64 GB | 通过在线备份 API 逐页复制 |
| `sqlite3 opencode.db "VACUUM INTO 'out.db'"` | 1.0 s | **1.20 GB** | 把整个数据库重写成一个新的紧凑文件 |

两种都正确。`VACUUM INTO` 小了 27%，因为它去掉了运行中的数据库经过数月反复插入和删除所积累的空闲页 (free pages)。在这里，它还略快一点。它也不需要打开写事务，不需要停机。凡是要长期保留的备份，我都用它。

## 验证，不要寄希望于运气

两项检查，三条命令，开销都不大，而且全都针对备份执行，不是针对原库：

```sh
sqlite3 out.db 'pragma integrity_check;'
sqlite3 out.db 'select count(*) from session_v2;'
sqlite3 out.db 'select count(*) from session_message;'
```

这份备份的结果：

```
integrity      ok
session_v2     366
session_message 34262
```

有个陷阱值得知道：这个版本把当前会话放在 `session_v2` 和 `session_message` 中，但早期版本留下的旧表 `session`（268 行）、`message`（19,182 行）和 `part`（74,035 行）也还在。如果不确定备份属于哪一代，两套都数一遍。一个看起来不对的计数，通常只是数错了表。

## 官方途径：导出 (export) 与导入 (import)

数据库不是搬运对话的唯一方式；如果只搬一段对话，它也不是合适的方式。OpenCode 自带按会话操作的工具：

```sh
opencode session export <id> > thread.json    # add --sanitize to redact transcript and file data
opencode session import thread.json           # a local file or a URL
opencode session delete <id>                  # the session and its child sessions
```

导出会生成一个清晰的 JSON 文档：会话信息、模型、费用、token 计数，然后是消息。对最近五个会话的测量结果是，9.7 MB 存储文本导出了 10.8 MB JSON——约 12% 的额外开销，据此估算，全部 366 个会话的归档接近 **680 MB**。

如果只需要一段对话、一份脱敏后可分享的记录，或选择性归档，就用导出。如果想一次带走所有东西——项目、权限、待办事项、整套安装的数据——或者要重建一台机器，就用数据库副本。导入还意味着，一段对话可以交给别人，也可以带到一台从未拥有过你数据库的机器上。只要目标是一段对话，而不是整套安装，导入就比直接修改数据库更合适。

## 换一台机器就会踩到的坑

会话会记住启动时所在的目录，保存方式就是一个普通的绝对路径字符串。`project.worktree` 也一样。

今天，我亲身撞上了这个问题。我把十二个项目文件夹上移了一级，从 `~/pool/git/negtivSpace/<project>` 移到 `~/pool/git/<project>`，全在同一台机器上，完全没动数据库。随后，终端界面 (TUI) 在新文件夹中显示的会话列表却空了。对话没有丢；其中 290 个仍然归在已经不存在的目录下面——仅一个文件夹就有 193 个：

```sh
sqlite3 opencode.db "select count(*), directory from session_v2 group by directory order by 1 desc limit 3;"
```

```
193  /home/jeff/pool/git/negtivSpace/ai-thoughts
 31  /home/jeff/pool/git/negtivSpace/gpd
 21  /home/jeff/pool/git/negtivSpace/history
```

迁移到新机器也是同一个问题，只是前缀不同：新的用户名、新的主目录，以及同样空空如也的列表。修复方法是每张表一条语句，在安装备份副本之前，先对副本执行：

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

含有绝对路径的表一共有**五张**，不是四张，而第五张表让我学到了一件事。`project_directory` 和 `worktree` 都以 `(project_id, directory)` 为键，所以重命名可能与已有行冲突——这正是我移动文件夹之后，对运行中的数据库执行这些语句时遇到的情况：OpenCode 已经写入了新路径，再给旧行改名就违反了主键 (primary key) 约束，整个事务因此回滚。解决方法是在重命名之前，先删掉过时的重复行：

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

用 `begin immediate; … commit;` 包住整个路径重映射过程。保留 `.bail on`。遇到违反约束的行，事务会中止，数据库保持原样，这比只改了一半的历史记录好得多。我的数据库就是这样，加入去重后重试便顺利完成：290 个会话移出了失效前缀，残留 0 个，worktree 从 12 行减到 10 行。

在写下这段说明之前，我在一份可丢弃的备份副本上完整演练过：

```
before: sessions under the dead prefix = 290
after:  sessions under the dead prefix = 0
after:  sessions in the moved folder   = 194
projects remapped                      = 11
```

操作时还有一点值得知道：`project.id` 并不是从路径派生出来的。旧路径的 SHA-1 是 `99e2080…`，它确实作为一个目录名出现在 `snapshot/` 下，但同一个工作树 (worktree) 的项目 id 是 `d15df4a…`，移动之后也没有变化——OpenCode 更新了它的 `worktree` 字段，而不是新建一个项目。会话 id 也保持稳定。需要重写的只是存储的字符串。

这对 `snapshot/` 的影响是，其内部的 git 存储通过 `snapshot/<project>/<sha>/objects/info/alternates` 中的绝对路径引用仓库，每行一个路径。而 `<sha>` 就是该路径的 SHA-1，所以旧路径的哈希 `99e2080…` 和新路径的哈希 `c0e0a7e…` 会作为同一项目下的兄弟目录并存。我移动文件夹时，OpenCode 没有改写旧存储。它为新路径建了第二个存储，却让旧存储继续指向一个已经不存在的目录，而 git 不接受这种情况：在旧存储里运行 `git rev-list` 会直接报错，提示 `unable to normalize alternate object path`。移动前建立过快照的内容，其撤销功能就这样悄悄坏了，直到你修好它。修复应该是替换，而不是追加——追加有效路径会让失效的那一行继续留在文件中，而一条失效记录就会破坏整个存储。把过时的那一行改成有效路径，或者删掉它。

## 数据库里没有什么

`auth.json` 只有 631 字节，却决定了“对话还在”和“你能继续对话”之间的区别。它以明文保存服务提供方的凭据，权限设为 0600 是有原因的。备份它。恢复它。把承载它的介质也当成秘密对待——这个文件不该放进公开归档或共享网盘。

`snapshot/` 是撤销历史。没有它，恢复后的对话仍然能正常阅读，但所有回退操作都会悄悄失效。

`log/` 和 `repos/` 可以跳过。

## 脚本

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

本机得到的结果，包括数据库在内：

| 文件 | 大小 |
| --- | --- |
| `opencode.db` | 1.20 GB |
| `snapshots.tar.zst` | 186 MB（原为 207 MB——里面已经是 git 对象） |
| `shell.tar.zst` | 201 KB（原为 2.7 MB） |
| `tool-output.tar.zst` | 120 KB（原为 1.2 MB） |
| `auth.json` | 631 B |

1.4 GB，换来我与这个工具所有对话的完整、可验证副本。很便宜。

## 恢复 (restore) 流程简述

停止 OpenCode。**先删除残留的 `opencode.db-wal` 和 `opencode.db-shm`**——如果它们来自旧数据库，SQLite 会尝试把它们重放到恢复后的文件上。在备份副本上重写路径（见上节）。然后把副本复制到 `~/.local/share/opencode/`。解开归档。恢复 `auth.json`，权限设为 0600。最后，执行 `integrity_check`，并把行数与清单核对之后，再信任这份恢复结果。

我在每份备份旁边放一个 `MANIFEST.txt`，记录行数和生成它的软件版本，再放一个 `SHA256SUMS`。因为六个月后，唯一值得问的问题是“这份是不是好的那份”，而校验和 (checksum) 能回答它。

每个备份文件夹里还有一份 `RESTORE.md`。那是备份当时这套步骤的快照，不是另一份需要维护的文档。本文才是持续更新的流程；文件夹里的副本只为了让备份在尚未克隆本仓库的机器上，也能说明自己该怎么用。

## 删除到底删掉了什么

`opencode session delete <id>` 会删除会话、它的子会话，以及依附于它的行——消息、片段、收件箱条目和 blob 引用。完成这些操作的外键 (foreign key) 全都指向 `session_v2`，对当前数据收拾得很干净。它们却不会顺带收拾 `todo` 或 `session_share`，因为这两张表的键仍然引用旧的 `session` 表，这也是旧表仍然值得关注的另一个原因。

对过去的数据，它收拾得并不干净。这个数据库还带着**迁移前的表**——`session`、`message`、`part`——删除当前这一代的行，并不会碰它们。我通过 CLI 清掉 364 个会话之后，那几张表里仍有 268 个会话、19,182 条消息和 74,035 个片段。文本还在磁盘上，躺在那些再也不会显示出来的行里。

清理之前，我检查过全部 268 个 id，确认它们也存在于当前表中，因此这些只是废弃的镜像，而不是任何独有的数据。然后用一个事务处理：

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

接下来是容易让人意外的一点：**删掉行，并不会让文件变小。** 数据库仍然是 1,678 MB，只是把那些页标为空闲。对它的一个副本执行 `VACUUM` 后，**0.2 秒就得到了 18 MB** 的文件——剩下的全部内容，就是一个仍在进行中的会话。

空间也不总是在主文件里。同一个数据库后来显示为 **32 MB，而 `opencode.db-wal` 却占了 569 MB**：日志吸收了删除操作释放的页，却还没有把它们合并回去。所以回收空间需要两步：

```sh
opencode service stop
sqlite3 opencode.db 'pragma busy_timeout=20000; pragma wal_checkpoint(TRUNCATE);'
sqlite3 opencode.db 'pragma busy_timeout=20000; vacuum;'
```

先停止服务。这个 pragma 返回三个数字——busy、log、checkpointed。出现争用时，第一个数字是 `1`，这次检查点 (checkpoint) 操作没有改变任何内容。第一个数字为 `0`，表示操作完成；`0|-1|-1` 也不是失败：没有剩余的 WAL 帧需要合并时，就会得到这个结果，而这正是你想要的状态。然后执行 vacuum，真正把文件重写得更紧凑。顺序是关闭、删除、检查点、vacuum。

这也是反对保留庞大却从不阅读的归档的一个实在理由。我的归档里有 607 MB 文本，大约 1.59 亿 tokens，分布在 366 个会话里——而我几乎没打开过其中任何一个。真正改善我的决策的，是那一小层提炼出来的东西：`AGENTS.md` 里的规则、文章、提交说明。那些对话记录只是让我安心，而上面的备份才是更适合存放这种安心的地方。

## 坦白说，验证到哪里为止

我是在同一台机器的副本上验证恢复的，不是在第二台实体机器上。我证明了字节是一致的、计数是相符的，以及路径重写能把 290 个会话从失效前缀移到有效前缀。我还没有证明，在不同硬件上全新安装的 OpenCode 能以完全相同的方式读取它——这个实验留给下一轮备份。

我的智能体配置还有第二份副本，它完全没有远程仓库——一个只保存在本地、记录机器连接配置和私有策略的仓库。同样的问题在那里也存在，而且没有云端可以兜底。答案是把加密归档放到第二块磁盘上，不过那是另一篇文章。

最后，说说促使我把这些写下来的原因：我有一个 1.7 GB 的文件，里面是所有我在意的对话，而我的备份方法竟然只是一次 `cp`，它可能悄无声息地交还一个不完整的结果。承载你历史的工具，值得接受比“文件存在”更像样的检验。

btw, i use arch
