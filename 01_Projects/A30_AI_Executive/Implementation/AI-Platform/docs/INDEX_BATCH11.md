# Batch 11 index — pages created in batch 11

Batch 11 (tasks 379–428) created **43 new pages** under `docs/`, base commit `64bee44`.
Every link below points to a page created by a batch-11 patch; links are
relative to `docs/`.

## Worker module pages (14)

- [Worker agents (`apps/worker/worker/agents.py`)](dev/worker/agents.md)
- [Approval timeout (worker)](dev/worker/approval_timeout.md)
- [catalog_validation.py — agent catalog validation](dev/worker/catalog_validation.md)
- [Worker: Cost Attribution (`cost_attribution.py`)](dev/worker/cost_attribution.md)
- [Worker module: `documents.py`](dev/worker/documents.md)
- [Gateway allowlist review — `worker/gateway_allowlist_review.py`](dev/worker/gateway_allowlist_review.md)
- [Worker heartbeat feed](dev/worker/heartbeat_feed.md)
- [Worker queue (`apps/worker/worker/queue.py`)](dev/worker/queue.md)
- [Agent Run Timeline (`worker/run_timeline.py`)](dev/worker/run_timeline.md)
- [Sandbox limits audit — `apps/worker/worker/sandbox_limits_audit.py`](dev/worker/sandbox_limits_audit.md)
- [Skill foundry — `apps/worker/worker/skill_foundry.py`](dev/worker/skill_foundry.md)
- [Skill sandbox — `apps/worker/worker/skill_sandbox.py`](dev/worker/skill_sandbox.md)
- [SOC Agent — `apps/worker/worker/soc_agent.py`](dev/worker/soc_agent.md)
- [Stale-agent recovery (`worker/stale_recovery.py`)](dev/worker/stale_recovery.md)

## Screen pages (10)

- [AuthScreen](dev/screens/AuthScreen.md)
- [ConversationsScreen](dev/screens/ConversationsScreen.md)
- [CoreScreens — developer page](dev/screens/CoreScreens.md)
- [DeviceCommandsPanel — developer page](dev/screens/DeviceCommandsPanel.md)
- [FailedSendActions](dev/screens/FailedSendActions.md)
- [GuideScreens — developer page](dev/screens/GuideScreens.md)
- [Knowledge and Governance Screens](dev/screens/KnowledgeAndGovernanceScreens.md)
- [KnowledgeScreen — developer page](dev/screens/KnowledgeScreen.md)
- [SkillFoundryPanel](dev/screens/SkillFoundryPanel.md)
- [SocSecurityScreen](dev/screens/SocSecurityScreen.md)

## Developer and request-flow pages (10)

- [Auth flow overview](dev/AUTH_FLOW_OVERVIEW.md)
- [CI route options (finish-line item 9)](dev/CI_ROUTE_OPTIONS.md)
- [Environment variables reference](dev/ENV_VARS_REFERENCE.md)
- [Flow: approvals](dev/FLOW_APPROVALS.md)
- [Flow: chat message — from send to stored reply](dev/FLOW_CHAT_MESSAGE.md)
- [Document upload flow — from upload to searchable document](dev/FLOW_DOCUMENT_UPLOAD.md)
- [Task lifecycle — states and transitions as coded](dev/FLOW_TASK_LIFECYCLE.md)
- [Developer Glossary (English)](dev/GLOSSARY_DEV_EN.md)
- [REPO_MAP — Implementation/AI-Platform](dev/REPO_MAP.md)
- [Test Suite Map](dev/TEST_SUITE_MAP.md)

## Handover cards (2)

- [Lockdown quick card](handover/LOCKDOWN_QUICK_CARD.md)
- [Tiers quick card](handover/TIERS_QUICK_CARD.md)

## FAQ pages (5)

- [الموافقات: كيف بتشتغل اليوم](faq/FAQ_APPROVALS_AR.md)
- [الميزانية والتحذيرات: كيف بتشتغل اليوم](faq/FAQ_BUDGET_AR.md)
- [المستندات والبحث بالمعرفة: الأسئلة الشائعة](faq/FAQ_DOCUMENTS_AR.md)
- [الأسئلة الشائعة: تصدير بياناتك](faq/FAQ_EXPORT_AR.md)
- [الأسئلة الشائعة: رموز الدعوة](faq/FAQ_INVITES_AR.md)

## Release and owner pages (2)

- [خطوات الهاتف للمالك — البنود 1 إلى 3 من خط النهاية](release/OWNER_PHONE_STEPS_AR.md)
- [قائمة مراجعة النصوص العربية للمالك](release/OWNER_STRING_REVIEW_LIST_AR.md)

## Review notes (2026-12-05)

- Tasks 419–424 edited existing files instead of creating pages, so they are
  not linked above: 419–423 re-checked the five batch-9 status pages
  (`docs/status/ACCOUNT_DELETION_STATUS.md`, `MFA_STATUS.md`,
  `MONITORS_STATUS.md`, `SKILL_EXECUTION_STATUS.md`,
  `VOICE_AND_SPEECH_STATUS.md`), and 424 fixed links in `docs/dev`,
  `docs/faq`, `docs/handover` and `docs/status`.
- This index was built from the 49 batch-11 patch files on disk
  (`muse-p11-*`); each link target was checked against the new-file list
  extracted from those patches. The list was not checked against a live
  merge: whether the lead merged every patch is for the lead to confirm.
- `docs/INDEX_BATCH11.md` did not exist at base `64bee44` (raw URL returned
  404), so this patch creates it.
