---
name: md-to-twitter
description: >
  Convert a Markdown article into an X Article: an HTML body with real headings,
  lists and code, plus an ordered asset manifest and paste instructions. Tables
  become bullet lists by default. Use when the user wants to publish long-form
  content to X, prepare an X Article, or paste an article into X.
---

# md-to-twitter — Markdown into an X Article

X's post composer is plain text. The Article editor is rich text, and it accepts an HTML paste: headings, emphasis, lists and code render, and images are uploaded at placeholders. This skill builds that paste.

It exports. It never posts.

## Run it

From the repository root:

```sh
uv run .opencode/skills/md-to-twitter/scripts/md2twitter.py \
  docs/261214-flight-fare-watch-design-zh-hans.md --article
```

Output:

```
article: exports/261214-flight-fare-watch-design-zh-hans-twitter-article.html
title: 航班票价观察：设计蓝图 (Flight fare watch — design blueprint)
instructions: exports/...-twitter-article-instructions.md
manifest: exports/...-twitter-article.json
blocks: 11 code, 0 tables, 1 images
Paste the body with Ctrl+V. Code is included as literal fences; replace media placeholders.
```

## Outputs

| File | Purpose |
| --- | --- |
| `<stem>-twitter-article.html` | the paste body: HTML prose, fenced code, media placeholders |
| `<stem>-twitter-article-instructions.md` | the title and the ordered assembly steps |
| `<stem>-twitter-article.json` | title, code mode, and the ordered asset manifest |
| `<stem>-twitter-article-assets/code-NN.txt` | plain-text copy of each code block |
| `<stem>-twitter-article-assets/table-NN.png` | a table screenshot, only with `--tables image` |

Everything lands in `exports/`, which is gitignored. The Markdown stays the source of truth.

## Tables

Tables become bullet lists by default: the first cell bold, the rest joined with a middle dot, one bullet per row. This keeps a table-heavy article to a single paste and no uploads.

`--tables image` screenshots each table to a PNG instead, for the rare case where the grid itself is the point. Each screenshot becomes one more manual upload.

## Code

Code blocks arrive as literal fences inside `<pre><code>`: the language label, the lines, the closing fence. That is the format verified in the Article editor on 2026-11-28. The fences are visible text; they do not create native code panels.

`--article-code native` replaces each block with a placeholder and a `code-NN.txt` file, for manual Insert → Code assembly. Only use it when you accept one manual step per block.

## Images

A local image becomes a placeholder line. Upload the file at that line through **Insert → Media → Add photos or video**, then delete the placeholder. Remote images are rejected: the editor needs a local file to upload.

The four-image limit for regular posts does not apply to Articles.

## Paste

1. Open `https://x.com/compose/articles` and create a new article.
2. Type the title into the title field — a paste never fills it.
3. Click into the body and paste with `Ctrl+V`. Use the HTML clipboard, not plain text.
4. Upload each image at its placeholder, in the order the instructions list.
5. Open Preview and check headings, code, links and images.
6. Publish only with the user's explicit confirmation.

To put the body on the clipboard again without regenerating it:

```sh
setsid -f wl-copy --type text/html < exports/<stem>-twitter-article.html
```

## Flags

| Flag | Effect |
| --- | --- |
| `--article` | build the Article export |
| `--tables list` | bullet list per table (default) |
| `--tables image` | one screenshot per table |
| `--article-code fenced` | literal fences in the HTML (default) |
| `--article-code native` | placeholders plus code files for manual panels |
| `--out PATH` | write the HTML somewhere else; must end in `.html` |
| `--clip` | also copy the body to the clipboard as HTML |

## Article mode boundaries

- It never posts through the API.
- It rejects thread options such as `--limit` and `--post`.
- `--out` must name an HTML file.
- Native table insertion remains untested; tables are lists or screenshots.

## Verification

- The `blocks:` line reports the expected code, table and image counts.
- Every placeholder in the HTML has a matching asset in the manifest.
- A paste test shows real headings, bold table leads, and code as fenced text.
- No `【...】` placeholder survives in the published article.

## Credits

Rules refined from a draft by Gemini for the text path; the Article path is the one this skill keeps.
