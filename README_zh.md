# ai_thoughts

[English](README.md)

中英双语（English · 中文）文章与随笔合集，涵盖三大领域：**技术**（OpenClaw 🦞 与 Hermes Agent ⚕ 的实战体验、隐私、知识管理）、**历史**、以及**文化与哲思**（摩托车文化、不同文化如何面对死亡、"未知的未知"）。内容涵盖实操指南（自定义技能开发、自托管部署加固），以及更具个人色彩的写作（个人创业、骑行文化）。

每篇文章的配图存放于 [`imgs/`](imgs/) 子目录，沿用与文章相同的 `YYMMDD-slug` 命名规范。

本仓库自研的 OpenCode 技能会在每次推送时自动发布到 [ClawHub](https://clawhub.ai/j3ffyang)——下方"已发布技能"表格逐项列出。

---

## 目录

### 一、第二大脑与知识管理

| 文章 | 简介 |
|---|---|
| [flight-fare-watch-design](docs/261214-flight-fare-watch-design.md) · [航班票价观察：设计蓝图](docs/261214-flight-fare-watch-design-zh-hans.md) | flight-fare-watch 技能的构建蓝图——九个阶段、精确的 CLI 默认值与错误字符串、数据与输出契约、过滤器、中位数基线，以及让文档与代码保持一致的文档漂移检查；附蓝图风格信息图 |
| [What a Session Forgets](docs/261119-codify-work-skill.md) · [一场会话结束后，什么会被忘掉？](docs/261119-codify-work-skill-zh-hans.md) | 用两次会话测试 codify-work：不用再纠正一次，新的智能体还能把同一件事做对吗？ |
| [obsidian-karpathy-llm](docs/260721-obsidian-karpathy-llm.md) | 让个人笔记可被本地大模型检索问答——全程本地，无需云端与 API 密钥 |
| [obsidian-karpathy-llm](docs/260721-obsidian-karpathy-llm-chn.md) | 用 Obsidian + Karpathy LLM Wiki + Ollama 打造本地 AI 知识库（简体中文） |
| [ollama-gpu](docs/260716-ollama-gpu.md) | 在Arch Linux上以AMD GPU（GPD Win 4）运行Ollama——排查GPU利用率过低并切换到ROCm版本 |
| [2nd-brain-design](docs/260710-2nd-brain-design.md) | 基于Obsidian的中英双语AI知识助手（"第二大脑"）设计文档——架构、里程碑与技术栈 |

### 二、跨平台与比较

| 文章 | 简介 |
|---|---|
| [agent-memory-runbook](docs/261121-agent-memory-runbook.md) · [智能体记忆运行手册：Hermes 与 OpenCode（简体）](docs/261121-agent-memory-runbook-zh-hans.md) · [智慧體記憶執行手冊：Hermes 與 OpenCode（繁體）](docs/261121-agent-memory-runbook-zh-hant.md) | 把智能体的会话历史变成能活过会话的记忆的流程，覆盖 Hermes 与 OpenCode——「推」与「拉」两层、2,200 与 1,375 字符预算与写入闸门、OpenCode 的 instructions 槽位、五步蒸馏循环，以及诚实的边界；附蓝图风格信息图 |
| [where-agent-capability](docs/261119-where-agent-capability-comes-from.md) · [智能体能带到下一场会话的能力，从哪里来？](docs/261119-where-agent-capability-comes-from-zh-hans.md) | 删掉 366 场会话、34,262 条消息、607 MB 对话记录之后还剩下什么，以及为什么——规则、技能、文档与提交信息才是智能体持久能力的所在，而不是聊天记录；横跨 OpenCode、OpenClaw 与 Hermes |
| [skill-vs-mcp](docs/261111-skill-vs-mcp.md) · [技能还是 MCP 服务器](docs/261111-skill-vs-mcp-zh-hans.md) | 技能还是 MCP 服务器？同一件事用两种方式各建一遍——流程对能力，各自在创建、上下文和运行上要付什么代价，为什么把一个服务器打包起来只是部署上的选择而不是安全收益，以及决定它的四个问题 |
| [what-i-tell-my-team-about-ai](docs/261104-what-i-tell-my-team-about-ai.md) · [我告诉团队关于 AI 的那些话](docs/261104-what-i-tell-my-team-about-ai-zh-hans.md) | 我给团队的 AI 使用规则：许可不是问题，可解释性才是——解释不清的东西不能交付、掌控运行框架、先小后大，以及为自己留一份 SKILL.md 并警惕它的三种失效；附手绘风格信息图 |
| [memory-md-budget](docs/261101-memory-md.md) · [MEMORY.md 是预算，不是文档](docs/261101-memory-md-zh-hans.md) | 为什么 MEMORY.md 是一份提示词预算而不是文档——Claude Code、OpenClaw、Codex 与 Hermes 在会话开始时各自限制了什么、由谁执行、如何在 OpenCode 里自己搭出这个槽位、什么时候不该建，以及为什么记忆文件绝不能放在会公开发布的仓库里；附蓝图风格信息图 |
| [agent-not-model](docs/261022-agent-not-model.md) · [智能体，而非模型](docs/261022-agent-not-model-zh-hans.md) | 为什么模型是整条技术栈里最不有趣的部分——把基准测试当作营销、与 GPT-5.2 相差二十分之一的价格对比、图书管理员递给你五本书还是一车三十本、智能体循环的一轮，以及指令所栖身的三个文件；附手绘风格信息图 |
| [ste100-agent-instructions](docs/261019-ste100-agent-instructions.md) · [ASD-STE100：规则，而非词语](docs/261019-ste100-agent-instructions-zh-hans.md) | 面向智能体指令的 ASD-STE100 简化技术英语——标准的历史与规则、三个实例、对两份规则文件所做的 linter 前后测量，以及一个不把散文语感压平的技能；附视觉总结信息图 |
| [brave-leo-local-data](docs/261013-brave-leo-local-data.md) · [Brave 的 Leo AI 把你的数据存放在哪里？](docs/261013-brave-leo-local-data-zh-hans.md) | 深入 Brave Leo 的本地存储——AIChat 这一个 SQLite 数据库、存放对话/页面/搜索来源的数据表、静止加密为何在缺少密钥环时退回硬编码密钥、这份结构化的本地数据还能拿做什么，以及为什么把它在团队范围内收割并不值得 |
| [what-to-know-work-with-ai](docs/260922-what-to-know-work-with-ai.md) · [与 AI 智能体高效协作，你应该懂些什么？](docs/260922-what-to-know-work-with-ai-zh-hans.md) | 与 AI 智能体高效协作真正需要知道什么——把期望说清是用户的责任；有用的技能（Markdown、技能、Python、YAML/GitHub Actions、Git、Linux、AGENTS.md/SKILL.md）；为何“补丁摞补丁”的智能体代码会变得无法维护；以及绝不单独交出去的四件事 |
| [agent-session-persistence](docs/260920-agent-session-persistence.md) · [OpenCode 中的智能体会话持久化](docs/260920-agent-session-persistence-chn.md) | OpenCode 编码智能体的会话存在磁盘何处、如何恢复——单一 SQLite 存储及其内容（模式与计数）、在团队规模下它变成的业务数据、上下文压缩、自动清理，以及如何备份 |
| [opencode-create-skill-onfly](docs/260906-opencode-create-skill-onfly.md) · [opencode-create-skill-onfly](docs/260906-opencode-create-skill-onfly-chn.md) | 随手创建 SKILL.md、AGENTS.md 和 PERSONA.md，而不是去淘别人的技能——三个自定义层次、日复一日使用得来的真实好处，以及作为日常智能体的 OpenCode |
| [agents-md-not-a-persona](docs/260821-agents-md-not-a-persona.md) · [AGENTS.md 不是人格设定](docs/260821-agents-md-not-a-persona-chn.md) | AGENTS.md 不是人格设定——它是一部用伤疤写成的宪章：每条规则追溯到真实事故（自克隆仓库、撒谎的文档、提示洪水），不绑定特定工具的通用法则 |
| [zhihu-skill-opencode](docs/260815-zhihu-config-in-opencode.md) · [zhihu-skill-opencode_chn](docs/260815-zhihu-config-in-opencode-chn.md) | 在 OpenCode 中安装 zhihu 技能与官方 zhihu-cli 的全程记录——包括无头环境下密钥链不可用时通过 ZHIHU_ACCESS_SECRET 完成认证的路径 |
| [AGENTS + opencode.jsonc 架构](docs/260811-agents-opencode-config.md) · [AGENTS + opencode.jsonc 架构（中文）](docs/260811-agents-opencode-config-chn.md) | OpenCode AGENTS.md 与 opencode.jsonc 架构、优先级与工作流：双配置表面如何加载、消解冲突、评估权限并在子模块上下文隔离墙间运作；对照 anomalyco/opencode 源码 HEAD e11dbd0 严格复核。 |
| [port-skill-to-opencode](docs/260811-port-skill-to-opencode.md) · [port-skill-to-opencode](docs/260811-port-skill-to-opencode-chn.md) | 将现有 Hermes Agent 技能移植到 OpenCode——复制文件夹、重写 frontmatter、修正路径并测试路由器 |
| [opencode-git-underrated](docs/260809-opencode-git-underrated.md) | 一位用了十五年 git 的用户，如何在两天内用 OpenCode 产出比过去多数年份更多的自动化——9 步思维流循环、分工与复利架构 |
| [opencode-git-underrated_chn](docs/260809-opencode-git-underrated-chn.md) | OpenCode + Git：被低估的组合——十五年 git 老手两天内构建的自动化系统与思维流循环（简体中文） |
| [ai-agent-collaboration](docs/260808-ai-agent-collaboration.md) · [ai-agent-collaboration_chn](docs/260808-ai-agent-collaboration-chn.md) | 跨三个仓库自动发布技能到 ClawHub 的真实实践——关于 AGENTS.md、SKILL.md、项目边界与 AI 协作架构的启发 |
| [opencode-is-best](docs/260802-opencode-is-best.md) · [opencode-is-best_chn](docs/260802-opencode-is-best-chn.md) | 免供应商锁定、big-pickle 模型、可执行的规范约定与 OpenRouter 统一计费——为什么这套方案最合我意 |
| [ai-combination](docs/260701-ai-combination2.md) | 优化AI使用方式：从豆包用户到进阶用户——组合 OpenRouter、OpenCode 与 Hermes/OpenClaw 的 SKILL.md 工作流 |
| [ai-combination_chn](docs/260701-ai-combination2-chn.md) | 豆包用户到 AI 进阶用户：OpenRouter + OpenCode + AI Agent 组合策略（简体中文） |
| [opencode-vs-claude-code](docs/260513-choose-cc-opencode.md) | OpenCode与Claude Code的比较：用于运行Claude Opus和其他模型（中英双语） |
| [opencode-vs-claude-code_chn](docs/260513-choose-cc-opencode-chn.md) | OpenCode 与 Claude Code 对比（简体中文） |
| [engageOpenClaw](docs/260420-engage-openclaw.md) | 使用OpenClaw与Hermes三个月后的复盘：多步骤AI任务编排与章节配图生成工作流 |

### 三、个人技术、隐私与游戏

| 文章 | 简介 |
|---|---|
| [Your OpenCode Conversations Are One SQLite File](docs/261119-backup-opencode-sqlite-sessions.md) · [OpenCode：你的所有对话，都在一个 SQLite 文件里（简体）](docs/261119-backup-opencode-sqlite-sessions-zh-hans.md) · [OpenCode：你的所有對話，都在一個 SQLite 檔案裡（繁體）](docs/261119-backup-opencode-sqlite-sessions-zh-hant.md) | 备份正在使用的 OpenCode SQLite 数据库，验证恢复后的对话，并在迁移项目后修正会话路径。 |
| [projecting-a-page-onto-another-machine](docs/261110-projecting-a-page-onto-another-machine.md) · [把页面投射到另一台机器](docs/261110-projecting-a-page-onto-another-machine-zh-hans.md) | 把 Plex 页面全屏投射到第二台笔记本、走 SSH——一句话目标背后的四个故障（被污染的 DNS 应答、Firefox 缺少代理开关、Hyprland 的 Lua 派发器、v2rayN 只支持 X11）、第五个静音症状，以及把这些都藏起来的 390 行本地 MCP |
| [medical-record-review](docs/261021-medical-record-review.md) · [智能体可以审计的健康档案](docs/261021-medical-record-review-zh-hans.md) | 一套两层技能，用于 AI 辅助复阅个人与家庭病历：只追加的数据行、冲突协议、变更闸门、证据分级——以及它仍然做不到什么的诚实清单 |
| [cursor-to-vscodium](docs/261014-cursor-to-vscodium.md) · [用一个最小化的 VSCodium AppImage 取代 Cursor](docs/261014-cursor-to-vscodium-zh-hans.md) | 用 VSCodium AppImage 加三个 Open VSX 扩展取代 Cursor——文件树里的 git 状态标记、Vim 键位、内置预览中的 Mermaid 与本地 PlantUML；为什么 Cursor 的强制智能体与后端路由才是真正的问题、还剩多少遥测面、让编辑器保持惰性的设置，以及诚实的 795 MiB Electron 体积与一步卸载；附视觉总结信息图 |
| [unix-is-art](docs/261011-unix-is-art.md) · [Unix 是艺术](docs/261011-unix-is-art-zh-hans.md) | 一篇把 Unix 哲学当作美学的个人随笔——它从 1974 到 2004 年的历史（Thompson 与 Ritchie、McIlroy、Kernighan 与 Pike、Raymond）、它背后的思想与对它的批评、对 Dennis Ritchie 的纪念，以及 Unix 如何塑造了我 |
| [secret-handling](docs/261009-secret-handling.md) · [把机密挡在 Git 之外](docs/261009-secret-handling-zh-hans.md) | 一份让机密远离 git 的简短清单——为什么已提交的机密就已泄露、该补上哪些 .gitignore 模式、该在哪里声明政策（README、AGENTS.md），以及三条用来验证没有东西在藏匿的命令；附视觉总结信息图 |
| [encrypt-linux](docs/261002-encrypt-linux.md) · [加密 Linux：从一次入侵到 LUKS 与 Veracrypt](docs/261002-encrypt-linux-zh-hans.md) | 一段个人 Linux 安全故事——20 多年前的一次入侵如何把我从检测篡改（tripwire）推向预防它：LUKS 全盘加密（xfs 根分区、明文的 /boot）、Veracrypt USB 卷、威胁模型及其诚实的边界、AES-NI 开销、TRIM，以及两块加密磁盘之间的每日 rsync 备份；附视觉总结信息图 |
| [brisova-malware-analysis](docs/260929-brisova-malware-analysis.md) · [Brisova 恶意构建期载荷剖析](docs/260929-brisova-malware-analysis-chn.md) | 剖析一次恶意 GitHub 仓库邀请：一个混淆的 Tailwind/PostCSS 插件在构建期执行 npm install sql.js socket.io-client form-data axios，并加载 C2/凭据窃取工具集——含静态分析与沙箱动态分析、零信任处置策略及完整 IoC；附视觉总结信息图 |
| [play-rdr2-with-opencode](docs/260921-play-rdr2-with-opencode.md) · [和 AI 智能体一起玩《荒野大镖客 2》](docs/260921-play-rdr2-with-opencode-chn.md) | 和 AI 智能体一起玩《荒野大镖客 2》——在 OpenCode 中用自定义技能与 AGENTS.md 记录一次通关，运行于 Arch Linux + Steam/Proton |
| [rdr2-ch2-playthrough-notes](docs/260921-rdr2-ch2-playthrough.md) · [《荒野大镖客 2》第二章通关笔记](docs/260921-rdr2-ch2-playthrough-chn.md) | 工作参考：《荒野大镖客 2》第二章通关笔记——金条、传奇动物、饰品、抢劫与挑战，由 rdr2-playthrough 技能维护 |
| [lossless-pptx-extraction](docs/260919-lossless-pptx-extraction.md) · [无损提取 PPTX](docs/260919-lossless-pptx-extraction-chn.md) | 工程深潜：把 PowerPoint 演示文稿完整提取为 Markdown——OOXML 形状遍历、内容与版式装饰及不可渲染对象的区分、五点无损审计，以及为何这条流水线选择本地运行而非 CI |
| [happy-birthday-linux](docs/260828-happy-birthday-linux-from-aix-to-arch.md) · [生日快乐，Linux](docs/260828-happy-birthday-linux-from-aix-to-arch-chn.md) | 三十五年的 Linux 个人旅程——从 IBM 的 AIX 起步、被入侵后养成安全习惯、兜兜转转的发行版岁月最终停在 Arch，如今每一台机器都是 Arch Linux；附视觉总结信息图 |
| [arch-hyprland-gpd-win4-egpu](docs/260807-gpd-dual-amd-gpu.md) · [arch-hyprland-gpd-win4-egpu_chn](docs/260807-gpd-dual-amd-gpu-chn.md) | 掌机上的双 AMD GPU（iGPU + eGPU，OCuLink 连接 RX 7600M XT）渲染卸载指南——验证命令、稳定 DRM 符号链接与调整日志 |
| [brave-browser-privacy](docs/260706-brave-post.md) | 为什么我选择Brave的深度分析：本地密钥管理、Shields隐私防护、WebRTC控制与Tor集成（英文） |
| [brave-browser-privacy](docs/260706-brave-post-chn.md) | 為什麼我開始使用Brave的深度分析：本地密鑰管理、隱私防護、WebRTC控制及Tor整合（繁體中文） |
| [immutable-os-strategy](docs/260622-immutable-os.md) | "不可变操作系统"选型策略——为何一位使用Linux四分之一世纪的老用户坚持原生Arch与Debian LTS，而非Bazzite/Silverblue |
| [dcs-joystick-tuning](docs/260620-dcs-joystick-tuning.md) | DCS World新手入门指南：VKB Gladiator NXT EVO摇杆 + 无数字键盘的键位映射、游戏模式飞行与摇杆轴调校 |

### 四、Hermes Agent ⚕

| 文章 | 简介 |
|---|---|
| [hermes-discord-timeout](docs/261112-discord-not-response.md) · [当 Hermes 在 Discord 上不再回应](docs/261112-discord-not-response-zh-hans.md) | 排查 Discord 斜杠命令不再应答——systemd 用户服务随每次 SSH 注销被拆掉、暴露问题的管理器 PID 变化、5 秒重启撞上 3 秒窗口，以及一条修好它的命令；附蓝图风格信息图 |
| [tradingview-mcp](docs/261111-tradingview-mcp.md) · [一个 TradingView MCP：三个工具，一条没有文档的端点](docs/261111-tradingview-mcp-zh-hans.md) | 在一个没有文档的扫描器端点上搭 TradingView MCP——三个只读工具、四个库按维护状态对比，以及让第一版悄悄出错的三处缺陷；附蓝图风格信息图 |
| [hermes-guest-hardening](docs/261108-hermes-guest-hardening.md) · [机器人以你的身份运作：为访客加固 Hermes Agent](docs/261108-hermes-guest-hardening-zh-hans.md) | 一位成员向机器人要技能，它就在 ~/.hermes 里写了一个——为什么消息机器人不是独立用户、Discord 上的五个工具集、把安装暂存起来的写入闸门、私信与频道分开的命令拆分，以及那个不会出声的失败；附蓝图风格信息图 |
| [hermes-discord-private](docs/261107-hermes-discord-integration.md) · [私有 Hermes Agent 接入 Discord](docs/261107-hermes-discord-integration-zh-hans.md) | 在 VPS 上把 Hermes Agent 私有地接入 Discord——Google Chat 为何需要 Business 级 Workspace 账号、只有所有者能安装的应用、按角色授予可见性的私有频道、决定谁能摸到机器人的四道关卡，以及工具管不住的命令面；附蓝图风格信息图 |
| [hermes-skill-index](docs/261105-hermes-skill-index.md) · [在 Hermes 里关掉你永远不会用的技能](docs/261105-hermes-skill-index-zh-hans.md) | 为什么 Hermes 在你开口之前就加载技能描述——3k 词元的索引、停用一个分类到底省下什么（是词元，从来不是兆字节），以及索引让你忽略的两种更大成本：工具 schema 与插件；附蓝图风格信息图 |
| [hermes-cleanup](docs/260731-hermes-cleanup.md) · [hermes-cleanup_chn](docs/260731-hermes-cleanup-chn.md) | 查看已启用技能、退出内置技能、随时可回退——给 Hermes Agent 减负 |
| [hermes-backup](docs/260528-hermes-backup.md) | 使用Hermes内置CLI备份数据的操作指南——全量快照、快速备份与恢复流程 |
| [hermes-backup_chn](docs/260528-hermes-backup-chn.md) | 备份 Hermes Agent 的中文指南，涵盖全量快照、快速备份与恢复步骤（简体中文） |
| [hermes-perftips](docs/260518-hermes-perftips.md) | Hermes Agent Tips & Best Practices Summary |
| [hermes-perftips_chn](docs/260518-hermes-perftips-chn.md) | Hermes 使用技巧与最佳实践（简体中文） |
| [hermes-persona-soul](docs/260513-hermes-persona-soul.md) | 关于配置Hermes Agent的SOUL.md以定义代理身份、语气和边界的实用指南 |
| [hermes-persona-soul_chn](docs/260513-hermes-persona-soul-chn.md) | Hermes Agent SOUL.md 人格配置实战指南（简体中文） |
| [hermes-connect-models](docs/260506-hermes-connect-models.md) | 寻宝：Hermes Agent ⚕ 连接免费模型 |
| [hermes-connect-models_chn](docs/260506-hermes-connect-models-chn.md) | 探索 Hermes Agent 连接免费模型的寻宝之旅（简体中文） |
| [hermes-SOUL-annotated](docs/260505-hermes-soul.md) | Tony Simons 爆火的 170 行 SOUL.md 深度解读——为何 SOUL.md 让 Hermes 更像一个队友 |
| [hermes-SOUL-annotated_chn](docs/260505-hermes-soul-chn.md) | Hermes 的 170 行 SOUL.md 深度解读（简体中文） |
| [hermes-github](docs/260504-hermes-github.md) | Hermes Agent: 10 GitHub Repos to Stress-Test It |
| [hermes-custom-skill-install](docs/260429-custom-skill-hermes.md) | 从GitHub安装自定义Hermes SKILL.md的端到端验证流程，含实测命令、示例与现场安装演练 |
| [hermes-custom-skill-install_chn](docs/260429-custom-skill-hermes-chn.md) | 从 GitHub 安装自定义 Hermes SKILL.md 的完整实操流程（简体中文） |
| [hermes-update-err](docs/260423-hermes-update-err.md) | 排查Hermes TUI构建失败问题：根因为根目录package.json格式错误 |
| [hermes-connect-nvidiamodel-openrouter](docs/260421-hermes-connect-nvidiamodel-openrouter.md) | 将Hermes接入OpenRouter上的Nvidia Nemotron免费模型，含主备模型配置 |
| [hermes-openrouter-elephant-alpha](docs/260414-hermes-elephant-alpha.md) | 将Hermes接入OpenRouter免费Elephant-Alpha模型的实操指南（作为OpenClaw的替代方案），含WhatsApp集成与多用户配置 |
| [hermes-openrouter-elephant-alpha_chn](docs/260414-hermes-elephant-alpha-chn.md) | 使用 Hermes 连接 OpenRouter 免费 Elephant-Alpha 模型的配置指南（简体中文） |

### 五、历史、文化与哲思

| 文章 | 简介 |
|---|---|
| [terminal-is-an-art](docs/260811-terminal-is-an-art.md) · [terminal-is-an-art](docs/260811-terminal-is-an-art-chn.md) | 近30年Unix/Linux经验凝练：命令行为何是艺术——简单、直接、诚实、强大、通用，且作为AI智能体的原生界面仍在进化 |
| [unknown-unknowns](docs/260722-unknown-unknowns2.md) | 关于知识四种类型的个人随笔——已知的已知、已知的未知、未知的已知，以及塑造我们人生的"未知的未知" |
| [unknown-unknowns](docs/260722-unknown-unknowns2-chn.md) | 不知道自己不知道的事——知识的四种类型（简体中文） |

### 六、一人企业与个人随笔

| 文章 | 简介 |
|---|---|
| [raindrop-bookmark-manager](docs/260606-raindrop.md) | Raindrop.io 书签管理工具的使用笔记——隐私、安全与开源客户端 |
| [raindrop-bookmark-manager](docs/260606-raindrop-chn.md) | 书签管理器 Raindrop.io 的隐私、安全与开源客户端使用笔记（简体中文） |
| [tech-conversation](docs/260521-tech-interview.md) | 技术问答对话（非面试）：AI Agent 日常工作流——思维模式、环境准备、技能、提示词、工作方式与安全 |
| [tech-conversation](docs/260521-tech-interview-chn.md) | 技术问答对话（非面试）：AI Agent 日常工作流（简体中文） |
| [engage-ai](docs/260420-engage-ai.md) | Claude工具使用笔记与面向开发者的AI效率提升技巧 |
| [the-timeless-allure-of-motorcycle-riding](docs/260323-the-timeless-allure-of-motorcycle-riding.md) | 摩托车文化、历史与骑行风格英文文章 |
| [timeless-allure-motorcycle-riding](docs/260323-timeless-allure-motorcycle-riding-chn.md) | 摩托车骑行主题文章中文重写版，附各章节配图 |
| [一人公司](docs/260317-illustrated.md) | 借助AI创办一人企业的图文指南——六个步骤、推荐技术栈与90天路线图（中文） |

### 七、OpenClaw 🦞 平台

| 文章 | 简介 |
|---|---|
| [openclaw-update](docs/260525-openclaw-update.md) | OpenClaw平台最近的更新和发展 |
| [openclaw-custom-skills_chn](docs/260407-openclaw-custom-skills-chn.md) | OpenClaw 自定义技能从构建到发布 ClawHub 的完整教程（简体中文） |
| [openclaw-custom-skills](docs/260406-openclaw-custom-skills.md) | 在ClawHub上构建、校验、测试与发布自定义技能的完整教程 |
| [openclaw-security](docs/260327-openclaw-security.md) | OpenClaw安全审计：真实事件、已知漏洞及面向自托管用户的分级加固清单（中文） |
| [openclaw-security_eng](docs/260327-openclaw-security-eng.md) | OpenClaw安全审计英文版：真实事件、已知漏洞及自托管用户加固清单 |
| [openclawActivity2](docs/260320-openclaw-activity2.md) | 近期OpenClaw使用记录：安装配置与日常活动日志 |
| [openclaw-thoughts](docs/260313-openclaw-thoughts.md) | 将OpenClaw作为本地AI代理平台运行的个人笔记：可组合性、技能与实战心得（中文） |

### 八、已发布技能（ClawHub）

在本仓库中开发，每次推送时自动发布到 [ClawHub](https://clawhub.ai/j3ffyang) 上。归档到 `.opencode/library/` 的技能同样列出，其 ClawHub 页面仍然有效。

| 技能 | 简介 |
|---|---|
| [security-writeup-bad-effects](https://clawhub.ai/j3ffyang/skills/security-writeup-bad-effects) | Add a plain per-section "Bad effect:" statement to each section of a defensive security or incident-analysis write-up, naming the concrete harm and the failure mode. Use when reviewing or finishing a security/analysis article (e.g. a malware dissection) or when the user asks what the bad effect of a section is or wants each section annotated. |
| [skills-hub-publish](https://clawhub.ai/j3ffyang/skills/skills-hub-publish) | Publish this repository's skills to skills-hub.ai through the official CLI. Use when the user asks to publish skills to skills-hub, preview what would upload, check registry status, or add the required category to skill frontmatter. It never uploads without a dry-run plan and explicit approval. |
| [resize-for-banner](https://clawhub.ai/j3ffyang/skills/resize-for-banner) | Resize an image into a Twitter/X header banner (5:2, 1500x600) using ImageMagick. The image is rescaled to fit and the leftover space is padded black — never cropped, so no content is lost. Use when the user wants a Twitter/X banner for an article or infographic. Twitter/X is the only target: LinkedIn and blog headers accept the original image, so never generate a derivative for them. Never overwrites the original — writes a new file in `imgs/banners/`. |
| [mac-remote](https://clawhub.ai/j3ffyang/skills/mac-remote) | Inspect or administer a macOS machine over SSH, on the LAN or through a reverse tunnel. Every command requires explicit approval before execution, including read-only checks. Use for health reports, app launches, VSCodium workspace setup, SSH UI automation, screenshot permissions, app removal, and tunnel diagnosis. |
| [rental-property-sell-or-hold](https://clawhub.ai/j3ffyang/skills/rental-property-sell-or-hold) | Review and analyze a personal sell-or-hold decision for rental property against a stock or fixed-income alternative. Use when the user asks whether to sell rental condos or houses and move the money into investments, when comparing rent yield with fixed income, when modeling a 3-year sell-or-hold scenario with break-even returns, or when checking a personal investment assessment document. Covers Canadian tax concepts (Capital Cost Allowance (CCA), terminal loss, principal residence, personal-use losses) where the owner is a Canadian resident. Triggers: sell or hold, rental yield, net yield, cash flow, break-even, condo, strata fee, property tax, CCA, fixed income, ETF, concentration, 售房, 持有, 租金收益率, 固定收益. |
| [read-image](https://clawhub.ai/j3ffyang/skills/read-image) | Generate textual descriptions of one or more images when the current session model (e.g. opencode/big-pickle) has no image input, by delegating to a vision-capable model on OpenRouter via `opencode run` with --file. Use when the user drops photos into imgs/, asks "can you read/describe these images", or an image needs a description for an article, portfolio, infographic, or video pipeline. Related terms: 看图, 描述图片, image description, vision model, glm-4.6v, --file. |
| [publish-skills-clawhub](https://clawhub.ai/j3ffyang/skills/publish-skills) | Publish approved skills to ClawHub through GitHub Actions. Use for skill publication, scoped release previews, registry verification, and publish failures. |
| [normalize-whitespace](https://clawhub.ai/j3ffyang/skills/normalize-whitespace) | Normalize indentation of a large reference text document (e.g. README.md) to a consistent TAB style while keeping content byte-identical. Use when asked to fix inconsistent leading spaces, align command blocks, or clean indentation spread across hundreds of lines in a prose-heavy, single-fence document. Built from the 2026-09 instguid README.md normalization session. |
| [medical-record-review](https://clawhub.ai/j3ffyang/skills/medical-record-review) | Review personal or family health records (lab results, imaging, prescriptions, medication, symptom notes): compare every metric across the full history, draw time trends, report and track data conflicts, grade evidence, and highlight clinical risks. Generic layer — it contains no patient data. The project layer injects the profile and all paths. Triggers: health record, medical record, lab result, bloodtest, imaging, prescription, medication, symptom, trend, review, analysis, intake, index, registry, merge, rename, audit, 健康档案, 化验, 处方, 用药, 趋势, 复阅, 分析, 建档, 整理, 合并, 更名, 审计, 注册表. Never diagnose, never prescribe, never edit source data.  |
| [md-to-twitter](https://clawhub.ai/j3ffyang/skills/md-to-twitter) | Convert a Markdown article into an X Article: an HTML body with real headings, lists and code, plus an ordered asset manifest and paste instructions. Tables become bullet lists by default. Use when the user wants to publish long-form content to X, prepare an X Article, or paste an article into X. |
| [md-to-medium](https://clawhub.ai/j3ffyang/skills/md-to-medium) | Convert a Markdown article into an HTML fragment Medium's story editor accepts on paste. Medium deletes any image whose source is a data: URI, silently, so this converter never inlines bytes: every image is pointed at a public URL and the script refuses to pass until those images are pushed. Tables become hosted PNGs, because Medium draws no table. The article's H1 is dropped for the Title field. Use when the user wants to publish a markdown draft to Medium, asks for Medium rich text, or reports that a LinkedIn payload pasted into Medium lost its images. |
| [md-to-linkedin](https://clawhub.ai/j3ffyang/skills/md-to-linkedin) | Convert a Markdown article into rich text for LinkedIn's article editor, which has no Markdown and renders no tables. Headings, bold, italics, lists, quotes, links and fenced code become real HTML; tables become bullet lists, because the editor cannot draw one, or screenshot to PNG when the grid matters. Writes an HTML file beside the article for the browser copy path. Use when the user wants to publish a markdown draft as a LinkedIn article, asks for LinkedIn rich text, or needs the article editor formatting preserved. |
| [flight-fare-watch](https://clawhub.ai/j3ffyang/skills/flight-fare-watch) | Watch flight fares for one route across a date window and report the cheapest fare a person can buy, with price history, airline preference and stop limits. Use when the user asks to track flight prices, find the cheapest airfare between two cities, monitor fares over several days, compare airlines on a route, or record fare trends. Runs on Google Flights with no account. Booking, Duffel and Travelpayouts are optional. |
| [custom-infographic](https://clawhub.ai/j3ffyang/skills/custom-infographic) | Generate a professional infographic from an article, document, URL, or topic, using the baoyu layout x style system (21 layouts x 21 styles). Original author 宝玉 (JimLiu); ported & customized by j3ffyang. Use when the user asks to create an infographic, 信息图, visual summary, 可视化, or a high-density information image, or wants an article turned into a visual poster. |
| [codify-work](https://clawhub.ai/j3ffyang/skills/codify-work) | Use when I ask to “turn what we just did into a skill” or “write down how we did this.” Capture the procedure that worked, the failure that cost time, and the check a fresh session can use to verify the result. |
| [credential-scan](https://clawhub.ai/j3ffyang/skills/credential-scan) | Review selected publication content for credentials and sensitive identifiers before commit, push, upload, or release. Use for GitHub, ClawHub, public documents, packages, and disclosure audits. Covers environment files, SSH keys and fingerprints, IP addresses, API keys and tokens, sensitive IDs and emails, and GPG/GnuPG private keys. Keep scans local and reports redacted. |
| [bold-highlights](https://clawhub.ai/j3ffyang/skills/bold-highlights) | Add sparse, deliberate bold highlights to a few key concepts so readers can scan and capture the article's core points. Use when polishing an article in ai-thoughts/docs/ or when the user asks to make an article more scannable or add highlights. |
| [asd-ste100](https://clawhub.ai/j3ffyang/skills/asd-ste100) | Apply ASD-STE100 Simplified Technical English to written instructions: one action per sentence, imperative mood, condition first, one name per item, short sentences, no semicolons. Use before writing or when auditing prompts, AGENTS.md, SKILL.md, READMEs, runbooks, checklists, and the technical steps of an article. For articles, enforce structure only and keep the essay voice; never flatten narrative prose. Report contradictions between rule files instead of silently choosing one.  |
| [astro-sync](https://clawhub.ai/j3ffyang/skills/astro-sync) | Convert and polish a Markdown article into AstroPaper-compatible post format for the astro_journal blog (everbox.io). Use when the user wants to publish or sync an article (e.g. from ai-thoughts/docs/ or history/docs/) to the Astro blog, convert Markdown to Astro format, add AstroPaper frontmatter, or move images into src/assets/images/. |
| [arch-sign-off](https://clawhub.ai/j3ffyang/skills/arch-sign-off) | Append the Arch Linux sign-off line `btw, i use arch` to the very bottom of an article in ai-thoughts/docs/ (EN or ZH). This is a standing default for every article: apply it unless the user explicitly says not to. Use when writing or finishing any new article, or when the user asks to add it. |
| [pkg-usage-audit](https://clawhub.ai/j3ffyang/skills/pkg-usage-audit) | Use when reviewing unused, redundant, or orphaned Arch Linux packages, comparing a host to a slim baseline, or checking what pacman can safely remove. Distinguish package relationships from evidence of use. Preview the exact removal before asking for approval. |
| [simplified-to-traditional](https://clawhub.ai/j3ffyang/skills/simplified-to-traditional) | Convert a Simplified-Chinese article in ai-thoughts/docs/ into its Traditional-Chinese twin, and keep the two in sync. The Simplified article is the source of truth and lives as <YYMMDD-slug>-zh-hans.md; the Traditional twin is generated to <YYMMDD-slug>-zh-hant.md with OpenCC (s2twp) plus a permanent cross-link. Use when the user asks to make, sync, or update the Traditional (繁體) version of a Chinese article — "convert to traditional", "做繁體版", "同步繁简", "zh-hant", "繁體". Never runs automatically; acts only on an explicitly named article. Future articles only — do NOT backfill existing files unless the user explicitly orders it. |
| [lan-latency-triage](https://clawhub.ai/j3ffyang/skills/lan-latency-triage) | Use when diagnosing host-to-host reachability, latency, or packet-loss faults on the LAN — "can't ping the other machine", ping times out, ARP/neigh INCOMPLETE, huge or variable LAN RTT, WiFi power save, DTIM buffering, or an intermittent drop. Encodes the differential-measurement ladder (control group, ARP layer, firewall, AP isolation, rate sweep, per-packet ping trace) that separates a layer-2 fault from a firewall from a DTIM stall. Triggers on ping, latency, packet loss, neigh, arp, INCOMPLETE, FAILED, DTIM, power save, BSSID, RSSI, unreachable, timeouts, one host can't reach another. |
| [zhihu-for-opencode](https://clawhub.ai/j3ffyang/skills/zhihu-for-opencode) | 使用知乎开放平台搜索知乎和全网内容、获取热榜、调用知乎直答，或读取当前用户自己的知乎创作、关注与收藏。用户提到知乎搜索、社区观点、真实经验、热点、热榜、知乎直答、我的知乎内容、我的关注、我的收藏、开放平台、API、MCP、Access Secret，或要求查看、安装和配置知乎 Skill 时使用。深度研究优先返回搜索原始来源；本人数据只读取完成任务所需的最小范围。 |
| [xps-plex](https://clawhub.ai/j3ffyang/skills/xps-plex) | Project a web page fullscreen onto the second laptop (ssh host `xps`) over SSH: start the v2rayN proxy if it is down, launch Firefox or Brave on a dedicated proxy profile, park the proxy GUI on its own workspace, fullscreen the page. Also carries the follow-up diagnosis when the page arrives mute: the three audio layers, and the wtype keyboard shortcut that unmutes a player that has no clickable pointer path. Use when the user asks to put a page, a stream, or Plex live TV on the other machine's screen, asks whether that machine's proxy is up, asks what is open on it, or says there is no sound, it is muted, or a speaker icon shows a cross. |
| [pptx-extract](https://clawhub.ai/j3ffyang/skills/pptx-extract) | Extract a PowerPoint deck into full-data, page-delimited Markdown — every text run, table, speaker note, and image — with unextractable data (vector metafiles, charts, OLE embeds) skipped but visibly noted on its slide, then prove losslessness with a 5-point machine audit. Use when the user asks to extract/convert a PPTX to Markdown, add a new deck to an extraction project, or regenerate a stale extraction. Related terms: PPT, PowerPoint, PPTX, slide extraction, 提取. |
| [rdr2-playthrough](https://clawhub.ai/j3ffyang/skills/rdr2-playthrough) | Use when maintaining RDR2 (Red Dead Redemption 2) playthrough notes — logging an acquisition ("acquired X", "got N gold bars", "finished X"), answering in-game location/crafting questions, or reviewing the notes for duplicate or stale info. Triggers on RDR2, Red Dead Redemption, playthrough, legendary animal, talisman, trinket, valerian root, gold bar, horse, weapon, berry. |
| [sync-config-with-sample](https://clawhub.ai/j3ffyang/skills/sync-config-with-sample) | Sync a production config file (e.g. hyprland.lua.gpd) against the latest upstream sample (e.g. hyprland.lua.260917) by copying only reference info/URL comments while preserving the user's actual configuration. Use when the user drops a freshly downloaded sample alongside a live config, mentions keeping the newest sample as the diff baseline, or wants only real config differences to remain visible in diff. |
| [video-gen](https://clawhub.ai/j3ffyang/skills/video-gen) | Generate a video from a story-telling narration script plus the author's photos, using Seedance 2.0 image-to-video via OpenRouter's asynchronous video API: pre-render gates (face-scan, narrative order, risk-POC), then per-clip submit -> poll -> download, then ffmpeg assembly. Multi-clip projects default to silent clips plus one continuous soundtrack (synthesized or royalty-free/PD); subtitle voiceover is the fallback (no OpenRouter TTS). Verified working 2026-08-15 (POC: 4s 480p clip, $0.28, ~3 min). Use when the user asks to render a narration script into a video, generate a 视频, or run the death-in-Mexico project's video pipeline. Related terms: Seedance, 视频生成, OpenRouter, image-to-video. |
| [translate-to-zh-hans](https://clawhub.ai/j3ffyang/skills/translate-to-zh-hans) | Translate a specific article from ai-thoughts/docs/ into Simplified Chinese, writing the output to an exactly-same-filename "-zh-hans.md" file. Use when the user names a specific article and asks to translate it (e.g. "translate 260803-ollama-to-llamacpp", "翻译 xxx", "make a -zh-hans.md version" — or the legacy "make a -chn.md version"). Never runs automatically; only acts on an explicitly chosen article. |
| [unwrap-markdown](https://clawhub.ai/j3ffyang/skills/unwrap-markdown) | Unwrap hard-wrapped Markdown prose into one line per paragraph, while keeping code fences, tables, headings, setext headings, lists, blockquotes, hard line breaks, and YAML frontmatter intact. Use when a Markdown file was written with hard line breaks at a fixed width and needs to become one paragraph per line, when checking a folder of Markdown files for hard-wrapped prose (for CI), or when the user asks to unwrap, reflow, or un-hard-wrap Markdown. Handles CJK text without adding spaces between Chinese or Japanese characters. |
| [untrusted-code-safety](https://clawhub.ai/j3ffyang/skills/untrusted-code-safety) | Zero-trust procedure for reviewing or running code from an unknown source. Use when reviewing, vetting, cloning, installing, or running code from an untrusted source (repo invites, packages, scripts, executable config files), when asked whether code is safe or hazardous, when executed code may read secrets/files or reach the network, and when the user says "raise hands", "stop and alert", or "sandbox it". Also trigger on suspicion of malicious, harmful, deceptive, cheating, or stealing behavior. |
| [story-telling](https://clawhub.ai/j3ffyang/skills/story-telling) | Generate a narration script (voiceover + shot list + per-clip visual prompts + music cues) for a personal travel-story video or essay, from a thought-flow master skill and the author's own photos. Use when the user wants "a script", "旁白脚本", a storytelling/故事化 script for a video, or asks to turn a personal travel story (e.g. the death-in-Mexico project) into a narrated video or essay. Output is Simplified Chinese first-person storytelling, engine-agnostic in voiceover and timing, engine-specific in clip prompts. Never runs automatically; acts only when the user asks for a script. |
| [thought-flow](https://clawhub.ai/j3ffyang/skills/thought-flow) | The 8-stage collaboration loop for working with the user: INTENT, CONSTRAINTS, PROPOSE, PRESS, PRACTICE, INVESTIGATE, CODIFY, BOUNDARY-CHECK. Use when starting a new task (state intent and constraints up front), when proposing a plan (include options + a recommendation), when the user pushes back on a proposal, when something fails or looks broken and needs investigation, or when deciding whether to codify knowledge into an AGENTS.md rule or a SKILL.md procedure. |

### 九、草稿与工作笔记

旧版文章与其最终版并存，是为了让每一篇都展示从头脑风暴文档到成稿的演变过程。以下是促成（或正在促成）上述文章的草稿。

| 草稿 | 说明 |
|---|---|
| [ste100-rewrite-log](docs/261019-ste100-rewrite-log.md) | Before/after record of the ASD-STE100 pass on opencode/AGENTS.md: the linter measurements, the patterns applied, and the full unified diff |
| [opencode-openrouter-model-selection](docs/260927-opencode-openrouter-model-selection.md) · [通过 OpenRouter 为 OpenCode 选择模型：隐私、价格与性能](docs/260927-opencode-openrouter-model-selection-chn.md) | 通过 OpenRouter 为 OpenCode 选择模型与供应商——区分模型来源与推理服务所在地、数据隐私风险分级、DeepSeek/Qwen/GLM/Kimi/Gemini/OpenAI 价格对比，并附可复现的 curl/Python 取价脚本 |
| [ground-truth-and-growth](docs/260825-ground-truth-and-growth.md) · [真相与成长](docs/260825-ground-truth-and-growth-chn.md) | 与 AI 智能体共同成长的反思——选择 OpenCode、学习 AI 协作的节奏、发现 Git 自动化，在终端计算中找到冥想般的诚实 |
| [death-thought-flow](docs/260817-death-thought-flow.md) | Personal thought-flow master for the death-in-Mexico project — seven thinking points, six content sections, verified facts, and cultural guardrails; use with the story-telling skill to generate a narration script or essay |
| [ai-video-pipeline](docs/260816-ai-video-pipeline.md) | How a 60-second AI video trailer was built from eight photos with five OpenCode skills, an 8-stage thought-flow loop, and two content-policy failures that became codified gates |
| [ai-video-recommendations](docs/260816-ai-video-recommendations.md) | Ten rules for making AI videos with image-to-video engines — story-first scripting, delegated vision, audio decoupling, and a resumable pipeline that turns failures into codified skills |
| [ollama-to-llamacpp](docs/260803-ollama-to-llamacpp.md) · [从Ollama切换到llama.cpp](docs/260803-ollama-to-llamacpp-chn.md) | 在Arch Linux（GPD）上把本地LLM推到极限：从Ollama切换到llama.cpp，精细控制VRAM、提升效率与输出质量（qwen2.5:14b） |
| [ai-combination（完整 v1.1）](docs/260701-ai-combination.md) · [模板](docs/260701-ai-combination-template.md) | 精炼版 ai-combination 文章背后的完整版与种子模板 |
| [web-search 简报](docs/260425-web-search.md) | 基于 web_search 构建简报技能的笔记（OpenClaw/Hermes） |
| [openclaw-custom-skills（早期草稿）](docs/260406-writing-your-own-custom-skill-in-openclaw.md) | OpenClaw 自定义技能教程的早期迭代版本 |

---

> **维护说明：** 编辑 [`articles.yaml`](articles.yaml)，然后运行 `python scripts/gen_readmes.py` 重新生成 `README.md` 与 [`README_zh.md`](README.md)。
> "已发布技能"表格根据各 `.opencode/skills/*/SKILL.md` 的 frontmatter 自动生成，并链接到对应 ClawHub 页面。文章分区按最新文章排序，草稿固定在末尾。

