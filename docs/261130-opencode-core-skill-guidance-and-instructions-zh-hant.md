# OpenCode：如何使用 `core/skill-guidance` 和 `core/instructions`

> 簡體版：[OpenCode：如何使用 `core/skill-guidance` 和 `core/instructions`](https://github.com/j3ffyang/ai-thoughts/blob/main/docs/261130-opencode-core-skill-guidance-and-instructions-zh-hans.md)

**原文：** [261130-opencode-core-skill-guidance-and-instructions.md](https://github.com/j3ffyang/ai-thoughts/blob/main/docs/261130-opencode-core-skill-guidance-and-instructions.md)

`core/skill-guidance` 和 `core/instructions` 是 OpenCode 的**內部標籤**（internal labels），用來標識提供給模型的指令條目。它們既不是 shell 命令，也不是斜槓命令（slash commands），不需要按這兩個名稱建立檔案。

本指南適用於 OpenCode V2。2026-12-22，在本機安裝的 OpenCode v2.6.6 執行檔中確認了這兩個內部標籤。下文的配置示例遵循 V2 官方文件。

![OpenCode 通過 AGENTS.md 提供持久規則，按需從 SKILL.md 載入操作步驟。斜槓命令展開為提示詞，工具許可權可要求執行前先獲批准。](../imgs/261130-opencode-instruction-guide.png)

## 兩個內部標籤（internal labels）分別表示什麼

| 標籤 | 包含的內容 | 需要配置什麼 |
| --- | --- | --- |
| `core/skill-guidance` | 可用技能目錄（skill catalog），列出每項技能的 ID、名稱和描述 | 技能檔案，以及 OpenCode 到哪裡查詢技能 |
| `core/instructions` | 已發現的指令檔案，包括路徑和檔案內容 | `AGENTS.md` 和配置中的 `instructions` 陣列 |

在本機安裝的版本中，`SkillInstructions.load` 負責構建 `core/skill-guidance`。它篩選符合條件的技能，將各項技能的 ID、名稱和描述呈現給模型。`InstructionDiscovery` 則根據含有 `path` 和 `content` 欄位的檔案記錄構建 `core/instructions`。

這些實現細節解釋了標籤的含義，不代表穩定的公共命令介面。實際使用時，請按下文配置官方文件支援的檔案和選項。

## 通過 `core/instructions` 提供持久規則（persistent rules）

持久指令用來描述在相應工作區內持續生效的規則，例如編碼規範、審批要求、構建命令和驗證步驟。

### 新增專案規則

在專案根目錄建立 `AGENTS.md`：

```markdown
# Project rules

- Before executing a command, show the exact command to the user.
- Wait for explicit approval before execution.
- Apply this requirement to read-only checks and verification commands.
- Before changing a file, describe the proposed change.
- Commit only when the user explicitly requests a commit.
```

OpenCode 會自動發現這個檔案。無需在任何地方填寫 `core/instructions` 標籤。

要設定對當前使用者的所有專案都適用的規則，請使用 `~/.config/opencode/AGENTS.md`。

### 引入其他檔案

在專案的 `opencode.jsonc` 中新增 `instructions` 陣列：

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "instructions": [
    "CONTRIBUTING.md",
    "docs/guidelines/*.md"
  ]
}
```

將這個陣列併入現有配置，保留其他設定。

OpenCode 會載入自動發現的 `AGENTS.md` 檔案，也會載入配置中指定的指令檔案。它先載入 `AGENTS.md`，再載入配置中指定的檔案。後者會補充提示詞（prompt）的內容，但不會自動解決規則之間的衝突。

**在原始檔中消除矛盾。** 如果一份檔案禁止修改，另一份卻允許經批准後修改，把其中一份排在後面也不能消除分歧。

### 讓更新生效

編輯需要更新的指令檔案。對於全域性指令檔案，以及從工作區向上逐級查詢到的指令檔案，OpenCode 會在後續請求模型前檢測到改動。

如果修改的是配置中已經載入的本地檔案，改動會在下一次模型請求前生效。如果新檔案匹配 `docs/guidelines/*.md` 這樣的通配模式（glob），則要等到配置下次變更時才會載入。

瀏覽專案檔案時發現的巢狀指令檔案有不同的更新限制。如果巢狀檔案已經載入，而你需要讓對它的修改立即生效，請開啟新會話。

## 通過 `core/skill-guidance` 提供任務流程（task procedures）

一項技能（skill）封裝了一套可重複使用的操作步驟，用於完成特定任務。技能描述告訴模型，什麼情況下適合採用這套步驟。

技能目錄用於**發現技能**，其中不含完整步驟。模型載入某項技能時，OpenCode 才會提供該技能的完整正文。

### 建立技能（skill）

建立 `.opencode/skills/review-notes/SKILL.md`：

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

這項技能的 ID `review-notes` 取自目錄名。`name` 欄位提供顯示名稱，`description` 欄位提供技能目錄中展示的簡介。

把配套指令碼和參考資料放在 `SKILL.md` 所在的目錄中：

```text
.opencode/skills/review-notes/
├── SKILL.md
└── references/
    └── checklist.md
```

這些配套檔案的內容不會自動載入。智慧體（agent）會在需要時讀取它們。

### 呼叫技能（skill）

在提示詞中用 `@` 指定技能：

```text
@review-notes Review docs/example.md and report your findings.
```

模型也可以根據描述自行選擇適用的技能。它呼叫 `skill` 工具，傳入準確的技能 ID 來載入操作步驟：

```json
{"id": "review-notes"}
```

這段 JSON 展示的是模型呼叫工具時傳入的引數，不是終端命令。

### 新增其他技能源（skill source）

OpenCode 會自動在 `.opencode/skills/` 下查詢專案技能。對當前使用者的所有專案都適用的技能可放在 `~/.config/opencode/skills/` 中。

要指定其他來源，請在 `opencode.jsonc` 中新增 V2 的 `skills` 陣列：

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "skills": [
    "~/shared/opencode-skills"
  ]
}
```

除非有意覆蓋已有定義，否則不要使用重複的技能 ID。指令檔案的內容會合並，技能定義則不同：多個來源使用同一 ID 時，OpenCode 會根據來源的優先順序，只選用其中一個定義。

## 什麼時候用斜槓命令（slash command）

斜槓命令是一個有名稱的提示詞模板（prompt template），與前面介紹的內部指令標籤是兩回事。

例如，新增以下配置：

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

呼叫方式如下：

```text
/review-note docs/example.md
```

用 `AGENTS.md` 寫持久規則，用技能儲存任務的操作步驟，用斜槓命令快捷輸入常用提示詞。

## 審批指令與工具許可權（tool permissions）

“每次執行命令前先詢問”這樣的指令用於指導智慧體。要在工具執行時要求審批，還可以配置許可權規則。

要讓 shell 工具在執行前請求批准，請在相應的 `permissions` 陣列中，把下面這條適用範圍較廣的 `ask` 規則放在更具體的 shell 規則之前。最終以最後一條匹配的規則為準。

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

這個示例只針對 shell 工具。其他能夠改變狀態的工具不會因此自動要求審批。

遇到意料之外的執行行為時，**兩層都要檢查**：一是指令檔案中寫了什麼，二是實際生效的許可權規則是什麼。出現指令標籤，並不意味著工具在執行前一定會要求審批。

## 故障排查（troubleshooting）

| 現象 | 檢查項 |
| --- | --- |
| 技能未出現在目錄中 | 檢查技能的查詢路徑、描述、控制呼叫方式的後設資料（metadata），以及技能許可權 |
| 載入技能後得到的指令與預期不符 | 檢查優先順序更高的來源中是否有相同 ID 的技能 |
| 某條規則似乎缺失 | 檢查當前工作區，以及 OpenCode 實際發現的指令檔案路徑 |
| 兩條規則互相矛盾 | 在原始檔中消除分歧 |
| 對已載入的巢狀 `AGENTS.md` 所做的修改沒有生效 | 開啟新會話 |
| 新檔案匹配指令檔案的通配模式，卻未被載入 | 檢查新增檔案後配置是否發生過變更 |
| shell 命令沒有請求審批就執行了 | 檢查當前智慧體最後一條匹配的規則，並檢視專案是否已儲存對這條命令的批准記錄 |

實際使用時，關鍵是分清**規則與流程**。配置好各自的原始檔，OpenCode 就會據此組裝內部指令條目。

## 參考來源

- [OpenCode 指令](https://opencode.ai/docs/instructions) — 指令的發現、載入順序、配置和即時更新。
- [OpenCode 技能](https://opencode.ai/docs/skills) — 目錄條目、技能載入、ID 和來源優先順序。
- [OpenCode 配置](https://opencode.ai/docs/config) — 指令、技能、命令和許可權的 V2 配置示例。
- [OpenCode 命令](https://opencode.ai/docs/commands) — 提示詞模板和引數替換。
- [OpenCode 許可權](https://opencode.ai/docs/permissions) — 規則順序和專案儲存的批准記錄。
- 本地驗證（2026-12-22）：本機安裝的 OpenCode v2.6.6 執行檔包含這兩個鍵，以及構建相應指令條目的程式碼。

btw, i use arch
