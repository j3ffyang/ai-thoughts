---
name: credential-scan
category: security
description: Review selected publication content for credentials and sensitive identifiers before commit, push, upload, or release. Use for GitHub, ClawHub, public documents, packages, and disclosure audits. Covers environment files, SSH keys and fingerprints, IP addresses, API keys and tokens, sensitive IDs and emails, and GPG/GnuPG private keys. Keep scans local and reports redacted.
---

# Credential Scan

Review the exact publication content before it leaves the machine.

This skill defines a review procedure. It does not install a scanner or enforce a Git hook.

## Approval and boundaries

- Confirm the repository, destination, and release scope.
- Use read-only checks by default.
- Get approval before edits, commits, pushes, uploads, or history changes.
- Inspect only selected publication content and relevant Git history.
- Never search personal credential stores for comparison values.
- Never open the user's live `.ssh/`, `.gnupg/`, wallet, or browser stores.
- If these paths appear inside the publication scope, flag them by path first.
- Never load `.env` files into the environment.
- Never execute scanned files or import scanned configuration.
- Never test a suspected credential against a service.
- Keep suspect content on the machine.
- Never submit suspect content to external scanners, chat services, GitHub issues, or ClawHub.
- Use local tools that redact findings before output.
- If a tool cannot redact output, stop before running it.
- Never print raw matching lines, key material, tokens, or sensitive identifiers.

## Detection categories

| Category | Detect | Default decision |
| --- | --- | --- |
| Environment files | `.env`, `.env.*`, environment backups, credentials copied into other files | Block real environment files. Review sanitized templates separately. |
| SSH private keys | OpenSSH, RSA, EC, DSA, encrypted private keys, private-key containers | Block. Encryption does not make a private key publishable. |
| SSH identifiers | Public keys, SHA256/MD5 fingerprints, `known_hosts`, authorized-key records, host mappings | Hold for disclosure review. |
| IP addresses | IPv4, IPv6, IPv4-mapped IPv6, addresses in URLs and connection strings | Hold real addresses for review, especially public infrastructure addresses. |
| API credentials | Provider-specific keys, generic secrets, tokens, bearer headers, cookies, signed URLs, embedded passwords | Block actual authentication material. |
| Sensitive IDs | Customer IDs, tenant IDs, account IDs, device IDs, private project IDs, government identifiers | Hold until context establishes whether disclosure is intended. |
| Sensitive emails | Personal addresses, customer addresses, recovery addresses, internal contact addresses | Hold until disclosure is explicitly approved. |
| GPG/GnuPG private keys | Private-key armor, secret keyrings, `private-keys-v1.d/`, private-key backups | Block. GPG and GnuPG refer to the same key family here. |

SSH fingerprints and public keys are identifiers, not private authentication secrets. They can still identify hosts or people.

IP addresses are not passwords. Public addresses can expose infrastructure, while private addresses can expose network structure.

An email or ID is not automatically sensitive. Determine its purpose, owner, and intended audience before deciding.

Do not classify an arbitrary hash as an SSH fingerprint without context.

## Publication scope

1. Identify the destination and intended audience.
2. List the exact files, revision, and package contents.
3. Check filenames for prohibited credential files.
4. Before a commit, inspect the staged snapshot.
5. Before a push, inspect every outgoing commit against the destination branch.
6. For a new public repository, inspect all reachable history being published.
7. Include branches and tags selected for the push.
8. Before a ClawHub release, inspect the selected skill's complete package.
9. Include scripts, references, assets, and generated files.
10. Inspect document exports, attachments, screenshots, and image metadata.
11. Review archive contents without executing them.
12. Review commit messages and author emails within the selected scope.
13. Include release descriptions and workflow logs when they are publication outputs.

A clean working tree does not prove that outgoing history is clean. Ignore rules do not remove already tracked files.

If an artifact is encrypted, unsupported, or inaccessible, record a coverage gap. Never mark that artifact as checked.

## Local review

1. Select an available local scanner with redacted output.
2. Verify its scope, telemetry behavior, and output settings before use.
3. If installation is necessary, request approval first.
4. Scan the selected snapshot for known credential patterns.
5. Review generic secret assignments and high-entropy candidates locally.
6. Check IPv4 and IPv6 candidates with an address parser.
7. Distinguish documentation ranges, loopback, private addresses, and public addresses.
8. Review sensitive IDs and emails in their surrounding context.
9. Inspect visual assets locally when text scanning cannot cover them.
10. Separate real findings from examples and false positives.
11. Record unsupported formats and other coverage gaps.

Do not assume that a `.env.example` file contains safe examples. Inspect its values within the selected scope.

Use documentation addresses such as `192.0.2.1` and `2001:db8::1` in public examples. Use `person@example.com` for sample emails.

These examples are not a blanket exception for nearby credentials. Never copy real secrets into examples or fixtures.

## Findings and exceptions

Use three outcomes:

- **BLOCKED:** Actual credentials or private key material are present.
- **REVIEW REQUIRED:** Sensitive identifiers, uncertain findings, or coverage gaps remain.
- **CHECKED:** No unresolved findings remain within the recorded scope.

Report category, severity, location, and recommended action. Replace the matched value with `[REDACTED]`.

If a filename contains sensitive information, redact that part of the filename. Use an opaque finding number for reference.

Never include secret excerpts, partial tokens, or secret hashes in reports.

For an intentional disclosure, request explicit approval for that specific finding. Record the category, location, reason, scope, and approval.

Keep exceptions local when their details identify private infrastructure. Never store raw sensitive values in an allowlist.

Never exempt an entire folder or credential category. Never treat approval for a public email as approval for authentication secrets.

## Resolution and release

1. Present a redacted findings summary.
2. If findings remain, stop the affected publication.
3. Propose the smallest correction.
4. Get approval before changing files.
5. Replace public examples with synthetic values.
6. Remove actual credentials from the proposed publication.
7. Rescan the corrected snapshot and outgoing history.
8. Record the destination, revision, checks, exceptions, and coverage gaps.
9. If content changes after review, repeat the affected checks.
10. Request separate approval for commit, push, or publication when needed.

If a secret was already public, report the exposure immediately without reproducing it.

Recommend revocation or rotation for authentication material. Deleting a file or rewriting history does not revoke a credential.

For identifiers, discuss removal and exposure reduction. An IP address or fingerprint does not have token-style revocation.

Get explicit approval before remote deletion, history rewriting, or credential changes. Never claim that removal erases existing copies.

## Completion report

Report:

- Destination and reviewed revision.
- Files, history, packages, and assets covered.
- Checks performed and tools used.
- Redacted findings and their decisions.
- Approved exceptions.
- Coverage gaps.
- Final outcome.

State “No findings in the checked scope” when appropriate. Never claim that all secrets are absent or every destination is protected.
