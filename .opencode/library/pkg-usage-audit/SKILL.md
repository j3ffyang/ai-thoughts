---
name: pkg-usage-audit
description: Use when the user asks which installed packages have never been used, which packages can be removed, or whether pacman tracks execution — on an Arch Linux host. Encodes the atime-versus-ctime method, its two proven false-positive classes (read-only mounts under systemd hardening, and atime resets by package upgrades), and the script that produces the report. Triggers on unused packages, never executed, never run, last used, package cleanup, remove packages, disk space, pacman usage tracking, atime, orphans, Qdtq, what can I uninstall.
---

# Package Usage Audit

Answer "which packages have never been executed" on an Arch Linux host with evidence, not guesses.

## About this skill

- **pacman does not record execution.** It logs install, upgrade, and remove only. There is no `pacman` query for "never run".
- The only retroactive evidence is the file **access time** (`atime`).
- The method gives a **lower bound**, never proof. Read "Blind spots" before you state a verdict.
- Everything here is read-only. Never remove a package without the user's explicit approval.

## Preconditions

1. Confirm the host with `hostnamectl`.
2. Check the mount options of `/usr` with `findmnt -no TARGET,OPTIONS -T /usr`.
3. If the options contain `noatime`, stop. atime carries no evidence on that mount.
4. If the options contain `lazytime`, read "Blind spots" and report the weaker claim.
5. Confirm `relatime` or `strictatime`. Both are usable.

## Why the method works

| Time | Source | Meaning |
|---|---|---|
| `ctime` | inode change, set by pacman at install | when the file was written to disk |
| `atime` | kernel, on every read or mmap | when the file was last opened |
| `mtime` | file content (from the build, not the install) | not useful here |

If no file of a package has `atime > ctime`, the kernel did not read that package after install. The package did not run.

## Procedure

1. Run the script:

```bash
.opencode/skills/pkg-usage-audit/scripts/pkg_usage_audit.py
```

2. Read the STRONG section. Treat those packages as unused candidates.
3. Read the WEAK section. Do not call those packages unused.
4. For each WEAK package, apply these tests in order:
   - If the package ships a unit file, check `systemctl is-active` and `journalctl -u`. A running unit proves use.
   - If pacman upgraded the package recently, look at its `silent deps`. A dependency that no one read implies the parent did not run.
   - Look in the shell history for the command name. Absence proves nothing. Presence only dates an older run.
5. Filter out data-only packages. Data packages stay required even when unused. Examples: `licenses`, `xcb-proto`, `yay-bin-debug`, icon themes, firmware.
6. Check the reverse dependencies with `pacman -Qi PKG`. A package with a live reverse dependency is not removable alone.
7. Report candidates as "no read since DATE", never as "never used".
8. Propose removal with `pacman -Rsp` first. Show the cascade to the user. Wait for approval.

## Verdict rules

| Evidence | Allowed claim |
|---|---|
| No file read, last package event 30 or more days ago, no unit file | **strong candidate**, unused for at least that period |
| Package ships a unit file | unknown until `journalctl -u` is checked |
| Package upgraded inside the window | unknown. atime was reset by the upgrade |
| Files exist but are data only | unused, and not removable |
| Shell history shows the command | it ran at some point. Date it, or state it as undated |
| Running service or mapped library | used. Do not report it |

## Blind spots

State these limits in the report. Do not hide them.

1. **Read-only mounts erase the evidence.** A unit with `ProtectSystem=`, `ProtectSystem=strict`, or `ReadOnlyPaths=` remounts `/usr` read-only. A read-only mount cannot update atime. Every daemon under that hardening looks unused.
   - Worked example: `firewalld` runs with `ProtectSystem=yes`. Its package `python-firewall` showed `atime` equal to install date while the daemon was 4 hours old. Its `__pycache__` was empty, because Python could not write it there either.
   - Confirm the mechanism with a user namespace:

```bash
touch -a -d '2 days ago' /tmp/f; cat /tmp/f          # atime moves
unshare -rm sh -c 'mount --bind /tmp /tmp; mount -o remount,ro,bind /tmp; cat /tmp/f'
stat -c %x /tmp/f                                     # atime unchanged
```

2. **Upgrades reset the clock.** pacman writes a new inode. atime and ctime both become the upgrade time. A package used heavily before the upgrade looks unused after it. Use `pacman.log` dates to find the window.
3. **`relatime` is coarse.** The kernel updates atime at most once per day, and only when the stored value is older than 24 hours. Every result is accurate to about one day.
4. **`lazytime` and `noatime` remove the evidence.** `noatime` makes the audit impossible. `lazytime` delays the update.
5. **Data packages are read on demand.** Firmware loads only for hardware you own. Icon themes and brush sets load only for the matching application. "No read" is correct and still not removable.
6. **The journal is short.** Find its start with `journalctl --list-boots`. Service evidence does not reach further back.
7. **Root-only tools hide from shell history.** A tool run with `sudo` appears in the history of that shell only. Absence in history is not evidence.

## Going forward — real tracking

atime is inference. Two options give ground truth.

- **auditd.** The `audit` package is often installed. It is off by default. Add an `execve` rule:

```bash
# /etc/audit/rules.d/exec.rules
-a always,exit -F arch=b64 -S execve -k exec
```

  Then query with `ausearch -k exec --start recent`.
- **bpftrace**, for a one-off window:

```bash
bpftrace -e 'tracepoint:syscalls:sys_enter_execve { @[str(args->filename)] = count(); }'
```

## Verification

- The script prints the mount options. Confirm `relatime` or `strictatime`.
- Compare one known-used package and one known-unused package against `stat`, before you trust a run.
- On a box with `linux-firmware-*`, confirm the split. Firmware for hardware you own shows as read. Firmware for absent hardware shows as unread.

## Error Handling

- **`noatime` mount**: stop the audit and report that the evidence is absent.
- **Empty STRONG section**: report "no candidates found in this window". Do not weaken the thresholds to produce output.
- **User asks for proof**: state that atime is a lower bound, then offer auditd for the future.

## References

- `scripts/pkg_usage_audit.py` — the audit. Read-only. Options: `--min-age-days`, `--tolerance`, `--show-used`.
- `docs/261020-package-usage-audit.md` — the worked session, with numbers, and the VLC plugin triage that preceded it.
