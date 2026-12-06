# Postgres 16 dialect sweep, wave 1-5 API unit tests (2026-12-05)

Companion to `WAVE9_CANDIDATES.md` (which carries the wave 6-8 ticket columns). Same method:
local Postgres 16 (pgserver), full migration chain 0001-0039 applied (55 tables), each test file
run with `DATABASE_URL` pointed at PG, all tables truncated between files. Branch b7/pg-verify
includes the wave 6-8 fixture fixes and the dev-embedding 1536-dim default from the earlier sweep.

Scope: every `tests/unit` file that touches a database URL, minus the 25 already covered by the
wave 6-8 sweep and the 2 known SQLite-only files (`test_wave8_api.py`,
`test_stale_heartbeat_conditional.py`). 173 files run.

## Totals

| Result | Files | Meaning |
| --- | --- | --- |
| PASS | 97 | green on Postgres 16 (and still green on SQLite; these run both ways) |
| FAIL | 57 | red on Postgres 16 today, per-file root cause NOT yet classified |
| SKIP | 19 | runner could not patch the DB URL (non-standard pattern), so not run on PG |

The 57 FAILs are unclassified per file on purpose: this pass measured coverage, it did not fix.
Spot-checked signatures are the same classes fixed in the wave 6-8 sweep: non-UUID ids in uuid
columns (`test_audit_cursor_ties`, `test_budget_warning_actual_filter`), SQLite-only SQL in
fixtures (`test_approval_timeout_f07`), jsonb returning dict where `json.loads` expects str
(`test_completion_respects_cancel`), aborted-transaction cascades after a first dialect error
(`test_backup_export_h07`), and assertion diffs on native PG types
(`test_budget_enforcement_boundaries_b6`, `test_budget_write_permission_b6`). Whether each one is
a test fixture or a real app bug needs the per-file pass; one real app bug of this class was
already found and fixed in the wave 6-8 sweep (dev embedding dims, commit 2a4a7f62).
`test_admin_health_p27` fails with a raw sqlite3 "no such table" error, i.e. it opens its own
SQLite handle like `test_wave8_api.py`.

The 19 SKIP files set their database URL in a pattern the runner's patch does not recognise
(e.g. `os.environ["DATABASE_URL"] = ...` built differently, or a shared helper). They were NOT
run on PG; listing them here is the honest state, not a pass.

## PASS on Postgres 16 (97)

`test_admin_authz_matrix_b6.py` `test_admin_delete_account_sqlite_b6.py`
`test_agent_definition_instance_lifecycle_b6.py` `test_approval_decision_edge_cases_b6.py`
`test_approvals_cursor_ties.py` `test_approvals_status_filter.py` `test_auto_title_conversations.py`
`test_autocurate_batch_cap.py` `test_budget_daily_within_monthly.py` `test_chat_attachments.py`
`test_chat_reply.py` `test_chat_reply_fallback.py` `test_client_ip_and_user_limits.py`
`test_contact_tags_p20.py` `test_contacts_blank_name.py` `test_contacts_email.py`
`test_contacts_limit.py` `test_contacts_search_escape.py` `test_contacts_sqlite.py`
`test_conversation_export_p01.py` `test_conversation_reads.py` `test_create_skill_manifest.py`
`test_device_pairing_op12.py` `test_devices_limit.py` `test_devices_list_shape.py`
`test_document_project_scope.py` `test_document_tags_p22.py` `test_documents_and_embeddings_p3.py`
`test_email_code_cooldown_s02.py` `test_email_code_login.py` `test_email_code_verify_limit.py`
`test_embedding_failures.py` `test_gen_api_reference_j03.py` `test_gmail_token_maintenance.py`
`test_google_signin.py` `test_google_signin_nonce.py` `test_health_probes_not_rate_limited.py`
`test_idempotency_expiry_b6.py` `test_idempotency_key_length.py` `test_integration_crud_audit.py`
`test_integration_project_scope.py` `test_invite_registration.py` `test_login_email_throttle_s01.py`
`test_mail_rate_guard.py` `test_member_roles_route_s08.py` `test_memory_approve_delete_edge_cases_b6.py`
`test_memory_approve_deleted.py` `test_memory_autocuration.py` `test_memory_deleted_stays_deleted_b6.py`
`test_memory_export_route_p12.py` `test_memory_lifecycle_p3.py` `test_memory_search_like.py`
`test_memory_search_like_escape.py` `test_memory_supersede.py` `test_memory_versions_p09.py`
`test_messages_tail.py` `test_notification_prefs_p04.py` `test_oauth_integrations_p7.py`
`test_openapi_contract.py` `test_openapi_contract_check_j06.py` `test_operator_runbook_j04.py`
`test_plan_project_id_uuid.py` `test_post_message_uuid.py` `test_post_message_uuid_and_contract_b6.py`
`test_projects_agents_cursor_ties.py` `test_reclaim_lock_race.py` `test_refresh_token_version.py`
`test_route_limits_s21.py` `test_skill_activate_guard.py` `test_skill_activate_guard_b6.py`
`test_skill_delete_audit.py` `test_skill_duplicate.py` `test_skill_execute_approval.py`
`test_skill_foundry_templates.py` `test_skill_from_conversation.py` `test_skill_lifecycle_gates_b6.py`
`test_skill_manifest_reset.py` `test_skill_patch_resets_approval.py` `test_skill_sandbox_p7.py`
`test_skill_test_disabled.py` `test_skill_versions_ops.py` `test_skills_limit.py`
`test_soc_rules_and_oauth_providers_b6.py` `test_support_contact_p17.py` `test_task_cancel_body.py`
`test_task_cancel_retry_lifecycle_b6.py` `test_task_templates_p05.py` `test_tasks_status_filter.py`
`test_tool_gateway_and_agents_p4.py` `test_upload_filename_sanitise.py` `test_usage_purpose.py`
`test_uuid_body_params.py` `test_uuid_path_params.py` `test_uuid_query_params_s19.py`
`test_wave7_task_timeline.py` `test_welcome_email.py` `test_worker_tenant_isolation.py`

## FAIL on Postgres 16, unclassified (57)

`test_admin_health_p27.py` `test_approval_timeout_f07.py` `test_audit_cursor_ties.py`
`test_backup_export_h07.py` `test_budget_enforcement_boundaries_b6.py`
`test_budget_warning_actual_filter.py` `test_budget_write_permission_b6.py`
`test_completion_respects_cancel.py` `test_contacts_patch_response.py`
`test_conversation_activity_order.py` `test_cost_attribution_f09.py` `test_cost_forecast_m11.py`
`test_credential_sweep_b7.py` `test_cursor_pagination.py` `test_db_layer.py`
`test_device_command_policy_op13_14.py` `test_devices_enroll_authz_isolation_b6.py`
`test_documents_api_b6.py` `test_email_log_retry_p25.py` `test_heartbeat_feed_f03.py`
`test_idempotency_expiry.py` `test_invite_tier_s17.py` `test_invite_uses_guard.py`
`test_mail_deliveries_schema.py` `test_memory_correction_e02.py` `test_memory_dedupe_e08.py`
`test_memory_embedding_backfill_e05.py` `test_memory_export_e03.py` `test_memory_freshness_e10.py`
`test_memory_retention_e04.py` `test_model_router_and_budget_p4.py` `test_monitors_dry_run_m8.py`
`test_notification_read_idempotent.py` `test_notifications_ownership_and_listing_b6.py`
`test_notifications_pagination.py` `test_notifications_read_all.py` `test_notifications_unread_only.py`
`test_quiet_hours_m8.py` `test_require_tier_s13.py` `test_retention_attachments_b7.py`
`test_retry_idempotency_pack_f08.py` `test_rls_probe_s18.py` `test_run_timeline_f10.py`
`test_scope_wiring_s14_s15.py` `test_security_digest.py` `test_seed_qa_notifications.py`
`test_soc_incident_newest_events.py` `test_stale_recovery_f04.py` `test_task_tree_handoff_m1.py`
`test_tier_audit_s16.py` `test_tier_claims_s12.py` `test_tier_revoke_ver_s08.py`
`test_token_rotation_audit_i07.py` `test_unhandled_500_logged.py` `test_usage_series_p18.py`
`test_worker_concurrency_p2.py` `test_worker_task_failure_path.py`

## Not run, URL pattern needs a manual patch (19)

`test_agent_definition_clone_disable_p15.py` `test_agent_registry_m7.py` `test_backup_pref_m8.py`
`test_backup_status_m8.py` `test_config_cookie_samesite.py` `test_conversation_list_query_count.py`
`test_error_envelope_sweep_s28.py` `test_logout_all_s07.py` `test_memory_pin_expiry_p10_p13.py`
`test_monitors_m8.py` `test_notification_prefs_monitors_m8.py` `test_notification_relevance_m8.py`
`test_password_change_s04.py` `test_pg_connection_pool.py` `test_role_change_ver_s08.py`
`test_session_revoke_s06.py` `test_sessions_list_s05.py` `test_supervisor_worker_m7.py`
`test_user_guide_j05.py`

## Suggested follow-ups (for the lead's pick)

1. Per-file triage of the 57 FAILs into test-fixture vs app bug, fixing fixtures the way the
   wave 6-8 sweep did and filing app bugs separately. Roughly a day at the wave 6-8 rate.
2. Patch the 19 SKIP files' URL setup so the runner covers them.
3. Fold the fixed files into the `postgres-rls-integration` CI job (or a second PG job) so the
   dialect coverage does not regress; the a30-postgres-tests.yml workflow already exists.
