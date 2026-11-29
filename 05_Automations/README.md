# Automations

This section documents automation ideas and workflows. It is a place for specifications and operating notes, not a requirement to build or run an automation.

## What belongs here

- Automation ideas and use cases
- Workflow descriptions and process maps
- Tool and integration notes
- Requirements, triggers, inputs, outputs, and failure cases
- Testing notes and maintenance instructions

## Suggested organization

Create subfolders only when the material grows enough to need them. Possible future categories:

- `Ideas/` — automation opportunities not yet approved
- `Workflows/` — documented processes
- `Integrations/` — notes about connected tools and services
- `Specifications/` — detailed requirements for a proposed automation

## Workflow note template

- **Name:**
- **Purpose:**
- **Status:** idea, proposed, approved, testing, active, paused, retired
- **Trigger:**
- **Inputs:**
- **Steps:**
- **Tools / integrations:**
- **Expected output:**
- **Failure cases and recovery:**
- **Permissions and approval points:**
- **Last reviewed:**

## Guidelines

- Distinguish ideas from approved workflows and active automations.
- Document required permissions and any human approval before consequential actions.
- Never store API keys, passwords, tokens, or other secrets here.
- Record limitations and failure behavior; do not assume a workflow is reliable until tested.
- Link to related projects in `01_Projects/` and reusable concepts in `02_Knowledge/`.
