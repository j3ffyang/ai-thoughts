---
name: skills-hub-publish
category: meta
description: >
  Publish this repository's skills to skills-hub.ai through the official CLI.
  Use when the user asks to publish skills to skills-hub, preview what would
  upload, check registry status, or add the required category to skill
  frontmatter. It never uploads without a dry-run plan and explicit approval.
---

# skills-hub-publish

Publishes the skills in `.opencode/skills/` to [skills-hub.ai](https://skills-hub.ai). It wraps the official CLI: it does not call the API directly, does not read the key, and does not store credentials.

## Approval gate — read before anything else

- **Never publish without a plan and an explicit yes.** Run the plan, show the table, wait.
- **Never read, echo or store the API key.** Authentication is the CLI's job; the session lives in `~/.skills-hub/`.
- **New skills only by default.** An existing slug is listed for a case-by-case `version` decision; the script does not overwrite it.
- **Only committed and pushed skills.** A folder with modified or untracked files is refused. The whole run is refused when local `HEAD` is not on `j3ffyang/main`. Untracked skills stay out.
- **Scan before upload.** Every text file is checked for private keys, API keys, tokens and non-example email addresses. A hit blocks that skill, and the match is never printed.
- **Scan for secrets before publishing.** The whole folder uploads: scripts, references and config. Run `credential-scan` first when the skill touches keys, hosts or personal data.

## Prerequisites

```sh
npx -y @skills-hub-ai/cli whoami
```

If that says "Not signed in", sign in once in your own terminal:

```sh
npx -y @skills-hub-ai/cli login --api-key "$SKILLS_HUB_API_KEY"
```

The key stays in `~/.skills-hub/`, never in this repository.

## Plan

```sh
python3 .opencode/skills/skills-hub-publish/scripts/publish_all.py
```

It walks every folder under `.opencode/skills/`, and for each skill applies the gates in this order: category present, repository pushed, folder clean, no secret hit, then the CLI's `--dry-run`. A blocked skill is reported with its reason and never uploaded. It prints:

| Column | Meaning |
| --- | --- |
| folder | the skill directory |
| category | the frontmatter category, or `MISSING` |
| version | the version the CLI would create |
| state | `new`, `existing`, or the failure |
| files | what would upload |

Dry-run is local. It validates the skill and lists the files; it uploads nothing.

## Categories

skills-hub requires a `category` from a fixed list: build, test, qa, review, deploy, docs, security, ux, analysis, productivity, integration, ops, combo, meta, marketing, product, creative, data, business, healthcare, accessibility, gamedev, research, education.

`reference/categories.json` maps each folder to one. Apply it only after the user approves the mapping:

```sh
python3 .opencode/skills/skills-hub-publish/scripts/publish_all.py --write-categories
```

That edits the `SKILL.md` frontmatter in place, one line per skill. It is a repository change: review and commit it separately from any publication.

## Publish

After the plan and an explicit yes:

```sh
python3 .opencode/skills/skills-hub-publish/scripts/publish_all.py --publish
```

- Publishes each **new** skill that passed every gate, as `--visibility public` with the repository URL.
- Skips a slug that already exists and reports it, so versioning stays a per-skill decision.
- Stops on the first failure and prints the CLI's message.
- `--only md-to-twitter,astro-sync` limits the run.

## Version an existing skill

Case by case, after inspecting the difference:

```sh
npx -y @skills-hub-ai/cli version <slug> .opencode/skills/<folder> --changelog "what changed"
```

## Verify

```sh
npx -y @skills-hub-ai/cli info <slug>
```

Then open `https://skills-hub.ai/skills/<slug>` and check the description, category and files.

## Pitfalls

- **The whole folder uploads.** A stray `__pycache__` is skipped by the CLI; a stray key, token or personal file is not. The gate scans text files, so treat a binary attachment as a manual review item.
- **An uncommitted skill is invisible on purpose.** Publishing from the working tree would put a skill on the registry whose source link does not contain it. Commit and push first.
- **The slug comes from the frontmatter `name`, not the folder.** A mismatch publishes under the name and leaves the folder confusingly named.
- **Warnings about referenced assets are not fatal.** A SKILL.md that names generated files triggers a warning because those files do not exist in the skill folder.
- **Draft is not a promotion path.** `--draft` keeps a skill out of listings, and there is no documented command to promote it; publishing public after approval is simpler.
- **The registry limits creation.** It allows 20 new skills per 24 hours; drafts and duplicate slugs count against it. When the limit is reached, stop and resume the rest the next day. Adding a version to an existing skill is still allowed.
- **A failed publish can leave a draft.** The draft reserves the slug. Retrying creates `<slug>-2`, and `version` fails with "Version 1.0.0 already exists". After a failure, run `info <slug>`; if the status is `DRAFT`, `unpublish <slug>` to archive it, then publish again. The script checks the status after each publish and never retries automatically.
