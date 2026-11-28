# ONE FILE, EVERY CONVERSATION

## Overview

Every OpenCode conversation lives in a single SQLite database. Copying it is one command, but a live `cp` returns a silently truncated file, and a restore on another machine produces sessions that exist and never appear. This infographic shows the copy that works, the check that proves it, and the traps that survive it.

## Learning Objectives

The viewer will understand:
1. Why a live `cp` of the database is wrong, and which command replaces it.
2. How to prove a backup is good with an integrity check and two row counts.
3. Why paths and deletion each break a backup in a way the file itself does not reveal.

---

## Section 1: ON DISK

**Key Concept**: One file holds the entire installation, and a sidecar holds its newest transactions.

**Content**:
- "Everything OpenCode knows sits in `~/.local/share/opencode/`"
- "`opencode.db` | 1.7 GB | every session, message, part, project and todo"
- "`opencode.db-wal` | 16 MB | the committed-but-unmerged tail of the journal"

**Visual Element**:
- Type: object diagram
- Subject: one large primary file and one small sidecar file
- Treatment: the large file dominant, the sidecar adjacent and clearly secondary

**Text Labels**:
- Module title: "ON DISK"
- Labels: "opencode.db", "1.7 GB"

---

## Section 2: WHY CP FAILS

**Key Concept**: The database runs in WAL mode, so the newest work may not be in the file being copied.

**Content**:
- "The database runs in WAL mode, which means the most recent transactions may live in `opencode.db-wal` and not yet in `opencode.db`."
- "Copy `opencode.db` while OpenCode is running and you get a file that opens fine, passes a naive look, and is missing the newest work."
- "That is the worst kind of failure: it is silent, and you only discover it the day you need the backup."

**Visual Element**:
- Type: warning callout
- Subject: a copy operation that looks complete but is missing its tail
- Treatment: a broken or severed edge on one object, no text beyond the label

**Text Labels**:
- Module title: "WHY CP FAILS"
- Label: "SILENT TRUNCATION"

---

## Section 3: COPY RIGHT

**Key Concept**: One command rewrites the database into a fresh, compact file and is safe against a live writer.

**Content**:
- "`sqlite3 opencode.db \"VACUUM INTO 'out.db'\"` | 1.0 s | **1.20 GB**"
- "Both are correct. `VACUUM INTO` is 27% smaller because it drops the free pages the live file accumulated"

**Visual Element**:
- Type: process step
- Subject: one compact output file produced from the source
- Treatment: a single arrow from the source object into a smaller, cleaner object

**Text Labels**:
- Module title: "COPY RIGHT"
- Labels: "VACUUM INTO", "1.20 GB"

---

## Section 4: VERIFY

**Key Concept**: Two checks prove the backup, and both run against the backup rather than the original.

**Content**:
- "sqlite3 out.db 'pragma integrity_check;'"
- "sqlite3 out.db 'select count(*) from session_v2;'"
- "sqlite3 out.db 'select count(*) from session_message;'"
- "integrity ok / session_v2 366 / session_message 34262"

**Visual Element**:
- Type: result readout
- Subject: three checks resolving to pass
- Treatment: three stacked rows, each with a short marker, the numbers set large

**Text Labels**:
- Module title: "VERIFY"
- Labels: "integrity_check", "366", "34,262"

---

## Section 5: PATHS BITE

**Key Concept**: Each session stores the directory it started in as an absolute string, so a moved folder hides every session it owns.

**Content**:
- "Sessions remember the directory they were started in, as a plain absolute string. So does `project.worktree`."
- "The TUI then showed an empty session list for the new folder. The conversations were not lost; 290 of them were still filed under directories that no longer existed"
- "There are **five** tables with absolute paths, not four"

**Visual Element**:
- Type: broken link
- Subject: a stored path pointing at a location that is gone
- Treatment: one line reaching toward an empty outline, with a gap where it used to connect

**Text Labels**:
- Module title: "PATHS BITE"
- Labels: "290 SESSIONS", "5 TABLES"

---

## Section 6: NO SHRINK

**Key Concept**: Deleting rows frees pages but does not shrink the file; only a rewrite reclaims the space.

**Content**:
- "The database stayed at 1,678 MB with the pages simply marked free"
- "a `VACUUM` on a copy of it produced **18 MB in 0.2 seconds**"
- "The same database later read **32 MB while `opencode.db-wal` held 569 MB**"

**Visual Element**:
- Type: before-and-after volume
- Subject: a large container that stays large after its contents are removed, beside a small reclaimed one
- Treatment: two shapes of very different area, the small one clearly the outcome

**Text Labels**:
- Module title: "NO SHRINK"
- Labels: "18 MB", "RECLAIMED"

---

## Section 7: SECRETS AND UNDO

**Key Concept**: Two things the database does not contain decide whether a restore is usable.

**Content**:
- "`auth.json` is 631 bytes and it is the difference between \"the conversations are there\" and \"you can continue them\""
- "It holds provider credentials in clear text and lives at mode 0600"
- "`snapshot/` is the undo history. Without it a restored conversation reads perfectly and every revert quietly stops working."

**Visual Element**:
- Type: companion objects
- Subject: a small key-like file and a layered history store
- Treatment: two objects outside the main container, both small, clearly separate

**Text Labels**:
- Module title: "SECRETS AND UNDO"
- Labels: "auth.json", "631 B"

---

## Data Points — REFERENCE ONLY (never copy into the prompt)

> **Do not include this section in the assembled prompt, and never treat it as a second render list.** Every renderable string already lives in the per-section **Text Labels** above, and is enumerated once in the prompt's `CRITICAL: Text Accuracy` block.

### Statistics
- "366 sessions, 34,262 messages, a 1.7 GB database"
- "`opencode.db-wal` | 16 MB"
- "1.2 s | 1.64 GB" (`.backup`)
- "1.0 s | 1.20 GB" (`VACUUM INTO`)
- "27% smaller"
- "integrity ok"
- "607 MB of text — about 159 million tokens"
- "A context window is around 200k"
- "290 of them were still filed under directories that no longer existed — 193 in one folder alone"
- "**five** tables with absolute paths"
- "`auth.json` is 631 bytes"
- "stayed at 1,678 MB"
- "18 MB in 0.2 seconds"
- "32 MB while `opencode.db-wal` held 569 MB"
- "1.4 GB for a complete, verifiable copy"
- "268 sessions, 19,182 messages and 74,035 parts" (legacy tables after 364 sessions deleted)

### Key Terms
- **WAL mode**: the journal mode that keeps the newest committed transactions in a sidecar file.
- **VACUUM INTO**: rewrites the whole database into a fresh, compact file.
- **session_v2 / session_message**: the current-generation tables that hold live sessions and messages.

---

## Design Instructions

### Style Preferences
- None given by the user.

### Layout Preferences
- None given by the user.

### Other Requirements
- Seven modules, each carrying one idea.
- Every number must match the source exactly: 1.7 GB, 16 MB, 1.20 GB, 366, 34,262, 290, 5, 18 MB, 631 B.
