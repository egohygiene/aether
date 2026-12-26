# Can a generated worker preserve a selected Aether role?

[Research #146](https://github.com/egohygiene/aether/issues/146) · 2026-12-26

**Adapt for an offline comparison only.** The [worker sketch](workers/checkpoint/worker.md)
preserves enough identity to compare inputs. It cannot itself prove prompt
assembly, privilege isolation or improved delivery. No new provider,
installation, catalog entry, workflow or release is selected here.

## Reproducible input

Use [Open Factory Spec v0.1](https://github.com/warpdotdev/open-factory-spec/blob/a2e08ab586c0c962b19a74cec89781c8bd6f88fa/SPEC.md)
at `a2e08ab586c0c962b19a74cec89781c8bd6f88fa` (MIT).
Use [Aether](https://github.com/egohygiene/aether/tree/54d87704fd9f994b6750e3fc699fb9e5ed6fd419)
at `54d87704fd9f994b6750e3fc699fb9e5ed6fd419`.
The worker frontmatter records the three exact repository paths, versions and
SHA-256 values. These identify raw Git blobs, including their final newlines.
Verify each with `git show "$revision:$path" | sha256sum` in that repository.
The worker file itself has SHA-256
`a0604820f924832620140e00d1f1b0eceb1f5d329430fd78a01f905e4ca83c9e`.

| Input and owner | Candidate OFS output | What to preserve outside OFS |
| --- | --- | --- |
| Aether test-specialist 1.3.0 | Derive the worker description and prompt body from one resolved agent | Draft status, owner, read/search/edit/execute ceiling, four referenced skills and four specifications. A role name grants no capabilities |
| Aether execute-issue-checkpoint 1.0.0 | Worker-scoped `workers/checkpoint/skills/execute-issue-checkpoint/SKILL.md` with its companion files, from verified catalog content | Preserve license, version and relative references. The example selects one skill, leaving the rest of the dependency closure unassembled |
| Common approved skills | `skills/<name>/SKILL.md` when shared by every selected role | Worker-local skills override shared names. Reject accidental collisions and path escapes before emission |
| Repository continuity instruction 1.0.0 | Bind existing managed instructions through the consumer's normal projection | No native instruction module, precedence or authority proof. Respect repository guidance and managed markers. Never duplicate active hooks |
| [Consumer AI profile](../../organization-ai-profiles.md) | Consumer selects the worker name, one foreman, attached repos, blueprint, runtime and effective network rules | The profile and local approvals remain authoritative. No private context, credentials or profile values in public extensions |
| [Catalog provenance](../../../catalog/PROVENANCE.md) | Review-only `x-egohygiene` path/version/digest bindings | Extensions can be ignored. Keep signed distribution evidence, source closure, profile digest and operator permission decisions separately |

The body is an inert design stub, not a second copy of the role. A future
projection should first resolve and validate the selected catalog and full
dependency closure at immutable revisions. Sort by stable ID, preserve raw file
bytes, generate metadata in fixed key order with UTF-8/LF, omit clocks and
local paths, and compare two independent renders. Record input/output digests
and generator revision in a separate receipt. Fail on missing inputs, drift,
collisions, unsupported permissions or changes to consumer-owned fields.
Update the source or selected pin, preview a diff and regenerate only owned
paths after review. Restore the previous manifest and files on failure.

## Static review

Use the **worker** and **common** schemas under the pinned upstream
`schemas/` directory. Parse the fenced YAML mapping with duplicate keys
rejected. Validate with JSON Schema 2020-12 using a local base URI and
registered sibling resources. Do not feed the Markdown body to JSON Schema.
The worker passed, its unknown-key mutation failed and all three pinned raw
digests matched. The [Empathy plan](https://github.com/egohygiene/empathy/issues/167)
supplies the factory, task and suite. Check one foreman, required repository
membership, skill resolution, stage assignments, entry-to-end reachability
and task file correspondence independently. A nonexistent stage worker passed
the isolated factory schema and failed our reference check. The sketch contains
no resolved skill tree. Native runtime loading and permission tests remain open.

## One paired replay

1. Freeze the Empathy #166 brief before looking at its solution. Use Empathy
   `eddf48201673b660955c9dd621f464caf0680cb4` and read-only Filament
   `c3eb64b8087face7504e7571dc8396c19525649f`. Use the #167 task
   fixture SHA-256 `71b67b82d9e2106f90f592432f6264965e75ce7ed553089cdb6e3de5f31b5784`
   and factory `259abf4cd757ceba76af888203cad424b8aea77c5cf64d47d6bf893566b17e36`.
   Any fixture change invalidates the comparison. Keep historical answers,
   subsequent commits and prior conversations outside trial context.
2. Start each arm in a clean isolated checkout. Baseline uses normal consumer
   instructions and selected Aether sources. Candidate uses the same inputs
   through the generated worker and blueprint. Bind the same exact model
   revision, harness build, settings, tool rights, runner image, brief and
   review rubric before either run. The example model is unbound. OFS
   `model` uses the runtime default harness. A pinned explicit `harness`
   would replace that key. Refuse silent substitution. Compare workflow
   packaging separately from any model/harness variant in a later suite.
3. One task, one attempt per arm, randomized recorded order, 20 minutes each,
   zero hosted spend, no network, no automatic retries. A trial ends at local
   diff and evidence handoff. Record timeout or failure including skipped checks.
   Model variability, solution leakage in training and a sample of one preclude
   a general productivity claim.
4. Require the same three-path allowlist, isolated EditorConfig probe, formatter
   controls, unchanged foundation catalog and current EgoLint contract in both
   arms. An independent verifier records command, working revision, exit,
   output digest, exceptions and diff. Use [deterministic evaluations](../../deterministic-evaluations.md)
   for declared assertions only. The command below passed 9/9 cases on the
   pinned source. This was a preflight, with no generated agent trial.

```sh
./aether eval run --skill execute-issue-checkpoint --mode deterministic --format json
```

Record reviewer accept/revise/reject, required corrections and review minutes
on the exact diff independently. Record elapsed time, tool calls and cost with
units or “unavailable”. Optional OFS scorers use separate rubric and judge pins,
target, sampling, labels and threshold. A passing label cannot execute a test,
grant permission or approve a PR. No score or human disposition exists yet.
Keep redacted logs, pins and hashes in a private trial packet for 30 days,
then delete it unless the owner elects to retain a sanitized review record.
Never export raw prompts, secrets or private paths to Observatory.

Proceed to a larger study only if the candidate preserves every hard check,
stays in scope and needs no extra human corrections. Stop on unauthorized
access, missing evidence, cost, drift or any weaker result. **Next proposal**
is one deterministic offline render-and-diff fixture owned by Aether.
[Hygiene #137](https://github.com/egohygiene/hygiene/issues/137) coordinates
compatibility, Relay must qualify execution controls, Realm supplies the
environment and Empathy decides whether to run. No architecture or approval
authority changes in this investigation.
