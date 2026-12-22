# OpenCode: Using `core/skill-guidance` and `core/instructions`

The names `core/skill-guidance` and `core/instructions` are **internal labels** in OpenCode. They identify instruction entries supplied to the model. They are not shell commands, slash commands, or file paths to create.

This guide covers OpenCode V2. On 2026-12-22, both internal labels were present in the installed OpenCode v2.6.6 executable. The configuration examples follow the official V2 documentation.

![OpenCode uses AGENTS.md for persistent rules and loads SKILL.md procedures on demand. Slash commands expand prompt templates, and tool permissions can require approval.](../imgs/261130-opencode-instruction-guide.png)

## What the two labels mean

| Label | Contents | What you configure |
| --- | --- | --- |
| `core/skill-guidance` | The available skill catalog, including IDs, names, and descriptions | Skill files and skill discovery sources |
| `core/instructions` | Discovered instruction files, including their paths and contents | `AGENTS.md` and the `instructions` configuration array |

The installed bundle constructs `core/skill-guidance` in `SkillInstructions.load`. It selects eligible skills and renders their IDs, names, and descriptions. It constructs `core/instructions` in `InstructionDiscovery`, using file records with `path` and `content`.

These implementation details explain the labels. They are not a stable public command interface. Use the documented files and configuration below.

## Use `core/instructions` for persistent rules

Persistent instructions describe rules that apply throughout the relevant workspace. Examples include coding conventions, approval requirements, build commands, and verification steps.

### Add project rules

Create `AGENTS.md` in the project root:

```markdown
# Project rules

- Before executing a command, show the exact command to the user.
- Wait for explicit approval before execution.
- Apply this requirement to read-only checks and verification commands.
- Before changing a file, describe the proposed change.
- Commit only when the user explicitly requests a commit.
```

OpenCode discovers this file automatically. You do not need to add the label `core/instructions` anywhere.

For user-wide rules, use `~/.config/opencode/AGENTS.md`.

### Include additional files

Add an `instructions` array to the project's `opencode.jsonc`:

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "instructions": [
    "CONTRIBUTING.md",
    "docs/guidelines/*.md"
  ]
}
```

Merge this array into an existing configuration. Preserve unrelated settings.

OpenCode loads these files alongside discovered `AGENTS.md` files. Configured instructions load after `AGENTS.md` files. They supplement the prompt rather than automatically resolving conflicting rules.

**Remove contradictions** at their source. If one file prohibits changes and another permits approved changes, later placement does not make the disagreement disappear.

### Apply updates

Edit the applicable instruction file. OpenCode detects changes to global and upward-discovered instruction files before a subsequent model request.

Edits to an existing configured local file apply before the next model request. A new file matching a glob such as `docs/guidelines/*.md` loads on the next configuration change.

Nested instructions discovered during file exploration have a different update limitation. Start a new session when changes to an already-loaded nested instruction file must apply immediately.

## Use `core/skill-guidance` for task procedures

A skill holds a reusable procedure for a particular task. Its description tells the model when that procedure is relevant.

The catalog provides **discovery**, not the complete procedure. OpenCode supplies the full skill body when the model loads the skill.

### Create a skill

Create `.opencode/skills/review-notes/SKILL.md`:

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

The directory gives this skill the ID `review-notes`. The `name` field supplies its display name. The `description` supplies its catalog summary.

Keep supporting scripts and references beside `SKILL.md`:

```text
.opencode/skills/review-notes/
├── SKILL.md
└── references/
    └── checklist.md
```

Supporting file contents do not load automatically. The agent reads them when needed.

### Invoke the skill

Mention the skill in your prompt:

```text
@review-notes Review docs/example.md and report your findings.
```

The model can also select a relevant skill from its description. It loads the procedure through the `skill` tool with the exact ID:

```json
{"id": "review-notes"}
```

This JSON illustrates a model tool call. It is not a terminal command.

### Add another skill source

OpenCode automatically discovers project skills under `.opencode/skills/`. User-wide skills can live under `~/.config/opencode/skills/`.

For another source, add the V2 `skills` array to `opencode.jsonc`:

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "skills": [
    "~/shared/opencode-skills"
  ]
}
```

Avoid duplicate skill IDs unless you intend to override a definition. Unlike combined instruction files, duplicate skill definitions compete by source precedence. OpenCode selects one definition for each ID.

## Where actual commands fit

A slash command is a named prompt template. It is separate from these internal instruction labels.

For example, add this configuration:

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

Invoke it with:

```text
/review-note docs/example.md
```

Use `AGENTS.md` for persistent rules. Use a skill for a task procedure. Use a slash command for a convenient prompt.

## Approval instructions and tool permissions

An instruction such as “ask before every command” guides the agent. A configured permission can also gate tool execution.

For a shell approval gate, place this broad `ask` rule before narrower shell rules in the applicable `permissions` array. The last matching rule wins.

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

This example targets the shell tool. It does not automatically gate every other tool that can change state.

**Check both layers** when diagnosing unexpected execution. Inspect the written instructions and the effective permission rules. The presence of an instruction label does not prove that a tool-level approval gate exists.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| A skill is absent from the catalog | Check its discovery path, description, invocation metadata, and skill permission |
| A skill loads unexpected instructions | Check for duplicate IDs in later-precedence sources |
| A rule seems missing | Check the workspace and the discovered instruction-file paths |
| Two rules disagree | Resolve the disagreement in the source files |
| An edit to an already-loaded nested `AGENTS.md` is missing | Start a new session |
| A new file matching an instruction glob is missing | Check whether the configuration has changed since the file was added |
| A shell command runs without an approval prompt | Check the last matching rule for the active agent and any saved project approval for the command |

The practical distinction is **rules versus procedures**. Configure their source files. Let OpenCode assemble the internal entries.

## Sources

- [OpenCode instructions](https://opencode.ai/docs/instructions) — discovery, ordering, configuration, and live updates.
- [OpenCode skills](https://opencode.ai/docs/skills) — catalog entries, skill loading, IDs, and source precedence.
- [OpenCode configuration](https://opencode.ai/docs/config) — V2 configuration examples for instructions, skills, commands, and permissions.
- [OpenCode commands](https://opencode.ai/docs/commands) — prompt templates and argument substitution.
- [OpenCode permissions](https://opencode.ai/docs/permissions) — rule ordering and saved project approvals.
- Local verification (2026-12-22): the installed OpenCode v2.6.6 executable contains both keys and their instruction-entry construction code.

btw, i use arch
