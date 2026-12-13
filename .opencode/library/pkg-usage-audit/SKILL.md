---
name: pkg-usage-audit
description: Use when reviewing unused, redundant, or orphaned Arch Linux packages, comparing a host to a slim baseline, or checking what pacman can safely remove. Distinguish package relationships from evidence of use. Preview the exact removal before asking for approval.
---

# Package usage audit

Pacman records package transactions. It does not record every execution. An orphan is a dependency relationship, not a usage verdict. Keep the audit read-only unless the user approves a specific removal.

## 1. Classify the packages

Confirm the target with `hostnamectl --static`. For a comparison, run the same queries on both hosts.

| Query | What it lists |
|---|---|
| `pacman -Qq` | All installed package names. Compare these lists to identify packages absent from the other host. |
| `pacman -Qqe` | Explicit install targets. The same package can be explicit on one host and dependency-installed on the other. |
| `pacman -Qdtq` | Dependency-installed packages with no installed package declaring them required or optional. These are orphans. |
| `pacman -Qdttq` | The orphan list plus dependency-installed packages that another package only optionally uses. |

An empty orphan list says nothing about unused explicit applications. For names found only in the broader query, check `Optional For` with `pacman -Qi`. Do not add them to an orphan removal by default.

## 2. Identify the job

For each candidate, check `Install Reason`, `Required By`, `Optional For`, and `Installed Size` with `pacman -Qi`. Then check what would disappear:

- List the package files with `pacman -Ql`. For a familiar command, use `pacman -Qo /path/to/command` to identify its provider. For example, `gvim` can supply `/usr/bin/vim`.
- If the package ships units, check system and user services, sockets, and timers as applicable. An `active (exited)` oneshot can do real work. For example, `alsa-utils` can restore mixer state at startup even when nobody runs `alsamixer`.
- Check relevant launchers, keybindings, editor plugins, and local build requirements. These consumers need not appear in pacman's dependency graph.
- For apparent duplicates, identify the workflow each serves. A second host's inventory is a comparison point. Its hardware and workloads may differ.

## 3. Grade the evidence

| Finding | What to report |
|---|---|
| Running executable, loaded library, or relevant service invocation | **Observed use.** Name the component and observation. |
| No use found across relevant checks with a known time window | **No observed use in the checked window.** Name the sources and dates. |
| Incomplete history, conflicting evidence, or unclear purpose | **Unknown.** State what the evidence cannot establish. |

Command history can show an invocation, but not whether it succeeded. Missing history cannot rule out launches from a GUI, another shell, a plugin, or a service. Never classify a package as “never called” from timestamps or missing history.

For optional timestamp triage, check `findmnt -no TARGET,OPTIONS -T /usr`. If access times are usable, run the bundled helper from this skill's directory:

```sh
LC_ALL=C python3 scripts/pkg_usage_audit.py --min-age-days 30
```

Treat the helper's `STRONG`, `WEAK`, `USED`, and `silent deps` labels only as leads. A read does not establish execution. Unchanged timestamps do not establish non-use. `ctime` records inode changes, not necessarily installation. Read-only service mounts and `noatime` suppress access updates. `relatime` limits updates, and `lazytime` can delay persistence. If timestamps are unusable, skip this check rather than changing mount options.

An upgrade can replace a binary while an older instance keeps running. In one audit, a Firefox process still used the deleted executable while the current launcher showed no later access. Compare `/proc/<pid>/exe` and the package transaction date before drawing conclusions.

## 4. Preview and verify removal

Record `pacman -Qdtq` before removal. For each proposed target, report its job, the evidence, and what removal would affect. Give the reinstall path for any tool the user may need again.

Preview the **named targets** using the same removal flags you intend to apply:

```sh
pacman -Rp --print-format '%n %v' -- <package>...
```

Replace the placeholders with exact installed names. If pacman rejects the transaction, report the blocker. Do not bypass a dependency check. Show the preview and wait for explicit approval before removing anything. Do not expand a named removal into recursive cleanup.

After the approved transaction, query each target with `pacman -Q`. Verify that any command or service the user intended to keep is still available. Run `pacman -Qdtq` again. Report newly exposed orphans separately. For example, removing Meld exposed `gtksourceview4` in one audit. That second removal needs its own review.
