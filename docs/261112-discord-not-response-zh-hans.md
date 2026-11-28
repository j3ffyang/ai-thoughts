# 当 Hermes 在 Discord 上不再回应

> 繁体版：[当 Hermes 在 Discord 上不再回应](https://github.com/j3ffyang/ai-thoughts/blob/main/docs/261112-discord-not-response-zh-hant.md)

**原文：** [261112-discord-not-response.md](https://github.com/j3ffyang/ai-thoughts/blob/main/docs/261112-discord-not-response.md)

- **日期：** 2026 年 11 月 11–12 日，11 月 28 日复核
- **主机：** `debian-4gb-nbg1-1`（Debian ARM64，4 GB 内存）
- **用户：** `jeff`（UID 1000）
- **机器人：** `QuantaLatticeBot#5613`
- **服务：** systemd 用户单元 (user unit) `~/.config/systemd/user/hermes-gateway.service`

## TL;DR

向机器人发送 `/status`，得到的是「The application did not respond」（应用未响应）。网关 (gateway) 在每次最后一个 SSH 会话断开时都被停掉：`systemd-logind` 会在会话清零后关闭 `user@1000.service`，连同它内部的所有单元。`Restart=always` 加上 `RestartSec=5`，于是要花掉五秒的死亡时间，而 Discord 只给三秒的交互窗口 (interaction window)。`loginctl enable-linger jeff` 让用户管理器 (user manager) 在多次登录之间保持存活，从那以后 `/status` 一直在 0.38 秒内应答。

这里排查的部署方式，就是[在 VPS 上运行私有 Hermes Agent](https://github.com/j3ffyang/ai-thoughts/blob/main/docs/261107-hermes-discord-integration.md) 里描述的那一套。本文从它结束的地方接着讲。

![蓝图风格信息图 (infographic)：症状、诊断、原因、修复，以及 5 秒重启与 3 秒预算的对照](../imgs/261112-hermes-discord-timeout.png)

## 症状 (symptom)

在 Discord 里向 Hermes 机器人发送 `/status`，返回的是：

> **「The application did not respond」**

命令明明白白地注册着，机器人的头像也显示在线，这正是误导人的地方：斜杠命令 (slash command) 存在 Discord 的注册表 (registry) 里，而不在运行中的进程里，所以网关已经停了，命令依然可见。真正缺的，是 Discord 等待的那三秒里该有的那一条连接。

## 排查过程 (diagnostic trail)

### 第 1 步：单元 (unit) 与日志 (journal)

在 VPS 上检查了服务状态和用户日志 (user journal)：

```bash
systemctl --user status hermes-gateway.service
journalctl --user -u hermes-gateway -n 50 --no-pager
```

服务的状态只显示 `active (running)` 了 7 秒，而 systemd 管理器的 PID 在不停更换（`112863` → `113122` → `113422` → `113650`），每次都伴随一轮 `Stopping` → `Shutdown context: signal=SIGTERM … parent_name=systemd` → `Stopped`：

```text
Nov 11 23:34:32 systemd[112863]: Started hermes-gateway.service
Nov 11 23:35:02 systemd[112863]: Stopping hermes-gateway.service
Nov 11 23:35:05 systemd[112863]: Stopped hermes-gateway.service
Nov 11 23:37:50 systemd[113122]: Started hermes-gateway.service
Nov 11 23:38:17 systemd[113122]: Stopping hermes-gateway.service
Nov 11 23:38:20 systemd[113122]: Stopped hermes-gateway.service
```

**管理器 (manager) 的 PID 在变，就是线索**：每个新数字都是一次新的 `user@1000.service`，由一次登录创建，在注销时销毁。这个单元从来不是自己在崩溃里打转，它是被管理器一起带下去的。

其中有一轮不一样。在 `23:37:52`，服务以 `Main process exited, code=killed, status=10/USR1` 结束，随后是 `Failed with result 'signal'`，systemd 安排了一次重启。`USR1` 正是这个单元自己用来做重载 (reload) 的信号：

```ini
ExecReload=/bin/kill -USR1 $MAINPID
```

所以那段时间窗内的几次重启里，三次是会话被拆除，一次是重载把进程杀掉、而不是真的重载。这第二种失败值得单独点名——它是应用层的缺陷，不是会话问题的症状；把一切都归咎于会话，就会把它藏起来。

因此根因是会话生命周期，而不是应用的缺陷：没有常驻 (linger) 时，`systemd-logind` 会在最后一个会话结束时停掉用户管理器，单元随之死亡。这台主机上的 `KillUserProcesses=false` 救不了它，因为这个设置管的是会话作用域 (session scope)，而网关住在用户管理器的 cgroup（control group，控制组）里，不在会话作用域里。

### 第 2 步：Hermes 自己的日志

检查了 `~/.hermes/logs/` 里 Hermes 原生的日志文件：

```bash
tail -n 60 ~/.hermes/logs/gateway.log
```

`QuantaLatticeBot#5613` 连接得很干净（`✓ discord connected`），斜杠命令集合也已经同步过，所以 Discord 这一侧没有问题。连接过程干净，并不能单独证明原因是外部的，但它排除了最明显的那几种：令牌 (token) 失效、反复重新注册、启动时崩溃。

日志里并非没有 traceback（堆栈回溯）。唯一存在的 traceback 是重试过的上游错误——来自模型提供方的 `openai.RateLimitError: 429`——以及 `gateway-exit-diag.log` 里的 `SystemExit: 75` 记录，那是计划内的重启。它们没有一个让网关终止；停止来自进程之外。

### 第 3 步：启用常驻 (linger)

为用户 `jeff` 启用持久的后台执行：

```bash
sudo loginctl enable-linger jeff
```

这会创建 `/var/lib/systemd/linger/jeff`，提示 `systemd-logind` 在开机时启动 `user@1000.service`，并在没有活动会话时保持它运行——7×24，不需要任何 SSH 连接。

在日志里能看见这条命令被执行了两次，`23:43:17` 和 `23:44:44`；生效的是第二次，与文件的 mtime（修改时间）一致。

### 第 4 步：实时验证

在 Discord 里调用 `/status` 的同时，实时监视网关日志与错误日志：

```bash
tail -f ~/.hermes/logs/gateway.log ~/.hermes/logs/errors.log
```

```text
2026-11-11 23:45:28,754 INFO hermes_plugins.platforms__discord.adapter: [Discord] slash '/status' invoked by user=j3ffyang id=UmQucrinLLRFKyVivC channel=RVddGqnLbvVlEpbnIOd guild=None
2026-11-11 23:45:29,139 INFO gateway.platforms.base: [Discord] Sending response (411 chars) to RVddGqnLbvVlEpbnIOd
```

注：为保护隐私，用户 ID 和频道 ID 已替换为等长随机字母。同一频道 ID 的替代值保持一致。

Hermes 收到了 `/status`，并在 **0.385 秒**内送出 411 个字符的回复——稳稳落在 Discord 的三秒窗口之内，超时横幅消失了。

## 为什么用 linger，而不是系统级单元 (system unit)

一个独立的系统级单元（`/etc/systemd/system/hermes-gateway.service`，配 `User=jeff`）是服务器守护进程更常规的答案，它也把会话问题整个消掉了。代价是它带来另一套工作：单元搬到了系统日志里，环境变量得在没有用户会话的情况下写清楚，也失去了对用户 D-Bus 会话总线 (session bus) 的访问。

对一台只有单用户、只跑一个机器人的 VPS 来说，linger 是更小的改动。它让单元文件原封不动地留在 Hermes 安装的位置，保留 `systemctl --user` 作为管理界面，代价只是一条命令。权衡之处在于：只要机器开着，机器人就在运行，哪怕没人在线——而这正是目的。

## 区分故障与计划内重启

这个单元设了 `SuccessExitStatus=75` 和 `RestartForceExitStatus=75`，而 Hermes 在有意重启自己时会以 `75` 退出。所以重启计数 (restart counter) 往上涨，本身并不等于故障。11 月 26 日网关在一分钟内两次以 `75` 退出，两次都回来了，并从那天早上 `04:07` 起一直运行到现在。

真正的故障长得不一样：`Failed with result 'signal'`、`75` 或 `78` 之外的退出状态，或者单元因为用户管理器被停掉而整个消失。在不同登录之间检查 `systemctl --user show -p MainPID`——如果这个数字变了，会话拆除又回来了。

## 这次没有修好的部分

当免费的模型满载时，网关仍会记录来自上游模型提供方的 `429` 限流 (rate limit) 错误。那些错误会被重试，与 Discord 的超时无关。它们值得盯着，因为重试期间，需要模型的斜杠命令会变慢——但不会被 Discord 拒之门外，因为确认应答 (acknowledgement) 与实际回答是分开的。

## 维护命令

- **查看服务实时状态：**

  ```bash
  systemctl --user status hermes-gateway.service
  ```

- **确认管理器没有被反复回收：**

  ```bash
  systemctl --user show -p MainPID hermes-gateway.service
  ```

- **修改配置后重启网关：**

  ```bash
  systemctl --user restart hermes-gateway.service
  ```

- **监视网关实时日志：**

  ```bash
  tail -f ~/.hermes/logs/gateway.log
  ```

- **核对持久化设置：**

  ```bash
  systemctl --user is-enabled hermes-gateway.service && loginctl show-user jeff -p Linger
  ```

- **从登录这一侧读取流量：**

  ```bash
  journalctl -u user@1000.service
  ```

  最后这条读的是一个*系统*单元，因此需要属于 `systemd-journal`（或 `adm`）组。没有的话，`journalctl` 只会打印一行提示、没有任何条目；上文引用的 `Stopping`/`Stopped` 那些行，是通过 `journalctl --user` 看到的。

## 验证了什么，没验证什么

- 常驻已开启：`Linger=yes`、`State=active`，标记文件的时间是 `2026-11-11 23:44:44 UTC`。
- 单元已启用，`WantedBy=default.target`，配置为 `Restart=always` 与 `RestartSec=5`。
- 网关从 11 月 11 日一直到 11 月 26 日没有重启，此后持续运行。
- 开机自启只是*配置好了*，尚未*实际观察到*：主机上次启动是在 11 月 5 日，那时 linger 还不存在。

btw, i use arch
