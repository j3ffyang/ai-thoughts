# 智能体记忆运行手册：Hermes 与 OpenCode (Agent Memory Runbook: Hermes and OpenCode)

> 繁体版：[智能体记忆运行手册：Hermes 与 OpenCode (Agent Memory Runbook: Hermes and OpenCode)](https://github.com/j3ffyang/ai-thoughts/blob/main/docs/261121-agent-memory-runbook-zh-hant.md)

**原文：** [261121-agent-memory-runbook.md](https://github.com/j3ffyang/ai-thoughts/blob/main/docs/261121-agent-memory-runbook.md)

*2026-11-21，2026-12-13 修订。*

**这是什么。** 一份把智能体的历史变成能活过会话的记忆的流程——同时覆盖 Hermes 与 OpenCode。概念在 [MEMORY.md Is a Budget, Not a Document](https://github.com/j3ffyang/ai-thoughts/blob/main/docs/261101-memory-md.md) 里；论证在 [Where an Agent's Durable Capability Comes From](https://github.com/j3ffyang/ai-thoughts/blob/main/docs/261119-where-agent-capability-comes-from.md) 里。这一篇讲怎么做。

![蓝图风格信息图：智能体记忆运行手册——Hermes 与 OpenCode 并排对比，「推」与「拉」两层，2,200 与 1,375 字符预算，五步蒸馏循环，以及取舍规则](../imgs/261121-agent-memory-runbook.png)

## 记忆能带来什么

智能体的持久能力，来自它放在对话记录之外的东西。记忆文件是这件事最小的版本：一份简短的、策展过的 (curated) 事实清单，每次会话都加载。

它能带来：

- **不靠对话记录的连续性。** 下一次会话一开始，决定已经定好了，不必重读一份日志。
- **更少的重复推导。** 定过一次的事实就一直是定好的。智能体不会每周重新发现同一个环境怪癖 (quirk)。
- **一致性。** 同样的约定、同样的纠正、同样的偏好——不必重复交代就照做。
- **比对话记录更便宜的一层。** 一条记忆是一个句子；对话记录是成千上万个 token。记忆文件是索引，对话记录是档案。
- **持久性 (durability)。** 文件活得比会话和数据库都长。把它带到新机器上，是另一件事。

记忆带不来什么：它是一份预算，不是一份文档。它是上下文，不是强制。它不替代对话记录；它是从对话记录里蒸馏出来的。

## 机制

对话记录是收据。记忆文件是持久层。两边智能体的切分是一样的：

- **推 (Push)** —— 记忆文件在会话开始时自动加载，没人需要开口。这是改变行为的那一层。
- **拉 (Pull)** —— 对话记录留在数据库里，直到有人去查。这是保存证据的那一层。

两个智能体对「新鲜度」的处理不同。Hermes 在会话开始时把快照冻结：写入立刻落盘，但提示词要到下一次会话才变。OpenCode 盯着指令文件，在下一个请求之前把变更作为更新送达，所以同一个会话就能看到。Hermes 用这份陈旧换一个稳定的前缀缓存 (prefix cache)；OpenCode 保留前缀，把变更追加在后面。同一个目的地，不同的送达时间。

给记忆文件填内容的循环是蒸馏 (distillation)：存下对话，从中查出一课，把这一课写进记忆，等条目写好并读回后让对话记录退役。记忆文件是目的地；数据库是来源。

## Hermes：启用记忆

Hermes 自带记忆工具，默认开着。

**它住在哪。** `~/.hermes/memories/MEMORY.md` 放智能体的笔记，`USER.md` 放用户画像 (user profile)。条目之间用单独一行的 `§` 分隔。第一次写入会创建这些文件。每个智能体画像 (profile) 各有自己的一份：`hermes -p work` 读的是 `~/.hermes/profiles/work/memories/`，所以在其中一个画像里存的事实，另一个看不到。

**工具。** `memory` 接受一个必填的 `target`（`memory` 或 `user`）和一个 `operations` 数组。每个操作是 `add`、`patch` 或 `remove`；一次批处理只针对一个 target，所以要写另一个存储得再调一次。批处理相对最终字符预算原子地生效，所以一次调用可以既删掉过期条目、又加上新条目。没有 `read` 动作——条目本来就在提示词里。

**预算。** `MEMORY.md` 2,200 个字符，`USER.md` 1,375 个——大约 800 和 500 个 token。这就是记忆每一轮占用的提示词空间。写入会溢出时，工具返回错误，并告诉智能体要腾出多少字符。不会有什么被悄悄丢掉。`patch` 如果把条目改长，同样受这个上限约束，所以「缩短」要和它放在同一批里。

**配置。** 在 `~/.hermes/config.yaml` 里，`memory` 段有 `memory_enabled: true` 和 `user_profile_enabled: true`。默认安装下两个都开着。只要有一个开着，记忆工具就在工具目录 (catalog) 里；只开一个时，schema 只广告那一个 target。

**闸门 (gate)。** 默认写入是自由的，而且智能体在一轮结束后也会自己保存。设 `write_approval: true`，每次保存都要等一个「是」：交互式 CLI 里就地询问，其他地方——消息平台、脚本、自动后台回顾 (background review)——则暂存到 `/memory pending`。当「关于你的一个错误假设」比「漏存一次」代价更大时，就把它打开。

**冻结快照 (frozen snapshot)。** 记忆文件在会话开始时被渲染进系统提示词，这份注入在会话中途永不改变。这是有意的：稳定的前缀才能被缓存。会话中的写入只到达磁盘，不到达提示词。下一次会话才看得到——这就是为什么记忆是对下一次会话的投资，而不是会话中途的修补。

**工作层。** `session_search` 查询 `state.db` 里的对话记录，那是全文索引 (full-text indexed) 的。用它找任务进度和已完成工作的日志——正是记忆工具自己的描述说要跳过的那些。记忆文件是策展层 (curated layer)，对话记录是工作层。

**一个例子。** 让智能体记住一个稳定事实：「记住部署目标是 eu-west-1。」它调用 `memory`，`target: memory`，加一个 `add` 操作。条目落进 `MEMORY.md`。下一次会话一开始，它就在系统提示词里。如果预算满了，重试的那次调用会删掉一条过期条目，并在同一批里加上新的。

## OpenCode：自己搭这个槽位 (slot)

OpenCode 没有内置记忆工具，所以这个槽位要自己搭。已在 v2.5.0 上核对。

**配置。** 在 `opencode.jsonc` 里，把记忆文件加进 `instructions`：

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "instructions": ["MEMORY.md"]
}
```

相对路径是从工作区逐层向上搜索到项目根目录的，不是相对配置文件所在目录——所以放在全局的 `~/.config/opencode/opencode.jsonc` 里时，用绝对路径。这个数组也接受 glob、`~/` 路径和 HTTP(S) URL。

**文件。** 保持它是一份索引，而不是一本日记。一条一行，带日期，细节长时指向细节文件：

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

**读取规则。** 索引本来就在提示词里，细节文件不在。把这条规则写进 `AGENTS.md`：

```md
Before answering a question about project state, deployment, or a past decision,
open the detail file the memory index points to before stating a fact.
Never answer from an index line alone.
```

**实时更新 (live update)。** OpenCode 让提示词前缀保持逐字节稳定，文件变化时在下一个请求之前追加一条指令更新。对 `MEMORY.md` 的编辑在同一个会话里就能看到。例外是会话中途才发现的嵌套 `AGENTS.md`：一旦加载过，对它的编辑要到新会话才生效。

**细节层。** 长事实属于技能 (skill) 或细节文件，不属于记忆索引。技能的一行描述每轮都加载，正文按需加载。这和记忆文件用的是同一种「索引压过细节」的切分。

## 蒸馏循环

记忆文件只和放进去的东西一样好。「蒸馏」是个化学比喻：把一大体积浓缩成精华。体积是对话记录，精华是那一课。它不是总结。总结压缩对话记录；蒸馏提取出能改变下一次会话行为的那部分。

在会话边界上做——一件任务结束、话题切换、一天的开始——不要在中途做。会话之内材料还是活的；边界才是这个循环有回报的地方，而一个从不重置的会话永远走不到那里。

循环：

1. **存下对话。** 数据库已经在做了。不用建什么。
2. **从中查出教训。** 决定了什么、纠正了什么、什么失败了以及为什么。导出会话，或者在 Hermes 上用 `session_search`。
3. **蒸馏这一课。** 留下结论和一句为什么。丢掉流水账、死胡同、日志行。
4. **写进记忆。** 被确认的帮助——那个决定、那次纠正、那个环境怪癖——进记忆文件。原始日志不进。
5. **让对话记录退役。** 条目写好并读回之后，收据就完成使命了。删除是可选的——数据库是证据层，而且被删掉的会话，`session_search` 什么也找不到。

该留什么的规则：**确认过的帮助，不是原始历史。** 定下来的决定、重复出现的纠正、否则还要再推一遍的事实。不是流水账。不是任务进度。不是代码自己能回答的东西。

### 一个例子

一段部署会话的对话记录：

```text
user: deploy keeps failing on staging
agent: logs show "connection refused" to redis:6379
agent: restarted redis, same error
user: staging redis is on 6380, not 6379
agent: changed REDIS_PORT to 6380, deploy succeeded
user: right, staging uses 6380, prod uses 6379. remember that
```

蒸馏出来的条目：

```md
- (2026-11-21) Staging Redis runs on 6380; production on 6379. The deploy failed with "connection refused" until REDIS_PORT was changed.
```

移走了什么：端口事实、故障症状、修复办法。没移走什么：重启的尝试、日志行、来回的对话。条目是一行；对话记录是六行。下一次会话读到这一行，跳过那个死胡同。

记忆工具自己的描述给出了检验标准：「only for facts that apply to EVERY session regardless of task.」做任务时学到的东西，属于那个任务的技能，在那里只在相关时加载。

## 诚实的边界

- **它是一份预算。** Hermes 强制执行 2,200 个字符，超了就拒绝写入；OpenCode 什么都不强制，所以行数由你定、也由你管。不管哪一个填满，都得有东西让位——在 Hermes 里是设计，在 OpenCode 里是纪律。
- **它会过期。** 记忆条目没有审计者。给每条标日期。六周前为真的事实现在可能是假的，而它会压过代码，因为它是写下来的。
- **它是上下文，不是强制。** 记忆条目告诉智能体你决定了什么。它不能阻止智能体反着做。要那个，用 `AGENTS.md` 里的规则或一条权限 (permission)。
- **新鲜度取决于智能体。** Hermes 在会话开始时冻结快照，所以为下一次会话做打算。OpenCode 在下一个请求时送达变更，所以同一个会话就能用上。
- **它是私密的。** 记忆装着代码告诉不了你的东西：决定、偏好、某个客户的约束——你不会粘进公开 issue 的内容。它不是密钥库：密钥、token，以及医疗、财务或家庭材料都不要放。不要把它放进会公开发布的仓库。Hermes 把它放在 `~/.hermes/memories/`；OpenCode 的文件在你在 `instructions` 里指向的任何地方。

## 来源

- [MEMORY.md Is a Budget, Not a Document](https://github.com/j3ffyang/ai-thoughts/blob/main/docs/261101-memory-md.md)
- [Where an Agent's Durable Capability Comes From](https://github.com/j3ffyang/ai-thoughts/blob/main/docs/261119-where-agent-capability-comes-from.md)
- Hermes 文档：[Persistent Memory](https://hermes-agent.nousresearch.com/docs/user-guide/features/memory)
- OpenCode 文档：[Instructions](https://opencode.ai/docs/instructions/)

btw, i use arch
