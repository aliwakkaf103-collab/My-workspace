# Security Policy

## Scope

This repository was made public by owner decision on 2026-12-04. This policy covers accidental disclosure, exposed credentials, unauthorized access, and security issues affecting the workspace or its contents.

## Protecting the repository

- This repository is public (owner decision, 2026-12-04). Treat every commit, issue and pull request as readable by anyone. Do not change visibility without the owner's explicit approval.
- Never commit passwords, API keys, access tokens, recovery codes, private keys, session cookies, or credential files.
- Store necessary credentials only in an appropriate secret manager or provider-managed secret store, never in Markdown, examples, test fixtures, or Git history.
- Grant integrations and collaborators only the access they need; periodically review access that is no longer required.
- Review files before committing them. The root `.gitignore` is a convenience safeguard, not a security boundary, and does not remove files already tracked by Git.
- Avoid adding sensitive personal, financial, medical, or confidential information unless there is a clear need and the storage implications are understood.

## If a secret is exposed

Treat any committed credential as compromised, even if the file was quickly deleted.

1. Revoke or rotate the exposed credential immediately at the issuing provider.
2. Check relevant account activity and revoke affected sessions or tokens where supported.
3. Remove the secret from the current files and, when appropriate, clean it from Git history. Coordinate history rewrites carefully because they affect collaborators and existing clones.
4. Review access logs and connected integrations for suspicious use.
5. Do not paste the secret into an issue, pull request, chat, or incident report.

Removing a secret from the latest commit alone does not remove it from earlier Git history or existing clones.

## Reporting a security concern

Do not report vulnerabilities or exposed secrets in a public issue. Use GitHub's private vulnerability reporting or security advisory workflow if it is enabled for this repository. Otherwise, contact the repository owner through a private channel already known to the reporter. Include the affected path or component, impact, and safe reproduction details, but never include live credentials.

## Review

Revisit this policy when repository access, integrations, or the sensitivity of stored information materially changes.
