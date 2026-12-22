# OpenCode：如何使用 `core/skill-guidance` 和 `core/instructions`

> 繁体版：[OpenCode：如何使用 `core/skill-guidance` 和 `core/instructions`](https://github.com/j3ffyang/ai-thoughts/blob/main/docs/261130-opencode-core-skill-guidance-and-instructions-zh-hant.md)

**原文：** [261130-opencode-core-skill-guidance-and-instructions.md](https://github.com/j3ffyang/ai-thoughts/blob/main/docs/261130-opencode-core-skill-guidance-and-instructions.md)

`core/skill-guidance` 和 `core/instructions` 是 OpenCode 的**内部标签**（internal labels），用来标识提供给模型的指令条目。它们既不是 shell 命令，也不是斜杠命令（slash commands），不需要按这两个名称创建文件。

本指南适用于 OpenCode V2。2026-12-22，在本机安装的 OpenCode v2.6.6 可执行文件中确认了这两个内部标签。下文的配置示例遵循 V2 官方文档。

![OpenCode 通过 AGENTS.md 提供持久规则，按需从 SKILL.md 加载操作步骤。斜杠命令展开为提示词，工具权限可要求执行前先获批准。](../imgs/261130-opencode-instruction-guide.png)

## 两个内部标签（internal labels）分别表示什么

| 标签 | 包含的内容 | 需要配置什么 |
| --- | --- | --- |
| `core/skill-guidance` | 可用技能目录（skill catalog），列出每项技能的 ID、名称和描述 | 技能文件，以及 OpenCode 到哪里查找技能 |
| `core/instructions` | 已发现的指令文件，包括路径和文件内容 | `AGENTS.md` 和配置中的 `instructions` 数组 |

在本机安装的版本中，`SkillInstructions.load` 负责构建 `core/skill-guidance`。它筛选符合条件的技能，将各项技能的 ID、名称和描述呈现给模型。`InstructionDiscovery` 则根据含有 `path` 和 `content` 字段的文件记录构建 `core/instructions`。

这些实现细节解释了标签的含义，不代表稳定的公共命令接口。实际使用时，请按下文配置官方文档支持的文件和选项。

## 通过 `core/instructions` 提供持久规则（persistent rules）

持久指令用来描述在相应工作区内持续生效的规则，例如编码规范、审批要求、构建命令和验证步骤。

### 添加项目规则

在项目根目录创建 `AGENTS.md`：

```markdown
# Project rules

- Before executing a command, show the exact command to the user.
- Wait for explicit approval before execution.
- Apply this requirement to read-only checks and verification commands.
- Before changing a file, describe the proposed change.
- Commit only when the user explicitly requests a commit.
```

OpenCode 会自动发现这个文件。无需在任何地方填写 `core/instructions` 标签。

要设置对当前用户的所有项目都适用的规则，请使用 `~/.config/opencode/AGENTS.md`。

### 引入其他文件

在项目的 `opencode.jsonc` 中添加 `instructions` 数组：

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "instructions": [
    "CONTRIBUTING.md",
    "docs/guidelines/*.md"
  ]
}
```

将这个数组并入现有配置，保留其他设置。

OpenCode 会加载自动发现的 `AGENTS.md` 文件，也会加载配置中指定的指令文件。它先加载 `AGENTS.md`，再加载配置中指定的文件。后者会补充提示词（prompt）的内容，但不会自动解决规则之间的冲突。

**在源文件中消除矛盾。** 如果一份文件禁止修改，另一份却允许经批准后修改，把其中一份排在后面也不能消除分歧。

### 让更新生效

编辑需要更新的指令文件。对于全局指令文件，以及从工作区向上逐级查找到的指令文件，OpenCode 会在后续请求模型前检测到改动。

如果修改的是配置中已经加载的本地文件，改动会在下一次模型请求前生效。如果新文件匹配 `docs/guidelines/*.md` 这样的通配模式（glob），则要等到配置下次变更时才会加载。

浏览项目文件时发现的嵌套指令文件有不同的更新限制。如果嵌套文件已经加载，而你需要让对它的修改立即生效，请开启新会话。

## 通过 `core/skill-guidance` 提供任务流程（task procedures）

一项技能（skill）封装了一套可重复使用的操作步骤，用于完成特定任务。技能描述告诉模型，什么情况下适合采用这套步骤。

技能目录用于**发现技能**，其中不含完整步骤。模型加载某项技能时，OpenCode 才会提供该技能的完整正文。

### 创建技能（skill）

创建 `.opencode/skills/review-notes/SKILL.md`：

```markdown
---
name: Review Notes
description: Review a Markdown note for unclear claims, duplicated facts, and missing evidence.
---

# Review Notes

1. Read the selected note.
2. Identify claims that need evidence.
3. List duplicated facts.
4. Suggest concise corrections.
5. Wait for approval before editing the note.
```

这项技能的 ID `review-notes` 取自目录名。`name` 字段提供显示名称，`description` 字段提供技能目录中展示的简介。

把配套脚本和参考资料放在 `SKILL.md` 所在的目录中：

```text
.opencode/skills/review-notes/
├── SKILL.md
└── references/
    └── checklist.md
```

这些配套文件的内容不会自动加载。智能体（agent）会在需要时读取它们。

### 调用技能（skill）

在提示词中用 `@` 指定技能：

```text
@review-notes Review docs/example.md and report your findings.
```

模型也可以根据描述自行选择适用的技能。它调用 `skill` 工具，传入准确的技能 ID 来加载操作步骤：

```json
{"id": "review-notes"}
```

这段 JSON 展示的是模型调用工具时传入的参数，不是终端命令。

### 添加其他技能源（skill source）

OpenCode 会自动在 `.opencode/skills/` 下查找项目技能。对当前用户的所有项目都适用的技能可放在 `~/.config/opencode/skills/` 中。

要指定其他来源，请在 `opencode.jsonc` 中添加 V2 的 `skills` 数组：

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "skills": [
    "~/shared/opencode-skills"
  ]
}
```

除非有意覆盖已有定义，否则不要使用重复的技能 ID。指令文件的内容会合并，技能定义则不同：多个来源使用同一 ID 时，OpenCode 会根据来源的优先级，只选用其中一个定义。

## 什么时候用斜杠命令（slash command）

斜杠命令是一个有名称的提示词模板（prompt template），与前面介绍的内部指令标签是两回事。

例如，添加以下配置：

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "commands": {
    "review-note": {
      "description": "Review a note without editing it",
      "template": "Use the review-notes skill to review $ARGUMENTS. Report findings only. Do not edit the file."
    }
  }
}
```

调用方式如下：

```text
/review-note docs/example.md
```

用 `AGENTS.md` 写持久规则，用技能保存任务的操作步骤，用斜杠命令快捷输入常用提示词。

## 审批指令与工具权限（tool permissions）

“每次执行命令前先询问”这样的指令用于指导智能体。要在工具执行时要求审批，还可以配置权限规则。

要让 shell 工具在执行前请求批准，请在相应的 `permissions` 数组中，把下面这条适用范围较广的 `ask` 规则放在更具体的 shell 规则之前。最终以最后一条匹配的规则为准。

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "permissions": [
    {
      "action": "shell",
      "resource": "*",
      "effect": "ask"
    }
  ]
}
```

这个示例只针对 shell 工具。其他能够改变状态的工具不会因此自动要求审批。

遇到意料之外的执行行为时，**两层都要检查**：一是指令文件中写了什么，二是实际生效的权限规则是什么。出现指令标签，并不意味着工具在执行前一定会要求审批。

## 故障排查（troubleshooting）

| 现象 | 检查项 |
| --- | --- |
| 技能未出现在目录中 | 检查技能的查找路径、描述、控制调用方式的元数据（metadata），以及技能权限 |
| 加载技能后得到的指令与预期不符 | 检查优先级更高的来源中是否有相同 ID 的技能 |
| 某条规则似乎缺失 | 检查当前工作区，以及 OpenCode 实际发现的指令文件路径 |
| 两条规则互相矛盾 | 在源文件中消除分歧 |
| 对已加载的嵌套 `AGENTS.md` 所做的修改没有生效 | 开启新会话 |
| 新文件匹配指令文件的通配模式，却未被加载 | 检查添加文件后配置是否发生过变更 |
| shell 命令没有请求审批就执行了 | 检查当前智能体最后一条匹配的规则，并查看项目是否已保存对这条命令的批准记录 |

实际使用时，关键是分清**规则与流程**。配置好各自的源文件，OpenCode 就会据此组装内部指令条目。

## 参考来源

- [OpenCode 指令](https://opencode.ai/docs/instructions) — 指令的发现、加载顺序、配置和实时更新。
- [OpenCode 技能](https://opencode.ai/docs/skills) — 目录条目、技能加载、ID 和来源优先级。
- [OpenCode 配置](https://opencode.ai/docs/config) — 指令、技能、命令和权限的 V2 配置示例。
- [OpenCode 命令](https://opencode.ai/docs/commands) — 提示词模板和参数替换。
- [OpenCode 权限](https://opencode.ai/docs/permissions) — 规则顺序和项目保存的批准记录。
- 本地验证（2026-12-22）：本机安装的 OpenCode v2.6.6 可执行文件包含这两个键，以及构建相应指令条目的代码。

btw, i use arch
