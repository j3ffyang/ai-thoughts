---
title: "Your OpenCode Conversations Are One SQLite File"
topic: technical
data_type: process
complexity: complex
point_count: 7
source_language: en
user_language: en
---

## Main Topic

Every OpenCode conversation lives in a single SQLite database, so backing it up is one command — but a naive `cp` silently truncates it, and a restore on another machine produces sessions that exist and never appear, because each one stores the directory it started in as an absolute string.

## Learning Objectives

After viewing this infographic, the viewer should understand:
1. Why a live `cp` of `opencode.db` is silently wrong, and which two commands copy it correctly.
2. How to prove a backup is good: `integrity_check` plus the two row counts.
3. Why moving the database to another machine or folder hides every session, and what deleting does not reclaim.

## Target Audience

- **Knowledge Level**: Intermediate to expert — developers already running OpenCode daily.
- **Context**: Deciding how to back up an installation before a machine rebuild or a folder move.
- **Expectations**: A procedure that survives a restore, plus the traps that make a backup look fine and fail later.

## Content Type Analysis

- **Data Structure**: A single artefact (`opencode.db`) with several decision points around it: copy, verify, relocate, delete.
- **Key Relationships**: The database is the centre; `auth.json` and `snapshot/` are the parts that do not live inside it; WAL is the reason copying is unsafe.
- **Visual Opportunities**: One large object, a bad-path vs good-path fork, size numerals that contrast (1.7 GB vs 1.20 GB, 1,678 MB vs 18 MB), a five-table list.

## Key Data Points (Verbatim)

- "366 sessions, 34,262 messages, a 1.7 GB database"
- "`opencode.db-wal` | 16 MB"
- "`sqlite3 opencode.db \".backup out.db\"` | 1.2 s | 1.64 GB"
- "`sqlite3 opencode.db \"VACUUM INTO 'out.db'\"` | 1.0 s | **1.20 GB**"
- "`VACUUM INTO` is 27% smaller"
- "integrity ok / session_v2 366 / session_message 34262"
- "607 MB of text — about 159 million tokens"
- "A context window is around 200k"
- "193 / 31 / 21" sessions under the dead prefix, 290 in total
- "There are **five** tables with absolute paths, not four"
- "`auth.json` is 631 bytes"
- "The database stayed at 1,678 MB"
- "a `VACUUM` on a copy of it produced **18 MB in 0.2 seconds**"
- "1.4 GB for a complete, verifiable copy"
- "268 sessions, 19,182 messages and 74,035 parts" left in the legacy tables
- "**32 MB while `opencode.db-wal` held 569 MB**"

## Layout × Style Signals

- Content type: process with a strong single object and hard numbers → suggests `dense-modules` or `bento-grid`
- Tone: forensic, corrective, "verify, do not hope" → suggests `technical-schematic` or `pop-laboratory`
- Audience: developers reading a systems write-up → suggests blueprint or lab precision, not decorative
- Complexity: 7 main points, many numerals → suggests a dense layout with clear module boundaries

## Design Instructions (from user input)

None given. The user invoked the skill with no layout, style, aspect or language preference.

## Recommended Combinations

1. **`dense-modules` + `pop-laboratory`** (Recommended): a technical guide with seven numbered modules, blueprint grid and coordinate markers; the lab aesthetic suits a database forensics piece and keeps the numerals legible.
2. **`bento-grid` + `technical-schematic`**: one cell per idea, engineering-blueprint line work; calmer than dense-modules, good if the reader should scan rather than study.
3. **`structural-breakdown` + `technical-schematic`**: the `~/.local/share/opencode/` directory as an exploded view, with the backup procedure as callouts.
4. **`linear-progression` + `ikea-manual`**: the procedure as five numbered steps — copy, verify, remap, restore, reclaim.
