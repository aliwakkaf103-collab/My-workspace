# A30 AI Executive — Command Center, User Experience and Communication

- **Status:** Consolidated design specification
- **Date:** 2026-11-29

## 1. Main interaction model

The user has one primary control surface: **A30 Executive Command Center**. Within it, **Executive Console** is the primary voice/text channel for requests and results. The Command Center exposes the system's work and controls; it is not merely a chat screen.

The native Android companion is one client of the wider system. A web command center should be available for cross-device administration and project work; the logical system must not depend on Android being online.

## 2. Command Center sections

- Executive Console — natural-language voice and text commands, task results, and context.
- Task Center — active, queued, paused, waiting, completed, failed, and cancelled tasks.
- Project Center — goals, milestones, risks, deliverables, and dependencies.
- Agent Center — agent registry, status, capabilities, permissions, performance, and isolation controls.
- Approval Center — exact action, target, parameters, data scope, cost, risks, expiry, and decision.
- Memory Center — inspect, correct, export, delete, and review provenance.
- Knowledge Center — sources, claims, freshness, conflicts, and confidence.
- Device Center — enrolled devices, capability profiles, health, sessions, and revocation.
- Integration Center — connected services, scopes, token expiry, and connector health.
- Communication Center — contacts, channels, drafts, sent messages, relationship context, and trust.
- Business & Finance Center — opportunities, budgets, usage, revenue/expense reports, and approvals.
- Security SOC — alerts, findings, incidents, asset scope, tests, and response actions.
- Skill & Development Lab — proposals, sandbox results, approvals, versions, and rollback.
- Operations Center — service health, deployments, backups, restore drills, and incident runbooks.
- Settings & Governance — identity, permissions, policies, privacy, retention, notification preferences, and emergency stop.

## 3. Invocation methods

User-approved invocation methods:
- floating bubble;
- notification shortcut/action;
- voice interaction;
- wake word if reliable and permitted by the Android version/device and battery profile.

The app must offer a standard launch path even if wake-word support is unavailable. Do not claim continuous microphone listening unless the platform, foreground-service requirements, privacy indicators, and battery behavior are validated.

## 4. Android companion UX and background behavior

- Native Kotlin application with Jetpack Compose.
- Foreground service only for user-visible ongoing work that qualifies under Android rules.
- WorkManager/jobs for deferrable, persistent work.
- Boot handling only where platform rules permit; re-check permissions and capability state after reboot.
- SQLite for encrypted local cache/offline queue.
- HTTPS API to cloud services.
- Android Speech Recognition and Text-to-Speech where available.
- Accessibility Service only for user-enabled accessibility/UI tasks with clear disclosure.
- Shizuku is optional and must be locally authorized/revalidated.
- VirtualDisplay is optional and requires app/API/OEM compatibility proof.
- Termux is not required for ordinary daily use.

Android may stop or restrict background work. Cloud workflows remain authoritative and continue independently. The client reconnects and reconciles state when available.

## 5. Communication policy — combined user-selected modes

The user selected all three communication approaches. Implement them together:

1. **Clear explicit command:** ordinary, low-risk message can be sent directly when the user explicitly names the recipient/channel and intent.
2. **Preview mode:** if the user asks to review, show the exact recipient, channel, content, attachments, and timing before sending.
3. **Trusted-contact mode:** contact-specific trust preferences may reduce friction for routine communication, but never override policy or protected-action requirements.

Always require approval for ambiguous recipients, sensitive content, legal/financial commitments, public posts with material impact, disclosure of private data, or other high-impact actions. A trusted contact is not a blanket authorization. Any material change to the approved recipient, channel, content, or timing invalidates the approval.

Do not impersonate the user or claim to be human. A30 digital accounts must be owned/authorized by the user and disclose AI identity where required or where needed to avoid deception. No spam, harassment, unsolicited mass messaging, or platform-rule circumvention.

## 6. Contacts and relationship intelligence

Each contact/organization record may include verified identifiers, authorized channels, relationship context, project links, conversation history, user-defined trust settings, communication preferences, and follow-up tasks. Distinguish verified facts from inferred relationship signals. Trust settings guide review level but do not grant access to private data or override approval rules.

A30 may discover potential collaboration opportunities and draft outreach. Sending outreach follows the communication policy and applicable platform rules.

## 7. Notifications

Use priority tiers:
- Critical: immediate security, safety, or task-blocking incident.
- Important: approval needed, deadline risk, or material project issue.
- Normal: periodic task/project update.
- Informational: dashboard-only or digest.

Support quiet periods, channel preferences, deduplication, and escalation for unresolved critical events. Do not suppress security-critical notices merely to reduce noise.

## 8. Accessibility and localization

- Arabic-first interaction and right-to-left layout.
- Preserve Unicode, locale-aware dates, and time zones.
- Responsive layouts for phone, tablet, and desktop.
- Keyboard, screen-reader, contrast, and scalable-text support.
- Keep critical approval details readable and unambiguous.

## 9. Acceptance criteria

- A user can issue a request, inspect task progress, and receive a verified result.
- The user can review/approve/reject/cancel sensitive actions.
- The user can inspect agent/device permissions and revoke access.
- The user can review, correct, export, and delete memory.
- Clear ordinary messages can follow the direct-send policy; ambiguous/sensitive actions pause for approval.
- A revoked or expired communication approval cannot be reused.
- The user can manage the system from web and enrolled devices without losing identity or task continuity.

## Review notes (2026-12-05)

Clarity pass (batch 5, task 98) against the voice rules in
`Implementation/AI-Platform/apps/web/src/i18n/arCopy.test.ts`
(live-fetched 2026-12-05, HTTP 200). No content rewritten; findings only.

- No Arabic UI strings in this file: 0 lines contain Arabic script, so the
  test file's tanwin orthography rule (tanwin-then-alef `ًا`, never `اً`),
  one-term-per-concept rules (تفويض، التوكنات، استخراج، تصفية، التكلفة،
  مساحة العمل), gender-agreement rules, and spelling rules have no direct
  application here. Source: live-fetched `UX_AND_COMMUNICATION.md`
  (HTTP 200, 6659 bytes) checked by script.
- No plain-English-leftover issue: this document is English design prose, not
  Arabic UI copy; the test file's Latin allowance for brand/code identifiers
  would cover identifiers in any case. The only `token` mention (§2,
  "token expiry") is English prose about connector tokens, not the Arabic
  UI string `budgetTokens` (`التوكنات`).
- §8 "Arabic-first interaction and right-to-left layout" agrees with the
  Arabic-copy guards in `arCopy.test.ts` (Arabic-first UI copy). No
  contradiction with the voice rules was found.
- §1 "A web command center should be available": verified live 2026-12-05 —
  `https://ai-platform-0f4e.onrender.com/` returned HTTP 200. The design
  statement is satisfied by the live deployment; no edit made.
- Open items (not checked in this task): (a) §2 center names against the live
  navigation labels in `translations.ts` — that comparison was out of scope
  here; (b) §3–§4 Android claims (wake word, foreground service, Shizuku,
  VirtualDisplay) are design statements, not verified against implementation
  code in this task.
