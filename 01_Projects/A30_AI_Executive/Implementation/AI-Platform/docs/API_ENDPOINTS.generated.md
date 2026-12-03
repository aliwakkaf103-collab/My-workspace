# A30 API endpoints (generated)

Generated from the running FastAPI app by `scripts/gen_api_reference.py`. Do not edit by hand.
Operations: **130**. The Auth column says whether the operation declares authentication in the OpenAPI document.

## Admin

| Method | Path | Summary | Auth |
|---|---|---|---|
| GET | `/api/v1/admin/accounts` | List registered accounts (lockdown allowlist only) | yes |
| DELETE | `/api/v1/admin/accounts/{user_id}` | Delete an account and its memberships (lockdown allowlist only) | yes |
| GET | `/api/v1/admin/email-log` | Recent transactional email deliveries (lockdown allowlist only) | yes |
| POST | `/api/v1/admin/gmail/send` | Send an email via the owner's Gmail connection (lockdown allowlist only) | yes |
| GET | `/api/v1/admin/health` | Platform health snapshot (lockdown allowlist only) | yes |
| GET | `/api/v1/admin/invites` | List invite codes (owner only) | yes |
| POST | `/api/v1/admin/invites` | Create an invite code (owner only) | yes |
| POST | `/api/v1/admin/invites/{invite_id}/revoke` | Revoke an invite code (owner only) | yes |

## Agents

| Method | Path | Summary | Auth |
|---|---|---|---|
| GET | `/api/v1/agents/catalog` | List specialized agents catalog | yes |
| GET | `/api/v1/agents/definitions` | List agent definitions | yes |
| POST | `/api/v1/agents/definitions` | Create agent definition | yes |
| POST | `/api/v1/agents/definitions/{definition_id}/approve` | Approve agent definition | yes |
| GET | `/api/v1/agents/instances` | List agent instances | yes |
| POST | `/api/v1/agents/instances` | Launch agent instance | yes |
| POST | `/api/v1/agents/instances/{instance_id}/stop` | Stop agent instance | yes |
| GET | `/api/v1/agents/presets` | List agent role presets | yes |
| POST | `/api/v1/agents/presets/{role}/clone` | Clone a role preset into a draft agent definition | yes |

## Analytics

| Method | Path | Summary | Auth |
|---|---|---|---|
| GET | `/api/v1/analytics/config` | Public browser analytics configuration | yes |

## Approvals

| Method | Path | Summary | Auth |
|---|---|---|---|
| GET | `/api/v1/approvals` | List approval requests | yes |
| POST | `/api/v1/approvals/{approval_id}/decision` | Approve or reject request | yes |

## Audit

| Method | Path | Summary | Auth |
|---|---|---|---|
| GET | `/api/v1/audit/events` | List audit events | yes |

## Auth

| Method | Path | Summary | Auth |
|---|---|---|---|
| POST | `/api/v1/auth/email-code/request` | Request a one-time email sign-in code | yes |
| POST | `/api/v1/auth/email-code/verify` | Sign in with a one-time email code | yes |
| GET | `/api/v1/auth/google/callback` | Google redirect target: sign in or sign up, then hand off to the web app | yes |
| POST | `/api/v1/auth/google/callback` | Finish Sign in with Google | yes |
| POST | `/api/v1/auth/google/exchange` | Trade the one-time Google hand-off ticket for a session | yes |
| GET | `/api/v1/auth/google/start` | Start Sign in with Google | yes |
| POST | `/api/v1/auth/logout` | Revoke session and clear cookies | no |
| POST | `/api/v1/auth/password-reset/confirm` | Set a new password using a reset token | yes |
| POST | `/api/v1/auth/password-reset/request` | Request a password reset link | yes |
| POST | `/api/v1/auth/refresh` | Rotate refresh token | no |
| POST | `/api/v1/auth/register` | Register user and workspace | no |
| POST | `/api/v1/auth/register/code` | Email a verification code for invite registration | yes |
| POST | `/api/v1/auth/session` | Login and create session | no |
| GET | `/api/v1/me` | Current user profile and memberships | yes |

## Contacts

| Method | Path | Summary | Auth |
|---|---|---|---|
| GET | `/api/v1/contacts` | List the caller's contacts | yes |
| POST | `/api/v1/contacts` | Add a contact | yes |
| PATCH | `/api/v1/contacts/{contact_id}` | Update a contact | yes |
| DELETE | `/api/v1/contacts/{contact_id}` | Delete a contact | yes |

## Conversations

| Method | Path | Summary | Auth |
|---|---|---|---|
| POST | `/api/v1/chat/attachments` | Upload an image for a chat message | yes |
| GET | `/api/v1/chat/attachments/{attachment_id}` | Download a chat image | yes |
| POST | `/api/v1/chat/transcribe` | Transcribe a voice note to text | yes |
| POST | `/api/v1/chat/tts` | Speak text aloud (WAV audio) | yes |
| GET | `/api/v1/conversations` | List conversations | yes |
| POST | `/api/v1/conversations` | Create conversation | yes |
| GET | `/api/v1/conversations/search` | Search conversations by title and content | yes |
| PATCH | `/api/v1/conversations/{conversation_id}` | Rename conversation | yes |
| DELETE | `/api/v1/conversations/{conversation_id}` | Delete conversation and its messages | yes |
| GET | `/api/v1/conversations/{conversation_id}/messages` | List conversation messages | yes |
| POST | `/api/v1/conversations/{conversation_id}/messages` | Post message | yes |
| POST | `/api/v1/conversations/{conversation_id}/read` | Mark a conversation read for the current user | yes |

## Device

| Method | Path | Summary | Auth |
|---|---|---|---|
| GET | `/api/v1/device/commands` | Device polls its queued commands (device token only) | yes |
| POST | `/api/v1/device/commands/{command_id}/result` | Device reports a command result (device token only) | yes |

## Devices

| Method | Path | Summary | Auth |
|---|---|---|---|
| GET | `/api/v1/device-commands/allowlist` | List allowlisted device command kinds | yes |
| POST | `/api/v1/device-commands/{command_id}/decision` | Approve or reject an approval-gated command | yes |
| GET | `/api/v1/devices` | List enrolled devices | yes |
| POST | `/api/v1/devices/enroll` | Enroll device | yes |
| POST | `/api/v1/devices/pair` | Exchange a pairing code for a commands-only device token | yes |
| GET | `/api/v1/devices/pairing-status` | Pairing state per device | yes |
| GET | `/api/v1/devices/{device_id}/commands` | List commands for a device | yes |
| POST | `/api/v1/devices/{device_id}/commands` | Queue a command for a paired device | yes |
| POST | `/api/v1/devices/{device_id}/pairing-code` | Create one-time device pairing code | yes |
| POST | `/api/v1/devices/{device_id}/revoke` | Revoke a device and its token | yes |

## Documents

| Method | Path | Summary | Auth |
|---|---|---|---|
| GET | `/api/v1/documents` | List documents | yes |
| POST | `/api/v1/documents` | Register document | yes |
| POST | `/api/v1/documents/upload` | Upload, validate, and index document | yes |
| GET | `/api/v1/documents/{document_id}` | Get document status | yes |
| DELETE | `/api/v1/documents/{document_id}` | Delete document and all derived chunks/embeddings | yes |

## Health

| Method | Path | Summary | Auth |
|---|---|---|---|
| GET | `/api/v1/health/live` | Liveness check | no |
| GET | `/api/v1/health/ready` | Readiness check | no |
| GET | `/api/v1/livez` | Kubernetes/Docker liveness probe | yes |
| GET | `/api/v1/public/status` | Public platform status (freeze notice) | yes |
| GET | `/api/v1/readyz` | Kubernetes/Docker readiness probe | yes |

## Integrations

| Method | Path | Summary | Auth |
|---|---|---|---|
| GET | `/api/v1/integrations` | List integrations | yes |
| POST | `/api/v1/integrations` | Connect integration | yes |
| POST | `/api/v1/integrations/callback` | Complete OAuth 2.0 callback and store encrypted tokens | yes |
| POST | `/api/v1/integrations/connect` | Start OAuth 2.0 + PKCE authorization flow | yes |
| GET | `/api/v1/integrations/google/callback` | Browser landing endpoint for the Google OAuth consent redirect | yes |
| GET | `/api/v1/integrations/providers` | List supported OAuth 2.0 providers and allowed scopes | yes |
| DELETE | `/api/v1/integrations/{integration_id}` | Revoke integration | yes |
| POST | `/api/v1/integrations/{integration_id}/revoke` | Revoke OAuth tokens and disconnect integration | yes |

## Knowledge

| Method | Path | Summary | Auth |
|---|---|---|---|
| GET | `/api/v1/knowledge/search` | Hybrid semantic and keyword search across documents and memory | yes |

## Memory

| Method | Path | Summary | Auth |
|---|---|---|---|
| POST | `/api/v1/memory/auto-curate` | Auto-curate pending memory candidates | yes |
| GET | `/api/v1/memory/export` | Export my memory as JSON | yes |
| POST | `/api/v1/memory/items` | Create memory item | yes |
| PATCH | `/api/v1/memory/items/{item_id}` | Update or merge memory item | yes |
| DELETE | `/api/v1/memory/items/{item_id}` | Delete memory item | yes |
| POST | `/api/v1/memory/items/{item_id}/approve` | Approve or reject memory item | yes |
| GET | `/api/v1/memory/search` | Search memory items | yes |

## Notifications

| Method | Path | Summary | Auth |
|---|---|---|---|
| GET | `/api/v1/notifications` | List notifications | yes |
| POST | `/api/v1/notifications/read-all` | Mark all of the caller's notifications read | yes |
| POST | `/api/v1/notifications/{notification_id}/read` | Mark notification read | yes |

## Observability

| Method | Path | Summary | Auth |
|---|---|---|---|
| GET | `/api/v1/metrics` | Get runtime orchestration metrics | yes |
| GET | `/api/v1/metrics/prometheus` | Prometheus text exposition metrics | yes |

## Projects

| Method | Path | Summary | Auth |
|---|---|---|---|
| GET | `/api/v1/projects` | List projects | yes |
| POST | `/api/v1/projects` | Create project | yes |
| GET | `/api/v1/projects/{project_id}` | Get project | yes |
| PATCH | `/api/v1/projects/{project_id}` | Update project | yes |
| DELETE | `/api/v1/projects/{project_id}` | Soft-delete project | yes |

## SOC

| Method | Path | Summary | Auth |
|---|---|---|---|
| GET | `/api/v1/soc/assets` | List authorized security monitoring assets | yes |
| POST | `/api/v1/soc/assets` | Register authorized asset with ownership/authorization proof | yes |
| DELETE | `/api/v1/soc/assets/{asset_id}` | Revoke asset monitoring authorization | yes |
| GET | `/api/v1/soc/events` | List normalized security events | yes |
| POST | `/api/v1/soc/events` | Ingest and normalize security event for authorized asset | yes |
| GET | `/api/v1/soc/incidents` | List correlated security incidents | yes |
| POST | `/api/v1/soc/incidents` | Run SOC Agent correlation on verified asset events | yes |
| POST | `/api/v1/soc/incidents/{incident_id}/propose-response` | Propose incident response action gated by human approval | yes |
| PATCH | `/api/v1/soc/incidents/{incident_id}/status` | Update security incident lifecycle status | yes |
| POST | `/api/v1/soc/responses/{response_id}/execute` | Execute human-approved incident response action | yes |
| GET | `/api/v1/soc/rules` | List defensive detection rules | yes |
| POST | `/api/v1/soc/rules` | Create versioned detection rule | yes |

## Skills

| Method | Path | Summary | Auth |
|---|---|---|---|
| GET | `/api/v1/skills` | List skills | yes |
| POST | `/api/v1/skills` | Propose skill | yes |
| GET | `/api/v1/skills/{skill_id}` | Get skill details and manifest | yes |
| PATCH | `/api/v1/skills/{skill_id}` | Update skill manifest or disable skill | yes |
| DELETE | `/api/v1/skills/{skill_id}` | Disable/delete skill | yes |
| POST | `/api/v1/skills/{skill_id}/activate` | Approve and activate skill | yes |
| POST | `/api/v1/skills/{skill_id}/execute` | Execute published skill inside isolated sandbox | yes |
| POST | `/api/v1/skills/{skill_id}/publish` | Publish tested/approved skill | yes |
| GET | `/api/v1/skills/{skill_id}/runs` | List skill execution history | yes |
| POST | `/api/v1/skills/{skill_id}/test` | Run static security check and sandbox test on skill | yes |
| GET | `/api/v1/skills/{skill_id}/versions` | List versions for skill name | yes |

## Tasks

| Method | Path | Summary | Auth |
|---|---|---|---|
| GET | `/api/v1/tasks` | List tasks | yes |
| POST | `/api/v1/tasks` | Create task | yes |
| POST | `/api/v1/tasks/plan` | Parse natural-language intent and generate execution plan | yes |
| GET | `/api/v1/tasks/{task_id}` | Get task details | yes |
| POST | `/api/v1/tasks/{task_id}/cancel` | Cancel task | yes |
| POST | `/api/v1/tasks/{task_id}/retry` | Retry a failed/expired/cancelled task | yes |

## Tools

| Method | Path | Summary | Auth |
|---|---|---|---|
| GET | `/api/v1/tools` | List registered tools and JSON schemas | yes |

## Usage

| Method | Path | Summary | Auth |
|---|---|---|---|
| GET | `/api/v1/budgets` | Get tenant budget limits and current actual spend | yes |
| PUT | `/api/v1/budgets` | Update tenant daily and monthly budget limits | yes |
| GET | `/api/v1/usage` | Get usage and cost records | yes |
