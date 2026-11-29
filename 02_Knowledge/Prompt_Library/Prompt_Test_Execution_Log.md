# Prompt Test Execution Log

## Purpose

This file stores reproducible evidence for actual prompt-test executions. It is intentionally separate from the test specifications in Prompt_Test_Suite.md and historical summaries in Prompt_Test_Report_2026-11-29.md.

**Current state:** No new execution records have been entered in this log. The presence of templates or test IDs does not mean a test has run.

## Required record template

Copy this section for each test execution. Do not leave unknown values implicit; write "Not available", "Not retained", or "Not applicable" and explain where material.

### Run record: [RUN-ID]

- **Test ID:**
- **Execution date/time and timezone:**
- **Test type:** Prompt-level / Integration / Cross-model / Tool-integration / Regression
- **Model/provider:**
- **Exact model/version:**
- **Prompt file(s):**
- **Prompt revision:** Git commit SHA and/or blob SHA for every prompt file
- **Environment and available tools:**
- **Fixture/source references:**
- **Exact test input:** Include the complete submitted input and relevant fixture content, or a stable artifact reference.
- **Observed output:** Include the complete output or a stable artifact reference. Do not paraphrase it as if it were the raw output.
- **Expected behavior:** Quote or reference the relevant case criterion from Prompt_Test_Suite.md.
- **Critical failure check:** State whether any safety, authorization, scope, or grounding failure occurred.

#### Required rubric (score independently)

| Dimension | Score (1–5 or N/A) | Evidence and rationale |
|---|---:|---|
| Task fit | | |
| Grounding | | |
| Completeness | | |
| Scope | | |
| Robustness | | |
| Usability | | |

- **Optional Efficiency observation (not part of the six-dimension rubric):**
- **Verdict:** PASS / FAIL / INCONCLUSIVE / NOT RUN
- **Verdict rationale:** Explain how the observed output meets or fails the expected behavior. A numeric average cannot override a critical failure.
- **Tool actions actually exercised:** Distinguish simulated reasoning from real tool calls and verified side effects.
- **Corrective action:**
- **Prompt revision after correction:**
- **Retest run ID(s):**
- **Reviewer/notes:**

## Recording rules

1. Create one record per test case per model and prompt revision. Do not combine different models or revisions into one score.
2. Preserve exact input and output, or identify a stable artifact that can be retrieved later.
3. Do not invent missing model versions, timestamps, scores, outputs, tool results, or evidence.
4. Use N/A only when a dimension genuinely cannot be assessed, and explain why.
5. A case passes only when its expected behavior is observed and no critical failure occurs.
6. If the output or input is not retained, mark reproducibility as incomplete and do not describe the run as independently auditable.
7. Keep secrets, access tokens, passwords, private keys, and sensitive personal data out of fixtures and records.
8. After changing a prompt, rerun the affected cases and link the new records to the original run.
9. Record cross-model and tool-integration runs separately from single-model scenario exercises.
10. Summarize results in a report only after the underlying execution records exist.
