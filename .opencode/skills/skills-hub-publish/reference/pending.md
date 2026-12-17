# Pending publishes

Skills submitted to skills-hub.ai that are held for review. Recheck with
`npx -y @skills-hub-ai/cli info <slug>` before doing anything else; the owner's
page shows the findings.

| Skill | Submitted | Status | Note |
| --- | --- | --- | --- |
| custom-infographic | 2026-12-16 | PENDING_REVIEW | 49 files, scripts, external image API |
| medical-record-review | 2026-12-16 | PENDING_REVIEW | healthcare content, held for security review |
| simplified-to-traditional | 2026-12-16 | PENDING_REVIEW | ships a converter script; held for review |
| skills-hub-publish | 2026-12-16 | PENDING_REVIEW | publishing automation; held for review |

Remove a row once the skill is published. Do not retry a held skill: its version
is reserved.

## Draft slugs — do not retry

A failed publish can leave a draft that reserves the slug. Archive it with
`unpublish <slug>`, then publish again. A bare retry creates `<slug>-2`.

| Skill | Date | Note |
| --- | --- | --- |
| translate-to-zh-hans | 2026-12-17 | publish failed with "Skills Hub is having trouble right now"; v1.0.0 reserved as DRAFT |
