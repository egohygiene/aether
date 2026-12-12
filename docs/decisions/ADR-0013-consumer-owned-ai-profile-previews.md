---
schema: egohygiene.architecture-decision/v1
id: ADR-0013
title: Compose consumer-owned AI profiles through existing source projection adapters
status: proposed
date: "2026-12-07"
decision_scope: repository
visibility: public
owners: [egohygiene/aether]
issue: https://github.com/egohygiene/aether/issues/77
pull_request: null
related: [ADR-0002, ADR-0008]
supersedes: []
superseded_by: []
affected_repositories: [egohygiene/aether]
affected_contracts:
  - egohygiene.organization-consumer/v1
  - egohygiene.foundation-distribution/v1
  - egohygiene.organization-resolved-state/v1
implementation_status: in_progress
evidence:
  - type: issue
    url: https://github.com/egohygiene/aether/issues/77
    description: Portable organization profile, bounded overlays, provider provenance and private canary acceptance.
exceptions: []
approval: null
---

# ADR-0013: Compose consumer-owned AI profiles through existing source projection adapters

## Context

Hygiene42 defines proposed portable identity, distribution and resolved-state
contracts. Aether already owns canonical roles, artifact relationships, managed
modules and provider adapters. Consumers need their own organization intent
without copying those sources. The current source capability identifies one
skill descriptor; no complete agent release or private canary follows from it.

## Decision

Propose a closed consumer-owned AI extension binding exact Hygiene inputs and
explicit Aether source selections. Keep it outside the profile it hashes. Use
the existing owner-generated catalog and projection helpers for useful offline
source previews, with context references and authority-narrowing local overlays.
Retain exact verified owner bytes before executing its declaration validator.
Keep release admission, actual host semantics and private runtime inputs gated.

## Alternatives considered and rejected

Copying and editing role prose would fork canonical behavior. Reimplementing
catalog resolution or materialization would compete with Aether/Holon ownership.
Blocking all source preview until release acceptance would hide useful reviewed
source progress. Treating a skill descriptor as the full released role bundle
would overstate artifact membership and release proof.

## Consequences and tradeoffs

Consumers can review deterministic useful files today, without installation,
network/context retrieval or additional action authority. Explicit dependency
selections and source pins take maintenance. Static guidance cannot enforce
all host actions; manifests retain provider limitations and unqualified gates.
A declared commit selector is not authenticated release or Git membership proof.
The new schema remains proposed and may change before native release integration.

## Implementation and evidence links

[The adapter](../../catalog/organization_profile.py),
[profile schema](../../catalog/schemas/aether.organization-ai-profile.v1alpha1.schema.json),
[source guide](../organization-ai-profiles.md) and
[qualification](../work/77/organization-profile-20261207/VALIDATION.md) contain
implementation and executed evidence. This proposal has null approval.

## Replacement or exit strategy

Retain reviewed previous profile/hash and packet; reproject new selections into
a fresh review directory. Restore a prior reviewed profile and managed modules
through existing consumer materialization, preserving local prose and recovery
records. This checkpoint adds no apply/rollback engine or installed consumer.

## Follow-up work

Keep #77 open for released artifacts and the real private Incompris canary,
#38 for release admission and #67 for default-bundle qualification. ChatGPT
requires a separately verified supported target and actual account capability.
