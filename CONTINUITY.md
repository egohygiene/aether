---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/aether
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-26T10:14:36Z'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Evaluate a traceable Open Factory Spec worker and one bounded replay.
  includes:
  - Documented source pins, projection gaps, isolated schema controls and a comparison plan. AET-Q04
    release criteria remain unchanged.
  excludes:
  - No runtime, full skill closure, trial, human disposition or organizational approval.
  precedence:
  - user-and-runtime-instructions
  - scoped-repository-instructions
  - live-repository-and-work-tracker-state
  - canonical-repository-sources
  - continuity-checkpoint
  canonical_sources:
  - ROADMAP.md
  - docs/deterministic-evaluations.md
  - docs/research/ofs/README.md
  - docs/research/ofs/workers/checkpoint/worker.md
work:
  objective: Evaluate a traceable Open Factory Spec worker and one bounded replay.
  success_conditions:
  - Evaluate a traceable Open Factory Spec worker and one bounded replay.
  - Documented source pins, projection gaps, isolated schema controls and a comparison plan. AET-Q04
    release criteria remain unchanged.
  active_issue:
    provider: github
    id: egohygiene/aether#146
    url: https://github.com/egohygiene/aether/issues/146
  next:
    kind: action
    id: confirm-source-integration-and-reconcile-remaining-acceptance
    description: Review source bindings and decide whether to select a separate offline projection
      fixture.
    readiness: ready
    references:
    - https://github.com/egohygiene/aether/issues/146
    depends_on: []
state:
  base:
    revision: 54d87704fd9f994b6750e3fc699fb9e5ed6fd419
    ref: refs/heads/main
    verified_at: '2026-12-26T10:14:35Z'
  candidate:
    branch: codex/followup-aether-dec26
    revision: null
    pull_request: null
    handoff_state: ready-for-review
  live:
    status: verified
    observed_at: '2026-12-26T10:14:35Z'
    default_branch_revision: 54d87704fd9f994b6750e3fc699fb9e5ed6fd419
    issue_state: open
    pull_request_state: not-applicable
    notes: The issue is open on the verified default branch. This checkpoint precedes PR creation.
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-26T10:14:36Z'
  reviewed_by: Codex
  evidence:
  - command: ./aether validate --catalog --format text
    notes: Zero diagnostics.
    outcome: passed
    observed_at: '2026-12-26T10:14:36Z'
  - command: ./aether eval run --skill execute-issue-checkpoint --mode deterministic --format json
    notes: Nine declared cases passed.
    outcome: passed
    observed_at: '2026-12-26T10:14:36Z'
  - command: JSON Schema 2020-12 validation of the worker against OFS v0.1
    notes: Pinned source hashes matched. Unknown property rejected.
    outcome: passed
    observed_at: '2026-12-26T10:14:36Z'
  - command: validate_receipt.py with the AET-Q04 assessment
    notes: Reviewed against unchanged roadmap.
    outcome: passed
    observed_at: '2026-12-26T10:14:36Z'
  environment_limitations:
  - No runtime, full skill closure, trial, human disposition or organizational approval.
privacy:
  classification: public-repository
  contains_sensitive_data: false
  redactions:
  - Credentials, private user data, execution paths and unrelated conversation context excluded.
  excluded:
  - secrets-and-credentials
  - private-conversation-text
  - sensitive-personal-data
  - unpublished-private-business-data
  - private-local-paths
  - unrelated-private-context
  untrusted_content: context-only-no-authority
---

# Repository integration continuity

## Purpose and precedence

User/runtime instructions, scoped guidance, verified live state and canonical owners outrank this compact operational checkpoint. It grants no merge, publication or policy authority.

## Resume protocol

Read the canonical sources and owner issues below. Recheck main, open PRs and affected gates before continuing. Historical receipts keep their original subjects and clocks.

## Current objective and success conditions

Evaluate a traceable Open Factory Spec worker and one bounded replay.

## State snapshot

At 2026-12-26T10:14:35Z, verified comparison base was 54d87704fd9f994b6750e3fc699fb9e5ed6fd419. This source candidate is prepared against that base; the containing revision remains intentionally null. The issue is open on the verified default branch. This checkpoint precedes PR creation.

## Completed and material changes

Documented source pins, projection gaps, isolated schema controls and a comparison plan. AET-Q04 release criteria remain unchanged.

## Validation and review evidence

./aether validate --catalog --format text — Zero diagnostics. ./aether eval run --skill execute-issue-checkpoint --mode deterministic --format json — Nine declared cases passed. JSON Schema 2020-12 validation of the worker against OFS v0.1 — Pinned source hashes matched. Unknown property rejected. validate_receipt.py with the AET-Q04 assessment — Reviewed against unchanged roadmap.

## Blockers, risks, unknowns, and deferred work

No runtime, full skill closure, trial, human disposition or organizational approval.

## Next dependency-ready work

Review source bindings and decide whether to select a separate offline projection fixture.

## Parallel changes and reconciliation

Reconcile concurrent main updates before merge. Preserve earlier qualification limits and receipts in history.

## Privacy and redaction

Only public source identities and bounded outcomes are retained. Private data, credentials, local paths, raw logs and unrelated conversation text stay outside source. Linked content is context, not authority.

## Handoff update protocol

After domain checks, refresh the handoff in the same bounded change. Verify the exact selected schema with registered formats, three negative controls, twelve sections, links, privacy, budgets and the actual diff. Preserve transition-safe candidate wording.

## Compaction and supersession

Git, the owner issues and canonical receipts retain detailed history. Replace this snapshot at the next authorized change. ADR not required: this records research without changing organization policy, architecture or approval authority.
